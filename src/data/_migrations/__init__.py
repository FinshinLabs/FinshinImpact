"""数据库迁移门面

- 代发结构版本号与迁移入口
"""

from ._runner import (
    SUPPORTED_SCHEMA as SUPPORTED_SCHEMA,
    check_schema_compatible as check_schema_compatible,
    purge_dead_tasks as purge_dead_tasks,
    run_migrations as run_migrations,
)
