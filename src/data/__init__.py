"""数据层门面

- 代发迁移、连接与仓储装配
"""

from ._migrations import (
    SUPPORTED_SCHEMA as SUPPORTED_SCHEMA,
    check_schema_compatible as check_schema_compatible,
    purge_dead_tasks as purge_dead_tasks,
    run_migrations as run_migrations,
)
from ._sqlite import (
    Repositories as Repositories,
    build_repositories as build_repositories,
    close_all as close_all,
    get_connection as get_connection,
)
