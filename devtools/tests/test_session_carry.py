"""旧库会话行搬运测试

- 两表按显式列复制并核对行数，旧行原样保留
- 搬成一次即落记号，目标被清空也不再回搬
- 目标先有新行也照补旧行，同键同序号的新行优先
- 旧库无表或空表即跳过，目标父目录自建
- 目标打不开即失败，旧行一条不丢
"""

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import cast

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from system.profile_env import set_profile

set_profile("tg.000000")

import aiosqlite
from db_template import copy_migrated_db

from bot._managers._session_carry import carry_sessions
from bundled.ai._config import AIConfig
from bundled.ai.core._session import close_session_db, get_session_table
from data import close_all, get_connection
from finshin_sdk.contracts import SourceConfig
from finshin_sdk.domain import ChatRole
from finshin_sdk.domain.ids import SessionKey
from finshin_sdk.dto import MessageDTO, SessionPatchDTO

_GROUP = SessionKey("tg.g100123")
_PRIVATE = SessionKey("tg.u456")


class _CarryCase(unittest.IsolatedAsyncioTestCase):
    """每例各开一只迁移好的旧库"""

    async def asyncSetUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="finshin-carry-")
        self.root = Path(self.tmp.name)
        self.old = self.root / "bot.db"
        self.target = self.root / "data" / "ai" / "db" / "sessions.db"
        self.addCleanup(self.tmp.cleanup)
        self.addAsyncCleanup(close_all)
        self.addAsyncCleanup(close_session_db)
        await copy_migrated_db(self.old)
        self.conn = await get_connection(self.old)

    async def _seed_old(self, key: SessionKey, *contents: str) -> None:
        """往旧库塞一串问答"""
        await self.conn.execute("INSERT INTO session(key) VALUES(?)", (key,))
        for seq, content in enumerate(contents, start=1):
            await self.conn.execute(
                "INSERT INTO session_message(session_key, seq, role, content,"
                " created_at) VALUES(?, ?, ?, ?, ?)",
                (key, seq, ChatRole.USER, content, float(seq)),
            )
        await self.conn.commit()

    async def _counts(self, path: Path) -> tuple[int, int]:
        """数两表行数，库或表不在按零计"""
        if not path.exists():
            return 0, 0
        async with aiosqlite.connect(path) as conn:
            values = []
            for table in ("session", "session_message"):
                try:
                    async with conn.execute(f"SELECT COUNT(*) FROM {table}") as cursor:
                        row = await cursor.fetchone()
                except sqlite3.OperationalError:
                    values.append(0)
                    continue
                values.append(int(row[0]) if row is not None else 0)
        return values[0], values[1]

    async def _marker_rows(self, path: Path) -> int:
        """读已搬记号，库不在按零计"""
        if not path.exists():
            return 0
        async with aiosqlite.connect(path) as conn:
            async with conn.execute("PRAGMA user_version") as cursor:
                row = await cursor.fetchone()
        return int(row[0]) if row is not None else 0

    async def _contents(self, path: Path, key: SessionKey) -> list[str]:
        """按序号取指定库一串消息正文"""
        async with aiosqlite.connect(path) as conn:
            async with conn.execute(
                "SELECT content FROM session_message WHERE session_key = ?"
                " ORDER BY seq",
                (key,),
            ) as cursor:
                rows = await cursor.fetchall()
        return [row[0] for row in rows]


