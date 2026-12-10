"""数据层门面

- 代发建表、连接与仓储装配
"""

from ._dead_tasks import fail_dead_tasks as fail_dead_tasks
from ._schema import apply_schema as apply_schema
from ._sqlite import (
    Repositories as Repositories,
    SqliteMessageStore as SqliteMessageStore,
    build_repositories as build_repositories,
    close_all as close_all,
    get_connection as get_connection,
)
