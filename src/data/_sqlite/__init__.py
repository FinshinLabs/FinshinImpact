"""SQLite 存储门面

- 代发连接入口与仓储装配
"""

from ._connection import (
    close_all as close_all,
    get_connection as get_connection,
)
from ._factory import (
    Repositories as Repositories,
    build_repositories as build_repositories,
)