class TestCarryRows(_CarryCase):
    """复制、落记号和幂等"""

    async def test_copies_both_tables_and_keeps_old(self) -> None:
        """两表行数对齐，旧库原行一行不删"""
        await self._seed_old(_GROUP, "群问答一", "群问答二")
        await self._seed_old(_PRIVATE, "私聊问答")

        await carry_sessions(self.conn, self.target)

        self.assertEqual(await self._counts(self.target), (2, 3))
        self.assertEqual(await self._counts(self.old), (2, 3))
        self.assertEqual(
            await self._contents(self.target, _GROUP), ["群问答一", "群问答二"]
        )

    async def test_second_run_is_idempotent(self) -> None:
        """跑第二遍记号在先即直接返回，行列数不变"""
        await self._seed_old(_GROUP, "问答")

        await carry_sessions(self.conn, self.target)
        before = await self._counts(self.target)
        await carry_sessions(self.conn, self.target)

        self.assertEqual(await self._counts(self.target), before)
        self.assertEqual(await self._counts(self.old), (1, 1))

    async def test_new_rows_are_not_overwritten(self) -> None:
        """同会话同序号的新行优先，两边内容都不动"""
        await self._seed_old(_GROUP, "旧库正文")
        self.target.parent.mkdir(parents=True, exist_ok=True)
        table = await get_session_table(self.target)
        await table.apply_patch(
            _GROUP,
            SessionPatchDTO(
                append=(
                    MessageDTO(role=ChatRole.USER, content="新库正文", created_at=1.0),
                    MessageDTO(
                        role=ChatRole.USER, content="新库第二条", created_at=2.0
                    ),
                )
            ),
        )
        await close_session_db()

        await carry_sessions(self.conn, self.target)

        self.assertEqual(
            await self._contents(self.target, _GROUP), ["新库正文", "新库第二条"]
        )
        self.assertEqual(await self._contents(self.old, _GROUP), ["旧库正文"])
        self.assertEqual(await self._marker_rows(self.target), 1)

    async def test_mixed_target_still_backfills_old_session(self) -> None:
        """目标已有别串新行也补旧行，旧 id 不撞新 id"""
        await self._seed_old(_GROUP, "旧群正文")
        self.target.parent.mkdir(parents=True, exist_ok=True)
        table = await get_session_table(self.target)
        await table.apply_patch(
            _PRIVATE,
            SessionPatchDTO(
                append=(
                    MessageDTO(
                        role=ChatRole.USER, content="私聊新正文一", created_at=1.0
                    ),
                    MessageDTO(
                        role=ChatRole.USER, content="私聊新正文二", created_at=2.0
                    ),
                )
            ),
        )
        await close_session_db()

        await carry_sessions(self.conn, self.target)

        self.assertEqual(await self._contents(self.target, _GROUP), ["旧群正文"])
        self.assertEqual(
            await self._contents(self.target, _PRIVATE),
            ["私聊新正文一", "私聊新正文二"],
        )
        self.assertEqual(await self._counts(self.target), (2, 3))
        self.assertEqual(await self._counts(self.old), (1, 1))
        self.assertEqual(await self._marker_rows(self.target), 1)

    async def test_cleared_target_is_not_refilled(self) -> None:
        """记号落库后目标被清空也不再搬回"""
        await self._seed_old(_GROUP, "问答")
        await carry_sessions(self.conn, self.target)
        table = await get_session_table(self.target)
        await table.delete_all()
        await close_session_db()

        await carry_sessions(self.conn, self.target)

        self.assertEqual(await self._counts(self.target), (0, 0))
        self.assertEqual(await self._counts(self.old), (1, 1))
        self.assertEqual(await self._marker_rows(self.target), 1)

    async def test_session_table_works_after_carry(self) -> None:
        """记号落库不碍 AI 侧读写"""
        await self._seed_old(_GROUP, "旧问答")
        await carry_sessions(self.conn, self.target)
        table = await get_session_table(self.target)

        loaded = await table.load(_GROUP)
        patched = await table.apply_patch(
            _GROUP,
            SessionPatchDTO(
                append=(
                    MessageDTO(
                        role=ChatRole.ASSISTANT, content="新回复", created_at=2.0
                    ),
                )
            ),
        )

        self.assertEqual([m.content for m in loaded.messages], ["旧问答"])
        self.assertEqual([m.content for m in patched.messages], ["旧问答", "新回复"])

    async def test_target_parent_is_created(self) -> None:
        """目标父目录不存在时自建"""
        await self._seed_old(_GROUP, "问答")
        nested = self.root / "nested" / "ai" / "db" / "sessions.db"

        await carry_sessions(self.conn, nested)

        self.assertTrue(nested.parent.is_dir())
        self.assertEqual(await self._counts(nested), (1, 1))


class TestCarrySkips(_CarryCase):
    """无事可搬时不动目标库"""

    async def test_missing_session_table_skips(self) -> None:
        """旧库没有会话表即整步跳过，不建目标库"""
        async with aiosqlite.connect(self.root / "plain.db") as conn:
            await conn.execute("CREATE TABLE other(x TEXT)")
            await conn.commit()
            await carry_sessions(conn, self.target)

        self.assertFalse(self.target.exists())

    async def test_empty_session_table_skips(self) -> None:
        """旧库会话表一行没有即跳过，不建目标库"""
        await carry_sessions(self.conn, self.target)

        self.assertFalse(self.target.exists())


class TestCarryEndToEnd(_CarryCase):
    """路径由插件属性算出，搬完 AI 侧读回旧行"""

    async def test_carried_rows_read_through_session_table(self) -> None:
        """替身视图算路径，临时库内端到端可读"""
        await self._seed_old(_GROUP, "旧库问答")
        config = AIConfig(
            cast(SourceConfig, SimpleNamespace(data_dir=self.root / "data" / "ai"))
        )
        await carry_sessions(self.conn, config.session_db)
        table = await get_session_table(config.session_db)

        loaded = await table.load(_GROUP)

        self.assertEqual([m.content for m in loaded.messages], ["旧库问答"])
        self.assertEqual(await self._counts(config.session_db), (1, 1))


class TestCarryFailure(_CarryCase):
    """目标打不开时旧数据不受影响"""

    async def test_failure_keeps_old_rows(self) -> None:
        """目标路径被目录占住即失败，旧行与目标目录都还在"""
        await self._seed_old(_GROUP, "问答")
        blocked = self.root / "blocked"
        blocked.mkdir()

        with self.assertRaises(sqlite3.OperationalError):
            await carry_sessions(self.conn, blocked)

        self.assertEqual(await self._counts(self.old), (1, 1))
        self.assertTrue(blocked.is_dir())


if __name__ == "__main__":
    unittest.main(verbosity=2)
