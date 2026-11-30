"""对话分发服务

- 问答入队与单条消费
"""

from asyncio import CancelledError
from functools import partial

from finshin_sdk.contracts import HandlerContext, QueuedAction
from finshin_sdk.exceptions import MessageVanishedError
from services.tasks import TaskItem, get_task_service
from utils.logger import get_logger

from .._config import AIConfig
from .._utils import make_session_key
from ._worker import worker_loop

_logger = get_logger("Plg.AI")

# 本插件登记的任务动作名，形状是「插件名.动作」
_TASK_KIND = "ai.chat"


async def handle_ai_chat(ctx: HandlerContext) -> None:
    """把一次问答排进本容器的队列"""
    key = make_session_key(ctx.event.principal)
    service = get_task_service()
    await service.enqueue(
        TaskItem(
            container_key=key,
            principal_key=ctx.event.principal.dotted,
            kind=_TASK_KIND,
            ctx=ctx,
        )
    )
    _logger.info(f"容器 {key} 新任务入队，当前长度: {service.size(key)}")


async def _run_chat_task(config: AIConfig, ctx: HandlerContext) -> None:
    """消费一条问答

    - 原消息被删只记错误，任务取消继续上抛，其余错误走错误上报
    """
    key = make_session_key(ctx.event.principal)
    try:
        await worker_loop(ctx, config)
    except MessageVanishedError:
        _logger.error(f"{key} 原消息被删除")
    except CancelledError:
        _logger.error(f"{key} 任务被取消")
        raise
    except Exception as e:
        _logger.send_error(f"{key} 任务出错", e)


def chat_task_handler(config: AIConfig) -> QueuedAction:
    """交本实例的问答动作"""
    return QueuedAction(kind=_TASK_KIND, run=partial(_run_chat_task, config))
