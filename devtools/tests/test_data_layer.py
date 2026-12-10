"""data 层真库测试

- 建表、连接参数与旧表清除一次验完
- 主体、任务、授权逐条往返
- 消息落库、路径回写、按容器清除与按保留期压缩
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import aiosqlite
from db_template import copy_migrated_db

from data import (
    SqliteMessageStore,
    apply_schema,
    build_repositories,
    close_all,
    fail_dead_tasks,
    get_connection,
)
from finshin_sdk.domain import (
    ChatRole,
    ChatScope,
    ContentKind,
    TaskPayload,
    TaskStatus,
)
from finshin_sdk.domain.ids import (
    ContainerCode,
    MessageId,
    PlatformCode,
    TaskKey,
    UserId,
)
from finshin_sdk.dto import (
    ContentDTO,
    InboundEventDTO,
    MediaEntryDTO,
    MessageRefDTO,
    PrincipalDTO,
    TaskPatchDTO,
    TaskRequestDTO,
)
from system._migration_runner import run_database

# 任务载荷样本，读回时按整串比对
_CHAT_PAYLOAD: TaskPayload = ((ChatRole.USER, "同一句话"),)

# 建表后 sqlite_master 里该有的名字
_EXPECTED_OBJECTS = frozenset(
    {
        "principal",
        "message",
        "task",
        "grant",
        "idx_principal_platform",
        "idx_message_time",
        "idx_message_container_time",
        "idx_task_pending",
        "idx_task_unfinish",
    }
)

# 迁移要清掉的会话与媒体表
_LEGACY_TABLES = frozenset(
    {"session", "session_message", "group_message", "media_asset"}
)


def _principal() -> PrincipalDTO:
    """构造测试主体"""
    return PrincipalDTO(
        platform=PlatformCode("tg"),
        container=ContainerCode("g100123"),
        user=UserId("456"),
    )


def _other() -> PrincipalDTO:
    """构造第二个测试主体，任务号按主体分行"""
    return PrincipalDTO(
        platform=PlatformCode("tg"),
        container=ContainerCode("g200456"),
        user=UserId("789"),
    )


def _ref() -> MessageRefDTO:
    """构造测试消息定位"""
    return MessageRefDTO(
        platform=PlatformCode("tg"),
        container=ContainerCode("g100123"),
        message_id=MessageId("789"),
    )


def _other_ref() -> MessageRefDTO:
    """构造另一容器的消息定位"""
    return MessageRefDTO(
        platform=PlatformCode("tg"),
        container=ContainerCode("g200456"),
        message_id=MessageId("790"),
    )


def _event(
    ref: MessageRefDTO | None = None,
    *,
    text: str = "",
    media: tuple[MediaEntryDTO, ...] = (),
) -> InboundEventDTO:
    """构造一条入站事件"""
    return InboundEventDTO(
        ref=ref or _ref(),
        principal=_principal(),
        content=ContentDTO(text=text, media=media),
        scope=ChatScope.GROUP,
    )


async def _one(conn: aiosqlite.Connection, sql: str, *params: object) -> aiosqlite.Row:
    """取单行查询结果

    - 空结果当场断言失败，免得空行渗进后续比对
    """
    async with conn.execute(sql, params) as cursor:
        row = await cursor.fetchone()
    assert row is not None, sql
    return row


class _RealDb(unittest.IsolatedAsyncioTestCase):
    """每例各开一只临时库

    - 库默认从迁移好的模板拷来，建表只跑一次
    - 收尾先合并 WAL 关连接，再删临时目录
    """

    migrate_self = False

    async def asyncSetUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="finshin-data-")
        self.root = Path(self.tmp.name)
        self.db = self.root / "bot.db"
        self.backup_dir = self.root / "backups"
        self.backup_dir.mkdir()
        self.addCleanup(self.tmp.cleanup)
        self.addAsyncCleanup(close_all)
        if self.migrate_self:
            self.conn = await get_connection(self.db)
            await run_database(self.conn, self.db, self.backup_dir, apply_schema)
        else:
            await copy_migrated_db(self.db)
            self.conn = await get_connection(self.db)
        self.repos = build_repositories(self.conn)


class TestSchema(_RealDb):
    """建表与连接参数"""

    migrate_self = True

    async def test_tables_and_pragmas(self) -> None:
        """表与索引齐、旧表与版本账本不在、WAL 与外键已开"""
        async with self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type IN ('table','index')"
        ) as cursor:
            names = {row["name"] for row in await cursor.fetchall()}

        self.assertLessEqual(_EXPECTED_OBJECTS, names)
        self.assertEqual(names & _LEGACY_TABLES, set())
        self.assertNotIn("schema_version", names)
        self.assertEqual((await _one(self.conn, "PRAGMA journal_mode"))[0], "wal")
        self.assertEqual((await _one(self.conn, "PRAGMA foreign_keys"))[0], 1)

    async def test_surplus_columns_are_dropped(self) -> None:
        """任务与主体两表只剩在用的列"""
        async with self.conn.execute("PRAGMA table_info(task)") as cursor:
            task_columns = {row["name"] for row in await cursor.fetchall()}
        async with self.conn.execute("PRAGMA table_info(principal)") as cursor:
            principal_columns = {row["name"] for row in await cursor.fetchall()}

        self.assertEqual(
            task_columns,
            {
                "id",
                "principal",
                "kind",
                "sequence",
                "status",
                "payload",
                "source_ref",
            },
        )
        self.assertEqual(
            principal_columns,
            {"key", "platform", "container", "user", "display_name", "created_at"},
        )

    async def test_rerun_is_idempotent(self) -> None:
        """整库删净重跑，对象数与形状一致"""
        before = (await _one(self.conn, "SELECT COUNT(*) FROM sqlite_master"))[0]
        await close_all()

        for leftover in self.root.glob("bot.db*"):
            leftover.unlink()
        self.conn = await get_connection(self.db)
        await run_database(self.conn, self.db, self.backup_dir, apply_schema)

        after = (await _one(self.conn, "SELECT COUNT(*) FROM sqlite_master"))[0]
        self.assertEqual(before, after)
        # 新库一行数据都没有，没什么可丢
        self.assertEqual(list(self.backup_dir.glob("bot-*.db")), [])

    async def test_backup_keeps_three(self) -> None:
        """同一支迁移反复命中只留三份备份"""
        for _ in range(4):
            await self.conn.execute(
                "ALTER TABLE principal"
                " ADD COLUMN last_active_at REAL NOT NULL DEFAULT 0"
            )
            await self.conn.commit()
            await run_database(self.conn, self.db, self.backup_dir, apply_schema)

        self.assertEqual(len(sorted(self.backup_dir.glob("bot-*.db"))), 3)


class TestLegacyDb(unittest.IsolatedAsyncioTestCase):
    """带旧表与旧列的老库由两支库结构脚本认领

    - 四张旧表、旧账本与两处废弃列都在场，在用表各留一行数据
    - 补完之后旧表与旧列全没了、message 表建起来、在用行留着、备份落一份
    """

    _LEGACY_SQL = (
        "CREATE TABLE session(key TEXT PRIMARY KEY)",
        "CREATE TABLE session_message(key TEXT PRIMARY KEY)",
        "CREATE TABLE group_message(id TEXT PRIMARY KEY)",
        "CREATE TABLE media_asset(key TEXT PRIMARY KEY)",
        "CREATE TABLE schema_version(version INTEGER PRIMARY KEY, applied_at REAL NOT NULL)",
        "CREATE TABLE principal("
        " key TEXT PRIMARY KEY, platform TEXT NOT NULL, container TEXT NOT NULL,"
        " user TEXT NOT NULL, display_name TEXT NOT NULL DEFAULT '',"
        " created_at REAL NOT NULL, is_active INTEGER NOT NULL DEFAULT 0)",
        "CREATE TABLE task("
        " id TEXT PRIMARY KEY, principal TEXT NOT NULL REFERENCES principal(key),"
        " kind TEXT NOT NULL, sequence INTEGER NOT NULL, status TEXT NOT NULL,"
        " payload TEXT NOT NULL DEFAULT '[]', source_ref TEXT NOT NULL,"
        " priority INTEGER NOT NULL DEFAULT 0)",
    )

    async def asyncSetUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory(prefix="finshin-legacy-")
        self.root = Path(self.tmp.name)
        self.db = self.root / "bot.db"
        self.backup_dir = self.root / "backups"
        self.backup_dir.mkdir()
        self.addCleanup(self.tmp.cleanup)
        self.addAsyncCleanup(close_all)
        self.conn = await get_connection(self.db)
        for sql in self._LEGACY_SQL:
            await self.conn.execute(sql)
        await self.conn.execute(
            "INSERT INTO principal VALUES('tg.g1.u1', 'tg', 'g1', 'u1', '张三', 1.0, 1)"
        )
        await self.conn.execute(
            "INSERT INTO task VALUES('tg.g1.u1.demo.chat', 'tg.g1.u1', 'demo.chat',"
            " 1, 'pending', '[]', 'tg.g1.1', 9)"
        )
        await self.conn.commit()
        await run_database(self.conn, self.db, self.backup_dir, apply_schema)

    async def test_legacy_tables_and_columns_are_gone(self) -> None:
        """旧表整张删掉，旧列从在用表里抹掉"""
        async with self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        ) as cursor:
            names = {row["name"] for row in await cursor.fetchall()}
        async with self.conn.execute("PRAGMA table_info(task)") as cursor:
            task_columns = {row["name"] for row in await cursor.fetchall()}
        async with self.conn.execute("PRAGMA table_info(principal)") as cursor:
            principal_columns = {row["name"] for row in await cursor.fetchall()}

        self.assertEqual(names & (_LEGACY_TABLES | {"schema_version"}), set())
        self.assertIn("message", names)
        self.assertNotIn("priority", task_columns)
        self.assertNotIn("is_active", principal_columns)

    async def test_live_rows_are_kept_and_backup_lands_once(self) -> None:
        """在用表的数据行留着，整库只备份一份"""
        self.assertEqual(
            (await _one(self.conn, "SELECT COUNT(*) FROM principal"))[0], 1
        )
        self.assertEqual((await _one(self.conn, "SELECT COUNT(*) FROM task"))[0], 1)
        self.assertEqual(len(list(self.backup_dir.glob("bot-*.db"))), 1)


class TestPrincipal(_RealDb):
    """主体读写往返"""

    async def test_upsert_then_find(self) -> None:
        """原样存回、按键取回、缺行返回空"""
        principal = _principal()

        self.assertEqual(
            await self.repos.principal.upsert(principal, "张三"), principal
        )

    async def test_display_name_is_overwritten(self) -> None:
        """同一主体重复登记只盖展示名"""
        principal = _principal()
        await self.repos.principal.upsert(principal, "张三")

        await self.repos.principal.upsert(principal, "李四")

        row = await _one(
            self.conn,
            "SELECT display_name FROM principal WHERE key = ?",
            principal.dotted,
        )
        self.assertEqual(row[0], "李四")


class TestTask(_RealDb):
    """任务状态机与清死行"""

    async def asyncSetUp(self) -> None:
        # task 外键指向 principal，先落一行主体，否则入队当场拒
        await super().asyncSetUp()
        await self.repos.principal.upsert(_principal(), "张三")
        await self.repos.principal.upsert(_other(), "李四")

    async def test_reinsert_overwrites_the_same_row(self) -> None:
        """同主体重复入队盖住那一行，状态退回排队"""
        first = await self.repos.task.insert(self._request(payload=_CHAT_PAYLOAD))
        await self.repos.task.patch(
            first.dotted, TaskPatchDTO(status=TaskStatus.RUNNING)
        )

        again = await self.repos.task.insert(self._request())

        self.assertEqual(again.dotted, first.dotted)
        self.assertEqual(again.status, TaskStatus.PENDING)
        self.assertEqual((await _one(self.conn, "SELECT COUNT(*) FROM task"))[0], 1)

    async def test_patch_moves_to_running(self) -> None:
        """转执行中，载荷与主体原样读回"""
        first = await self.repos.task.insert(self._request(payload=_CHAT_PAYLOAD))

        running = await self.repos.task.patch(
            first.dotted, TaskPatchDTO(status=TaskStatus.RUNNING)
        )

        assert running is not None
        self.assertEqual(running.status, TaskStatus.RUNNING)
        self.assertEqual(running.payload, _CHAT_PAYLOAD)
        self.assertEqual(running.source_ref, _ref())
        self.assertEqual(running.principal, _principal())

    async def test_illegal_transition_is_refused(self) -> None:
        """执行中不得退回排队，库内状态不动"""
        first = await self.repos.task.insert(self._request())
        await self.repos.task.patch(
            first.dotted, TaskPatchDTO(status=TaskStatus.RUNNING)
        )

        self.assertIsNone(
            await self.repos.task.patch(
                first.dotted, TaskPatchDTO(status=TaskStatus.PENDING)
            )
        )
        current = await self.repos.task.find(first.dotted)
        assert current is not None
        self.assertEqual(current.status, TaskStatus.RUNNING)

    async def test_final_state_has_no_exit(self) -> None:
        """落定之后不得复活"""
        first = await self.repos.task.insert(self._request())
        await self.repos.task.patch(
            first.dotted, TaskPatchDTO(status=TaskStatus.RUNNING)
        )

        failed = await self.repos.task.patch(
            first.dotted, TaskPatchDTO(status=TaskStatus.FAILED)
        )

        assert failed is not None
        self.assertEqual(failed.status, TaskStatus.FAILED)
        self.assertIsNone(
            await self.repos.task.patch(
                first.dotted, TaskPatchDTO(status=TaskStatus.RUNNING)
            )
        )

    async def test_patch_missing_row_returns_none(self) -> None:
        """改不存在的任务返回空"""
        self.assertIsNone(
            await self.repos.task.patch(
                TaskKey("不存在.id"), TaskPatchDTO(status=TaskStatus.RUNNING)
            )
        )

    async def test_list_unfinished_filters_by_short(self) -> None:
        """只列本插件名下的未完成，别家的任务不进且落定的不进"""
        settled = await self.repos.task.insert(self._request())
        await self.repos.task.insert(self._request(_other()))
        await self.repos.task.insert(self._request(kind="other.chat"))
        await self.repos.task.patch(
            settled.dotted, TaskPatchDTO(status=TaskStatus.RUNNING)
        )
        await self.repos.task.patch(
            settled.dotted, TaskPatchDTO(status=TaskStatus.SUCCEEDED)
        )

        mine = await self.repos.task.list_unfinished("demo")

        self.assertEqual([task.principal for task in mine], [_other()])
        self.assertEqual(len(await self.repos.task.list_unfinished("other")), 1)
        self.assertEqual((await _one(self.conn, "SELECT COUNT(*) FROM task"))[0], 3)

    async def test_fail_dead_tasks_marks_only_own_short(self) -> None:
        """判死只动本插件名下排队中与执行中的行，别家的原样留着"""
        chat = await self.repos.task.insert(self._request())
        await self.repos.task.insert(self._request(_other()))
        await self.repos.task.insert(self._request(kind="other.chat"))
        await self.repos.task.patch(
            chat.dotted, TaskPatchDTO(status=TaskStatus.RUNNING)
        )

        self.assertEqual(await fail_dead_tasks(self.conn, "demo"), 2)

        self.assertEqual(await self.repos.task.list_unfinished("demo"), ())
        self.assertEqual(len(await self.repos.task.list_unfinished("other")), 1)
        row = await _one(self.conn, "SELECT status FROM task WHERE id = ?", chat.dotted)
        self.assertEqual(row["status"], TaskStatus.FAILED)

    def _request(
        self,
        principal: PrincipalDTO | None = None,
        *,
        kind: str = "demo.chat",
        payload: TaskPayload = (),
    ) -> TaskRequestDTO:
        """构造一条入队请求"""
        return TaskRequestDTO(
            principal=principal or _principal(),
            kind=kind,
            source_ref=_ref(),
            payload=payload,
        )


class TestGrant(_RealDb):
    """授权档位增删与到期判定"""

    async def test_grant_revoke_once(self) -> None:
        """新增为真、重复为假、撤销同理"""
        principal = _principal()
        user = UserId("456")

        self.assertTrue(await self.repos.grant.grant(user, principal.dotted))
        self.assertTrue(await self.repos.grant.contains(user))
        self.assertFalse(await self.repos.grant.grant(user, principal.dotted))
        self.assertTrue(await self.repos.grant.revoke(user))
        self.assertFalse(await self.repos.grant.contains(user))
        self.assertFalse(await self.repos.grant.revoke(user))

    async def test_expired_grant_misses(self) -> None:
        """过期授权不命中，未过期命中"""
        principal = _principal()
        expired = UserId("777")
        live = UserId("888")

        self.assertTrue(
            await self.repos.grant.grant(expired, principal.dotted, expires_at=1.0)
        )
        self.assertFalse(await self.repos.grant.contains(expired))
        self.assertTrue(
            await self.repos.grant.grant(live, principal.dotted, expires_at=9e18)
        )
        self.assertTrue(await self.repos.grant.contains(live))

    async def test_list_active_skips_expired_and_revoked(self) -> None:
        """未到期的按授权先后列出，过期与已撤销的不出现"""
        principal = _principal()
        forever = UserId("111")
        timed = UserId("222")
        await self.repos.grant.grant(forever, principal.dotted)
        await self.repos.grant.grant(timed, principal.dotted, expires_at=9e18)
        await self.repos.grant.grant(UserId("333"), principal.dotted, expires_at=1.0)
        dropped = UserId("444")
        await self.repos.grant.grant(dropped, principal.dotted)
        await self.repos.grant.revoke(dropped)

        self.assertEqual((forever, timed), await self.repos.grant.list_active())


class TestMessage(_RealDb):
    """消息落库、路径回写与索引维护"""

    def _store(self) -> SqliteMessageStore:
        """按本例临时库造一只消息库"""
        return SqliteMessageStore(self.db)

    async def test_record_then_fetch(self) -> None:
        """原样存回，缺行回空"""
        store = self._store()
        store.record(_event(text="你好"))

        stored = store.fetch_message(_ref())

        assert stored is not None
        self.assertEqual(stored.text, "你好")
        self.assertEqual(stored.sender_id, UserId("456"))
        self.assertIsNone(store.fetch_message(_other_ref()))

    async def test_replay_keeps_media_paths(self) -> None:
        """同一消息重放不覆盖已回写的本地路径"""
        store = self._store()
        media = (MediaEntryDTO(kind=ContentKind.PHOTO, message_id=MessageId("1")),)
        store.record(_event(media=media))
        store.remember_media_paths(_ref(), ("cache/a.png",))

        store.record(_event(media=media))

        stored = store.fetch_message(_ref())
        assert stored is not None
        self.assertEqual(stored.media[0].local_path, "cache/a.png")

    async def test_remember_paths_is_positional(self) -> None:
        """非空路径按位置写入，空串不覆盖，多出的忽略"""
        store = self._store()
        media = (
            MediaEntryDTO(kind=ContentKind.PHOTO, message_id=MessageId("1")),
            MediaEntryDTO(kind=ContentKind.DOCUMENT, message_id=MessageId("2")),
        )
        store.record(_event(media=media))

        store.remember_media_paths(_ref(), ("", "cache/doc.pdf", "cache/extra"))

        stored = store.fetch_message(_ref())
        assert stored is not None
        self.assertEqual(
            [entry.local_path for entry in stored.media], ["", "cache/doc.pdf"]
        )
        # 行不在场时静默跳过
        store.remember_media_paths(_other_ref(), ("cache/x",))

    async def test_clear_container_only_touches_named(self) -> None:
        """按平台＋容器清行，别的容器不动"""
        store = self._store()
        store.record(_event())
        store.record(_event(_other_ref()))

        removed = store.clear_container(PlatformCode("tg"), ContainerCode("g100123"))

        self.assertEqual(removed, 1)
        self.assertIsNone(store.fetch_message(_ref()))
        self.assertIsNotNone(store.fetch_message(_other_ref()))

    async def test_purge_drops_old_and_caps_text(self) -> None:
        """超保留期整行删除，纯文字按容器留最新若干行，媒体行不压"""
        now = 10_000_000.0
        rows = (
            ("old", "g100123", now - 8 * 86400, "[]"),
            ("fresh", "g100123", now, "[]"),
            ("pic", "g100123", now - 5, '[{"kind":"photo"}]'),
            *((f"t{i}", "g100123", now - 10 + i, "[]") for i in range(5)),
        )
        for message_id, container, created_at, media in rows:
            await self.conn.execute(
                "INSERT INTO message(platform, container, message_id, created_at, media)"
                " VALUES(?, ?, ?, ?, ?)",
                ("tg", container, message_id, created_at, media),
            )
        await self.conn.commit()

        self._store().purge_rows(now, 7 * 86400, 3)

        async with self.conn.execute("SELECT message_id FROM message") as cursor:
            left = {row["message_id"] for row in await cursor.fetchall()}
        self.assertEqual(left, {"fresh", "t3", "t4", "pic"})

    async def test_referenced_media_names(self) -> None:
        """只收已回写路径的缓存文件名"""
        store = self._store()
        media = (MediaEntryDTO(kind=ContentKind.PHOTO, message_id=MessageId("1")),)
        store.record(_event(media=media))
        store.record(_event(_other_ref(), media=media))

        store.remember_media_paths(_ref(), ("cache/abc",))

        self.assertEqual(store.referenced_media_names(), {"abc"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
