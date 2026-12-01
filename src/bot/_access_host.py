"""主人身份与授权名单的宿主实现"""

from core import GrantRepository
from data import build_repositories, get_connection
from finshin_sdk import bind_access
from finshin_sdk.domain.ids import PrincipalKey, UserId
from system.profile_env import get_profile, read_owner
from utils.paths import DB_FILE

from .error_guard import error_guard

_grant_repo: GrantRepository | None = None


async def _repo() -> GrantRepository:
    """取出授权仓储

    - 首次调用装配，之后每次走同一条连接
    """
    global _grant_repo
    if _grant_repo is None:
        conn = await get_connection(DB_FILE)
        _grant_repo = build_repositories(conn).grant
    return _grant_repo


class _LazyGrantRepository:
    """转调现成仓储"""

    async def grant(
        self,
        user: UserId,
        granted_by: PrincipalKey,
        expires_at: float | None = None,
    ) -> bool:
        """授予权限"""
        return await (await _repo()).grant(user, granted_by, expires_at)

    async def revoke(self, user: UserId) -> bool:
        """撤销权限"""
        return await (await _repo()).revoke(user)

    async def list_active(self) -> tuple[UserId, ...]:
        """列出未到期的授权"""
        return await (await _repo()).list_active()

    async def contains(self, user: UserId) -> bool:
        """判断是否持有未过期授权"""
        return await (await _repo()).contains(user)


@error_guard("主人身份读取", reraise=True)
def _owner_id() -> str:
    """取实例主人 id"""
    return read_owner(get_profile())


def bind_plugin_access() -> None:
    """把主人身份与授权名单的实现交给接口包"""
    bind_access(_owner_id, _LazyGrantRepository())
