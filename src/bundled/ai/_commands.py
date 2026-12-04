"""历史命令

- /history：发送本容器的对话记录文档
- /clear：清除本容器的会话记忆与记录
"""

from functools import partial, update_wrapper
from pathlib import Path
from typing import Any

from finshin_sdk import CommandMatch, require_role
from finshin_sdk.contracts import HandlerContext, MessageRoute
from finshin_sdk.domain import CommandRole, ContentKind
from finshin_sdk.domain.ids import SessionKey
from finshin_sdk.dto import OutboundPayloadDTO

from .._shared.messages import BotMessage
from ._config import AIConfig
from ._messages import ChatMessage
from ._utils import make_session_key
from .core import clear_session, purge_stale


def _get_file_path(key: SessionKey, record_dir: Path) -> Path:
    return record_dir / f"{key}.md"


async def _history_impl(
    platform_raw: object, ctx: HandlerContext, *, config: AIConfig
) -> None:
    """发送历史记录

    - 发模型正文换过即先清干净再取记录
    """
    key = make_session_key(ctx.event.principal)
    await purge_stale(config, key)
    file_path = _get_file_path(key, config.record_dir)

    if not file_path.exists():
        await ctx.respond(ChatMessage.HISTORY_EMPTY)
        return

    await ctx.respond(
        OutboundPayloadDTO(
            kind=ContentKind.DOCUMENT,
            text=ChatMessage.HISTORY_CAPTION,
            local_path=str(file_path),
            file_name=file_path.name,
        )
    )


_show_history = require_role(CommandRole.ADMIN, BotMessage.CMD_NO_PERMISSION)(
    _history_impl
)


async def _clear_impl(
    platform_raw: object, ctx: HandlerContext, *, config: AIConfig
) -> None:
    """清除记忆"""
    key = make_session_key(ctx.event.principal)
    await clear_session(config, key)
    _get_file_path(key, config.record_dir).unlink(missing_ok=True)
    await ctx.respond(ChatMessage.HISTORY_MEMORY_CLEARED)


_clear_history = require_role(CommandRole.ADMIN, BotMessage.CMD_NO_PERMISSION)(
    _clear_impl
)


def _bound(handler: Any, config: AIConfig) -> Any:
    bound = partial(handler, config=config)
    return update_wrapper(bound, handler)


def get_routes(config: AIConfig) -> tuple[MessageRoute, ...]:
    """交本实例的历史命令路由"""
    return (
        MessageRoute(CommandMatch("history"), _bound(_show_history, config)),
        MessageRoute(CommandMatch("clear"), _bound(_clear_history, config)),
    )
