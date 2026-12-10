"""当前库形状

- 只写最新形状的建表与建索引语句，全部 IF NOT EXISTS
- 启动先认领旧形状迁移，再跑这里补齐缺的表与索引
"""

import aiosqlite

_TABLES: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS principal(
        key          TEXT PRIMARY KEY,
        platform     TEXT NOT NULL,
        container    TEXT NOT NULL,
        user         TEXT NOT NULL,
        display_name TEXT NOT NULL DEFAULT '',
        created_at   REAL NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_principal_platform ON principal(platform)",
    """
    CREATE TABLE IF NOT EXISTS message(
        platform          TEXT NOT NULL,
        container         TEXT NOT NULL,
        message_id        TEXT NOT NULL,
        sender_id         TEXT NOT NULL DEFAULT '',
        sender_name       TEXT NOT NULL DEFAULT '',
        created_at        REAL NOT NULL,
        text              TEXT NOT NULL DEFAULT '',
        media             TEXT NOT NULL DEFAULT '[]',
        reply_sender_id   TEXT NOT NULL DEFAULT '',
        reply_sender_name TEXT NOT NULL DEFAULT '',
        reply_text        TEXT NOT NULL DEFAULT '',
        reply_kind        TEXT NOT NULL DEFAULT 'text',
        reply_to_bot      INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY (platform, container, message_id)
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_message_time ON message(created_at)",
    "CREATE INDEX IF NOT EXISTS idx_message_container_time"
    " ON message(platform, container, created_at)",
    """
    CREATE TABLE IF NOT EXISTS task(
        id         TEXT PRIMARY KEY,
        principal  TEXT NOT NULL REFERENCES principal(key) ON DELETE CASCADE,
        kind       TEXT NOT NULL,
        sequence   INTEGER NOT NULL,
        status     TEXT NOT NULL,
        payload    TEXT NOT NULL DEFAULT '[]',
        source_ref TEXT NOT NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_task_pending ON task(principal, status, sequence)",
    "CREATE INDEX IF NOT EXISTS idx_task_unfinish ON task(status)",
    """
    CREATE TABLE IF NOT EXISTS grant(
        user_key   TEXT PRIMARY KEY,
        granted_by TEXT NOT NULL,
        expires_at REAL,
        created_at REAL NOT NULL
    )
    """,
)


async def apply_schema(conn: aiosqlite.Connection) -> None:
    """补齐最新形状的表与索引"""
    for ddl in _TABLES:
        await conn.execute(ddl)
