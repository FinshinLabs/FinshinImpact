"""AI 会话库

- 自建 session 与 session_message 两表与唯一索引
- 按事件循环与库路径缓存连接
- 关闭前把 WAL 合并回主文件
"""

import asyncio
from pathlib import Path
from typing import cast

import aiosqlite

from finshin_sdk.domain import ChatRole
from finshin_sdk.domain.ids import ContainerCode, PlatformCode, SessionKey, UserId
from finshin_sdk.dto import MessageDTO, SessionDTO, SessionPatchDTO

_TABLES: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS session(
        key     TEXT PRIMARY KEY
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS session_message(
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        session_key TEXT NOT NULL REFERENCES session(key) ON DELETE CASCADE,
        seq         INTEGER NOT NULL,
        role        TEXT NOT NULL,
        sender_id   TEXT NOT NULL DEFAULT '',
        sender_name TEXT NOT NULL DEFAULT '',
        content     TEXT NOT NULL,
        created_at  REAL NOT NULL
    )
    """,
    "CREATE UNIQUE INDEX IF NOT EXISTS idx_message_seq ON session_message(session_key, seq)",
)


class SessionTable:
    """会话表的 SQLite 实装

    - 按会话键读写两表
    - 删会话行即连同其消息一起删
    """

    def __init__(self, conn: aiosqlite.Connection) -> None:
        self._conn = conn

    async def load(
        self, session_key: SessionKey, limit: int | None = None
    ) -> SessionDTO:
        """加载会话快照

        - 会话行不存在返回空快照
        - 带条数上限时只取尾部若干条
        """
        platform, container = _split_session_key(session_key)
        return SessionDTO(
            platform=platform,
            container=container,
            messages=await self._messages(session_key, limit),
        )

    async def apply_patch(
        self, session_key: SessionKey, patch: SessionPatchDTO
    ) -> SessionDTO:
        """应用会话增量

        - 重置即清空历史
        - 追加按当前最大序号续排
        """
        await self._ensure_session(session_key)

        if patch.reset_to_system:
            await self._conn.execute(
                "DELETE FROM session_message WHERE session_key = ?", (session_key,)
            )

        if patch.append:
            seq = await self._next_seq(session_key)
            for message in patch.append:
                await self._conn.execute(
                    "INSERT INTO session_message(session_key, seq, role, sender_id,"
                    " sender_name, content, created_at) VALUES(?, ?, ?, ?, ?, ?, ?)",
                    (
                        session_key,
                        seq,
                        message.role,
                        message.sender_id,
                        message.sender_name,
                        message.content,
                        message.created_at,
                    ),
                )
                seq += 1

        await self._conn.commit()
        return await self.load(session_key)

    async def delete(self, session_key: SessionKey) -> int:
        """按会话键清除会话及其消息"""
        async with self._conn.execute(
            "DELETE FROM session WHERE key = ?", (session_key,)
        ) as cursor:
            removed = cursor.rowcount
        await self._conn.commit()
        return removed

    async def delete_all(self) -> None:
        """清除全部会话及其消息"""
        await self._conn.execute("DELETE FROM session")
        await self._conn.commit()

    async def delete_idle(self, before: float) -> int:
        """清除最后问答时间早于界限的会话

        - 没有消息的会话一并清掉
        """
        async with self._conn.execute(
            "DELETE FROM session WHERE COALESCE("
            "(SELECT MAX(created_at) FROM session_message "
            "WHERE session_message.session_key = session.key), 0) < ?",
            (before,),
        ) as cursor:
            removed = cursor.rowcount
        await self._conn.commit()
        return removed

    async def close(self) -> None:
        """合并 WAL 并关闭连接"""
        await self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        await self._conn.close()

    async def _messages(
        self, session_key: SessionKey, limit: int | None
    ) -> tuple[MessageDTO, ...]:
        """按序号升序取会话消息"""
        sql = (
            "SELECT role, content, sender_id, sender_name, created_at "
            "FROM session_message WHERE session_key = ?"
        )
        params: tuple[object, ...] = (session_key,)
        if limit is None:
            sql += " ORDER BY seq"
        else:
            # 先截尾部再倒排，返回顺序仍是升序
            sql += " ORDER BY seq DESC LIMIT ?"
            params = (session_key, limit)

        async with self._conn.execute(sql, params) as cursor:
            rows = list(await cursor.fetchall())

        if limit is not None:
            rows.reverse()
        return tuple(
            MessageDTO(
                role=ChatRole(row["role"]),
                content=row["content"],
                created_at=row["created_at"],
                sender_id=UserId(row["sender_id"]),
                sender_name=row["sender_name"],
            )
            for row in rows
        )

    async def _ensure_session(self, session_key: SessionKey) -> None:
        """补建缺失的会话行"""
        await self._conn.execute(
            "INSERT OR IGNORE INTO session(key) VALUES(?)", (session_key,)
        )

    async def _next_seq(self, session_key: SessionKey) -> int:
        """取会话内下一个消息序号"""
        async with self._conn.execute(
            "SELECT COALESCE(MAX(seq), 0) + 1 FROM session_message WHERE session_key = ?",
            (session_key,),
        ) as cursor:
            # 聚合查询恒有一行
            row = cast("aiosqlite.Row", await cursor.fetchone())
        return int(row[0])


# 键含库路径，同循环换库文件另开一条，测试用临时库不串
_session_tables: dict[tuple[asyncio.AbstractEventLoop, Path], SessionTable] = {}


async def get_session_table(db_path: Path) -> SessionTable:
    """取出当前事件循环的会话表

    - 同一循环同一库复用一条连接
    - 首次打开即建表并设连接级参数
    """
    key = (asyncio.get_running_loop(), db_path)
    cached = _session_tables.get(key)
    if cached is not None:
        return cached

    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = await aiosqlite.connect(db_path)
    conn.row_factory = aiosqlite.Row
    await conn.execute("PRAGMA journal_mode=WAL")
    await conn.execute("PRAGMA foreign_keys=ON")
    for ddl in _TABLES:
        await conn.execute(ddl)
    await conn.commit()
    table = SessionTable(conn)
    _session_tables[key] = table
    return table


async def close_session_db() -> None:
    """合并并关闭全部会话库连接

    - 把 -wal 文件截成 0 字节
    """
    for key, table in list(_session_tables.items()):
        _session_tables.pop(key, None)
        await table.close()


def _split_session_key(session_key: SessionKey) -> tuple[PlatformCode, ContainerCode]:
    """拆会话键为平台与容器段"""
    platform, _, container = session_key.partition(".")
    return PlatformCode(platform), ContainerCode(container)
