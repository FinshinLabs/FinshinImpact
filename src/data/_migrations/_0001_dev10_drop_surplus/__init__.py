"""dev10 抹掉旧库的废弃列与旧账本

- 只认旧形状：按 PRAGMA table_info 判列在不在，在就删
- 重复执行无副作用，跑完即为最新形状
- 旧索引先撤，建表语句在 _schema 里按最新形状重建
- 旧的 schema_version 账本表一并撤掉
"""

import aiosqlite

# 旧账本表，最新形状不再记账
_OLD_LEDGER = "schema_version"

# 待删的表与列
_DEAD_COLUMNS: tuple[tuple[str, str], ...] = (
    ("task", "priority"),
    ("task", "dedupe_key"),
    ("task", "created_at"),
    ("task", "started_at"),
    ("task", "finished_at"),
    ("task", "error"),
    ("principal", "last_active_at"),
    ("principal", "is_active"),
    ("session", "container_name"),
    ("session", "last_active_at"),
    ("session", "is_active"),
    ("session", "summary"),
)

# 建在这些旧列上的索引，删列前先撤
_DROPPED_INDEXES: tuple[str, ...] = (
    "idx_task_pending",
    "idx_task_dedupe",
    "idx_principal_stale",
)


async def matches(conn: aiosqlite.Connection) -> bool:
    """旧账本还在或任一旧列还在即命中"""
    if await _has_table(conn, _OLD_LEDGER):
        return True
    return any(
        [await _has_column(conn, table, column) for table, column in _DEAD_COLUMNS]
    )


async def apply(conn: aiosqlite.Connection) -> bool:
    """撤旧账本、旧索引并逐列删除，交出是否动过"""
    moved = False
    if await _has_table(conn, _OLD_LEDGER):
        await conn.execute(f"DROP TABLE {_OLD_LEDGER}")
        moved = True

    for name in _DROPPED_INDEXES:
        if await _has_index(conn, name):
            await conn.execute(f"DROP INDEX IF EXISTS {name}")
            moved = True

    for table, column in _DEAD_COLUMNS:
        if await _has_column(conn, table, column):
            await conn.execute(f"ALTER TABLE {table} DROP COLUMN {column}")
            moved = True
    return moved


async def _has_column(conn: aiosqlite.Connection, table: str, column: str) -> bool:
    """判断表里有没有这一列"""
    async with conn.execute(f"PRAGMA table_info({table})") as cursor:
        rows = await cursor.fetchall()
    return any(row["name"] == column for row in rows)


async def _has_index(conn: aiosqlite.Connection, name: str) -> bool:
    """判断库里有没有这只索引"""
    async with conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'index' AND name = ?", (name,)
    ) as cursor:
        return await cursor.fetchone() is not None


async def _has_table(conn: aiosqlite.Connection, name: str) -> bool:
    """判断库里有没有这张表"""
    async with conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (name,)
    ) as cursor:
        return await cursor.fetchone() is not None
