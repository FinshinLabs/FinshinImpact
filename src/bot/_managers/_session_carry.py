"""旧库会话行搬运

- 只读旧库两表，复制进 AI 会话库
- 目标对象按旧库定义建，已有即跳过
- 复制后核对行数，目标少于旧库即失败
"""

from pathlib import Path

import aiosqlite

_SESSION_TABLE = "session"
_MESSAGE_TABLE = "session_message"
_MESSAGE_INDEX = "idx_message_seq"

# 建表按旧库现存的这些对象来
_OBJECTS = (_SESSION_TABLE, _MESSAGE_TABLE, _MESSAGE_INDEX)

_MESSAGE_COLUMNS = (
    "session_key",
    "seq",
    "role",
    "sender_id",
    "sender_name",
    "content",
    "created_at",
)
_MESSAGE_FIELDS = ", ".join(_MESSAGE_COLUMNS)
_MESSAGE_PARAMS = ", ".join("?" for _ in _MESSAGE_COLUMNS)


async def carry_sessions(conn: aiosqlite.Connection, target: Path) -> None:
    """把旧库会话行复制进 AI 会话库

    - 旧库没有会话表或一行都没有即跳过
    - 有记号即不再复制，目标被清空也一样
    - 一律先复制再核数，通过才落记号
    - 旧库全程只读，失败时不落记号
    """
    if not await _has_object(conn, _SESSION_TABLE):
        return
    old = await _counts(conn)
    if old[0] == 0:
        return

    target.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(target) as target_conn:
        await _prepare_target(conn, target_conn)
        if await _has_marker(target_conn):
            return
        await _copy_rows(conn, target_conn)
        await target_conn.commit()
        if not _covers(await _counts(target_conn), old):
            raise RuntimeError("AI 会话库行数少于旧库")
        await _mark_done(target_conn)


async def _counts(conn: aiosqlite.Connection) -> tuple[int, int]:
    """数会话与消息两表行数"""
    values: list[int] = []
    for table in (_SESSION_TABLE, _MESSAGE_TABLE):
        if not await _has_object(conn, table):
            values.append(0)
            continue
        async with conn.execute(f"SELECT COUNT(*) FROM {table}") as cursor:
            row = await cursor.fetchone()
        values.append(int(row[0]) if row is not None else 0)
    return values[0], values[1]


async def _has_object(conn: aiosqlite.Connection, name: str) -> bool:
    """判断库里有没有这张表或索引"""
    async with conn.execute(
        "SELECT 1 FROM sqlite_master WHERE name = ?", (name,)
    ) as cursor:
        return await cursor.fetchone() is not None


async def _has_marker(conn: aiosqlite.Connection) -> bool:
    """读目标库的已搬记号"""
    async with conn.execute("PRAGMA user_version") as cursor:
        row = await cursor.fetchone()
    return row is not None and int(row[0]) > 0


async def _mark_done(conn: aiosqlite.Connection) -> None:
    """置已搬记号并提交"""
    await conn.execute("PRAGMA user_version = 1")
    await conn.commit()


async def _prepare_target(
    conn: aiosqlite.Connection, target_conn: aiosqlite.Connection
) -> None:
    """按旧库定义补建目标缺的对象"""
    for name in _OBJECTS:
        if await _has_object(target_conn, name):
            continue
        async with conn.execute(
            "SELECT sql FROM sqlite_master WHERE name = ?", (name,)
        ) as cursor:
            row = await cursor.fetchone()
        if row is not None and row[0]:
            await target_conn.execute(row[0])
    await target_conn.commit()


async def _copy_rows(
    conn: aiosqlite.Connection, target_conn: aiosqlite.Connection
) -> None:
    """先会话后消息按显式列复制

    - 目标已有同键同序号的行跳过
    """
    async with conn.execute(f"SELECT key FROM {_SESSION_TABLE}") as cursor:
        sessions = await cursor.fetchall()
    await target_conn.executemany(
        f"INSERT OR IGNORE INTO {_SESSION_TABLE}(key) VALUES(?)",
        [(row[0],) for row in sessions],
    )

    if not await _has_object(conn, _MESSAGE_TABLE):
        return
    async with conn.execute(
        f"SELECT {_MESSAGE_FIELDS} FROM {_MESSAGE_TABLE}"
    ) as cursor:
        messages = await cursor.fetchall()
    await target_conn.executemany(
        f"INSERT OR IGNORE INTO {_MESSAGE_TABLE}({_MESSAGE_FIELDS})"
        f" VALUES({_MESSAGE_PARAMS})",
        [tuple(row) for row in messages],
    )


def _covers(now: tuple[int, int], old: tuple[int, int]) -> bool:
    """目标两表行数都不少于旧库"""
    return now[0] >= old[0] and now[1] >= old[1]
