"""对话分发服务

- 问答入队与单条消费
"""

from asyncio import CancelledError
from functools import partial

from finshin_sdk import LogLevel, log, task_queue
from finshin_sdk.contracts import HandlerContext, QueuedAction, TaskItem
from finshin_sdk.exceptions import MessageVanishedError

from .._config import AIConfig
from .._utils import make_session_key
from ._worker import worker_loop

# 本插件登记的任务动作名，形状是「插件名.动作」
_TASK_KIND = "ai.chat"


async def handle_ai_chat(ctx: HandlerContext) -> None:
    """把一次问答排进本容器的队列"""
    key = make_session_key(ctx.event.principal)
    queue = task_queue()
    await queue.enqueue(
        TaskItem(
            container_key=key,
            principal_key=ctx.event.principal.dotted,
            kind=_TASK_KIND,
            ctx=ctx,
        )
    )
    log(
        "Plg.AI",
        LogLevel.INFO,
        f"容器 {key} 新任务入队，当前长度: {queue.size(key)}",
    )


async def _run_chat_task(config: AIConfig, ctx: HandlerContext) -> None:
    """消费一条问答

    - 原消息被删只记错误，任务取消继续上抛，其余错误走错误上报
    """
    key = make_session_key(ctx.event.principal)
    try:
        await worker_loop(ctx, config)
    except MessageVanishedError:
        log("Plg.AI", LogLevel.ERROR, f"{key} 原消息被删除")
    except CancelledError:
        log("Plg.AI", LogLevel.ERROR, f"{key} 任务被取消")
        raise
    except Exception as e:
        log("Plg.AI", LogLevel.ERROR, f"{key} 任务出错", e)


def chat_task_handler(config: AIConfig) -> QueuedAction:
    """交本实例的问答动作"""
    return QueuedAction(kind=_TASK_KIND, run=partial(_run_chat_task, config))
