"""消息中间件

- 每条归一后的消息事件先落消息库，失败只记日志，不拦处理链
- 清空命令在权限达到管理员档时按容器清行
- 取图后把本地缓存路径按位置写回消息库
"""

from collections.abc import Awaitable, Callable
from typing import Any

from data import SqliteMessageStore
from finshin_sdk import role_of
from finshin_sdk.contracts import HandlerContext, InteractionPort
from finshin_sdk.domain import CommandRole
from finshin_sdk.dto import (
    MessageRefDTO,
    OutboundPayloadDTO,
    PrincipalDTO,
)
from utils.logger import get_logger

# 清空命令头
_CLEAR_HEAD = "clear"


class MessageMiddleware:
    """消息落库与媒体路径回写中间件

    - 按 handler、event、data 三参被调用
    - 权限判定失败与落库失败都不拦处理链
    """

    def __init__(self, store: SqliteMessageStore) -> None:
        self._store = store
        self._logger = get_logger("Middleware")

    async def __call__(
        self,
        handler: Callable[..., Awaitable[Any]],
        event: object,
        data: dict[str, Any],
    ) -> Any:
        """落库本条事件，换上带回写的交互端口"""
        ctx = data.get("ctx")
        if isinstance(ctx, HandlerContext):
            await self._settle(ctx)
            data["ctx"] = HandlerContext(
                ctx.event, _PathWriteBack(ctx.interaction, self._store)
            )
        return await handler(event, data)

    async def _settle(self, ctx: HandlerContext) -> None:
        """落库本事件，清空命令在此按权限清容器"""
        inbound = ctx.event
        try:
            self._store.record(inbound)
        except Exception as e:
            self._logger.send_error("消息落库失败", e)
        command = inbound.command
        if not command.matched or command.head != _CLEAR_HEAD:
            return
        try:
            if await role_of(inbound.principal) <= CommandRole.ADMIN:
                self._store.clear_container(inbound.ref.platform, inbound.ref.container)
        except Exception as e:
            self._logger.send_error("消息清空失败", e)


class _PathWriteBack(InteractionPort):
    """转发交互端口，取图后把路径写回消息库"""

    def __init__(self, inner: InteractionPort, store: SqliteMessageStore) -> None:
        self._inner = inner
        self._store = store
        self._logger = get_logger("Middleware")

    async def send_message(
        self,
        principal: PrincipalDTO,
        content: OutboundPayloadDTO,
        *,
        reply_ref: MessageRefDTO | None = None,
    ) -> MessageRefDTO | None:
        """转发发送"""
        return await self._inner.send_message(principal, content, reply_ref=reply_ref)

    async def probe_existence(self, target: MessageRefDTO) -> bool:
        """转发探测"""
        return await self._inner.probe_existence(target)

    async def fetch_media(self, ref: MessageRefDTO) -> tuple[str, ...]:
        """取图并回写路径

        - 回写失败只记日志，路径照样交出
        """
        paths = await self._inner.fetch_media(ref)
        try:
            self._store.remember_media_paths(ref, paths)
        except Exception as e:
            self._logger.send_error("媒体路径回写失败", e)
        return paths
