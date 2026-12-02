"""AI 会话库真库测试

- 首次打开自建两表与唯一索引，WAL 与外键已开
- 追加、限量、重置与三条清除逐条往返
- 临时库用完先 checkpoint 再关净
- 插件属性与宿主搬运常量指向同一条路径
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

import aiosqlite

from bundled.ai._config import AIConfig
from bundled.ai.core import _session
from bundled.ai.core._session import close_session_db, get_session_table
from finshin_sdk.domain import ChatRole
from finshin_sdk.domain.ids import ContainerCode, PlatformCode, SessionKey
from finshin_sdk.dto import MessageDTO, SessionDTO, SessionPatchDTO
from utils.config_state import SourceConfigView, _ConfigManager
from utils.paths import AI_SESSION_DB

# 闲置判定样本时刻（秒），只用于比对清除界限
_STALE_AT = 1.0
_LIVE_AT = 9.0
_DEADLINE = 5.0


def _session_key() -> SessionKey:
    """取测试会话键"""
    return SessionKey("tg.g100123")


def _empty_session() -> SessionDTO:
    """构造空会话快照供比对"""
    return SessionDTO(platform=PlatformCode("tg"), container=ContainerCode("g100123"))


def _contents(session: SessionDTO) -> list[str]:
    """取会话消息正文序列供比对"""
    return [message.content for message in session.messages]


class TestSessionPath(unittest.TestCase):
    """插件属性与宿主常量同一条路径"""

    def test_session_db_matches_host_constant(self) -> None:
        """生产视图算出的库文件即宿主常量"""
        view = SourceConfigView(_ConfigManager(), "plugin.ai")

        self.assertEqual(AIConfig(view).session_db, AI_SESSION_DB)


class TestSessionTable(unittest.IsolatedAsyncioTestCase):
    """会话库建表、往返与关库"""

    async def asyncSetUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="finshin-ai-session-")
        self.root = Path(self.tmp.name)
        self.db = self.root / "db" / "sessions.db"
        self.addCleanup(self.tmp.cleanup)
        self.addAsyncCleanup(close_session_db)
        self.table = await get_session_table(self.db)

    async def test_first_open_builds_tables_and_pragmas(self) -> None:
        """父目录自建，两表与索引齐，WAL 与外键已开"""
        async with aiosqlite.connect(self.db) as conn:
            async with conn.execute(
                "SELECT name FROM sqlite_master WHERE type IN ('table','index')"
            ) as cursor:
                names = {row[0] for row in await cursor.fetchall()}
            async with conn.execute("PRAGMA journal_mode") as cursor:
                mode = (await cursor.fetchone())[0]
        async with self.table._conn.execute("PRAGMA foreign_keys") as cursor:
            foreign_keys = (await cursor.fetchone())[0]

        self.assertTrue(self.db.exists())
        self.assertLessEqual({"session", "session_message", "idx_message_seq"}, names)
        self.assertEqual(mode, "wal")
        self.assertEqual(foreign_keys, 1)

    async def test_load_missing_returns_empty(self) -> None:
        """库里没这串即空快照，不报错"""
        self.assertEqual(await self.table.load(_session_key()), _empty_session())

    async def test_append_with_sender(self) -> None:
        """追加问答带上发言人"""
        key = _session_key()

        patched = await self.table.apply_patch(
            key,
            SessionPatchDTO(
                append=(
                    MessageDTO(
                        role=ChatRole.USER,
                        content="你好",
                        created_at=1.0,
                        sender_id="456",
                        sender_name="张三",
                    ),
                    MessageDTO(role=ChatRole.ASSISTANT, content="在的", created_at=2.0),
                ),
            ),
        )

        self.assertEqual(_contents(patched), ["你好", "在的"])
        self.assertEqual(patched.messages[0].sender_id, "456")
        self.assertEqual(patched.messages[0].sender_name, "张三")

    async def test_limit_takes_tail(self) -> None:
        """限量只取最末几条"""
        key = _session_key()
        await self._seed_pair(key)

        tail = await self.table.load(key, limit=1)

        self.assertEqual(_contents(tail), ["在的"])

    async def test_append_keeps_previous(self) -> None:
        """再追加一轮不丢旧问答"""
        key = _session_key()
        await self._seed_pair(key)

        await self.table.apply_patch(
            key,
            SessionPatchDTO(append=(MessageDTO(role=ChatRole.USER, content="第三条"),)),
        )

        self.assertEqual(
            _contents(await self.table.load(key)), ["你好", "在的", "第三条"]
        )

    async def test_reset_to_system_empties_rows(self) -> None:
        """重置清空消息行"""
        key = _session_key()
        await self._seed(key, "你好")

        reset = await self.table.apply_patch(key, SessionPatchDTO(reset_to_system=True))

        self.assertEqual(reset.messages, ())

    async def test_delete_one_key_cascades(self) -> None:
        """按键清除连带消息行，另一串不动，键不在库内即零"""
        mine = SessionKey("tg.g100456")
        theirs = SessionKey("tg.g100789")
        await self._seed(mine, "我的问答")
        await self._seed(theirs, "别人的问答")

        self.assertEqual(await self.table.delete(mine), 1)
        self.assertEqual(await self.table.delete(mine), 0)

        self.assertEqual(_contents(await self.table.load(mine)), [])
        self.assertEqual(_contents(await self.table.load(theirs)), ["别人的问答"])
        self.assertEqual(await self._count("session"), 1)
        self.assertEqual(await self._count("session_message"), 1)

    async def test_delete_all_empties_both_tables(self) -> None:
        """整表清除跨会话生效"""
        await self._seed(_session_key(), "本串问答")
        await self._seed(SessionKey("tg.g100456"), "另一群")

        await self.table.delete_all()

        self.assertEqual(await self._count("session"), 0)
        self.assertEqual(await self._count("session_message"), 0)

    async def test_delete_idle_clears_stale_and_empty(self) -> None:
        """按最后问答时间清闲置，没消息的会话按零计一并清"""
        live = SessionKey("tg.g100456")
        stale = SessionKey("tg.g100789")
        empty = SessionKey("tg.g100999")
        await self._seed(live, "新问答", created_at=_LIVE_AT)
        await self._seed(stale, "旧问答", created_at=_STALE_AT)
        await self.table.apply_patch(empty, SessionPatchDTO(reset_to_system=True))

        self.assertEqual(await self.table.delete_idle(_DEADLINE), 2)

        self.assertEqual(_contents(await self.table.load(stale)), [])
        self.assertEqual(_contents(await self.table.load(live)), ["新问答"])
        self.assertEqual(await self._count("session"), 1)
        self.assertEqual(await self._count("session_message"), 1)

    async def test_close_checkpoints_and_drops_cache(self) -> None:
        """关库先清缓存，再由 close 合并 WAL 并断开，临时库可删"""
        await self._seed(_session_key(), "问答")
        await close_session_db()

        self.assertEqual(_session._session_tables, {})
        wal = Path(f"{self.db}-wal")
        self.assertFalse(wal.exists() and wal.stat().st_size)
        self.db.unlink()

    async def _count(self, table: str) -> int:
        """从另一条连接数行数"""
        async with aiosqlite.connect(self.db) as conn:
            async with conn.execute(f"SELECT COUNT(*) FROM {table}") as cursor:
                row = await cursor.fetchone()
        assert row is not None
        return int(row[0])

    async def _seed_pair(self, key: SessionKey) -> None:
        """塞一组问答"""
        await self.table.apply_patch(
            key,
            SessionPatchDTO(
                append=(
                    MessageDTO(role=ChatRole.USER, content="你好", created_at=1.0),
                    MessageDTO(role=ChatRole.ASSISTANT, content="在的", created_at=2.0),
                )
            ),
        )

    async def _seed(
        self, key: SessionKey, content: str, *, created_at: float = 1.0
    ) -> None:
        """往库里塞一条问答"""
        await self.table.apply_patch(
            key,
            SessionPatchDTO(
                append=(
                    MessageDTO(
                        role=ChatRole.USER, content=content, created_at=created_at
                    ),
                )
            ),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
