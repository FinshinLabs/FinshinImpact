"""仓储实装共用基类

- 持有 SQLite 连接
"""

import aiosqlite


class SqliteRepositoryBase:
    """持有 SQLite 连接的仓储基类"""

    def __init__(self, conn: aiosqlite.Connection) -> None:
        self._conn = conn
