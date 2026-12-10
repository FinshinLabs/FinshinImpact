"""消息库的宿主实现

- 进程内只有一只实装，首次取用时按实例库路径造出
"""

from data import SqliteMessageStore
from utils.paths import DB_FILE

_store: SqliteMessageStore | None = None


def message_store() -> SqliteMessageStore:
    """取宿主消息库

    - 与接口包绑的是同一只实例
    """
    global _store
    if _store is None:
        _store = SqliteMessageStore(DB_FILE)
    return _store
