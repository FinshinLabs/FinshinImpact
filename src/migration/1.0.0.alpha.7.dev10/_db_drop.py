"""dev10 库结构删除声明

- 按旧账本、旧索引、废弃列、4 张旧表的顺序逐条删
- 只声明删除，建表与补索引归主仓数据层的 apply_schema
"""

from finshin_sdk.migration import DbChange, DbPlan, DbTarget

DB_CHANGES: DbPlan = (
    DbChange(DbTarget(kind="table", name="schema_version")),
    DbChange(DbTarget(kind="index", name="idx_task_pending")),
    DbChange(DbTarget(kind="index", name="idx_task_dedupe")),
    DbChange(DbTarget(kind="index", name="idx_principal_stale")),
    DbChange(DbTarget(kind="column", name="priority", table="task")),
    DbChange(DbTarget(kind="column", name="dedupe_key", table="task")),
    DbChange(DbTarget(kind="column", name="created_at", table="task")),
    DbChange(DbTarget(kind="column", name="started_at", table="task")),
    DbChange(DbTarget(kind="column", name="finished_at", table="task")),
    DbChange(DbTarget(kind="column", name="error", table="task")),
    DbChange(DbTarget(kind="column", name="last_active_at", table="principal")),
    DbChange(DbTarget(kind="column", name="is_active", table="principal")),
    DbChange(DbTarget(kind="column", name="display_name", table="principal")),
    DbChange(DbTarget(kind="column", name="container_name", table="session")),
    DbChange(DbTarget(kind="column", name="last_active_at", table="session")),
    DbChange(DbTarget(kind="column", name="is_active", table="session")),
    DbChange(DbTarget(kind="column", name="summary", table="session")),
    DbChange(DbTarget(kind="table", name="session_message")),
    DbChange(DbTarget(kind="table", name="group_message")),
    DbChange(DbTarget(kind="table", name="media_asset")),
    DbChange(DbTarget(kind="table", name="session")),
)
