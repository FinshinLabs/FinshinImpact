"""命令权限守卫

- 主人档认实例身份，管理员档认授权名单
- 装饰器按档位拦住无权限的命令
"""

from collections.abc import Awaitable, Callable
from functools import wraps
from typing import ParamSpec, cast

from finshin_sdk import LogLevel, is_admin, log, owner_id
from finshin_sdk.contracts import HandlerContext
from finshin_sdk.domain import CommandRole, PluginMark
from finshin_sdk.dto import PrincipalDTO

from .messages import BotMessage

# 泛型类型变量（用于装饰器的类型推导）
P = ParamSpec("P")


async def role_of(principal: PrincipalDTO) -> CommandRole:
    """判定用户权限档

    - 命中配置中的主人即主人档
    - 命中授权名单算管理员，其余为用户
    """
    if owner_id() == principal.user:
        return CommandRole.OWNER
    if await is_admin(principal.user):
        return CommandRole.ADMIN
    return CommandRole.MEMBER


def require_role(
    limit: CommandRole,
) -> Callable[[Callable[P, Awaitable[None]]], Callable[P, Awaitable[None]]]:
    """权限守卫装饰器

    - 档位低于要求的直接答无权限，不进处理函数
    - 给处理函数挂上权限档
    """

    def decorator(
        func: Callable[P, Awaitable[None]],
    ) -> Callable[P, Awaitable[None]]:
        @wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> None:
            ctx = cast(HandlerContext, kwargs["ctx"])
            if await role_of(ctx.event.principal) > limit:
                log(
                    "Plg.Access",
                    LogLevel.INFO,
                    f"{ctx.event.principal.dotted} 无权执行命令",
                )
                await ctx.respond(BotMessage.CMD_NO_PERMISSION)
                return
            await func(*args, **kwargs)

        setattr(wrapper, PluginMark.COMMAND_ROLE, limit)
        return wrapper

    return decorator
