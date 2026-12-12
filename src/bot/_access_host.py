"""主人身份与授权名单的宿主实现"""

from data import build_repositories, get_connection
from finshin_sdk.contracts import GrantRepository
from system.profile_env import get_profile, read_owner
from utils.paths import DB_FILE

from .error_guard import error_guard

_grant_repo: GrantRepository | None = None


async def grant_repo() -> GrantRepository:
    """取出授权仓储

    - 首次调用装配，之后每次走同一条连接
    """
    global _grant_repo
    if _grant_repo is None:
        conn = await get_connection(DB_FILE)
        _grant_repo = build_repositories(conn).grant
    return _grant_repo


@error_guard("主人身份读取", reraise=True)
def owner_of() -> str:
    """取实例主人 id"""
    return read_owner(get_profile())
