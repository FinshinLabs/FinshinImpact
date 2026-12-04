"""对话工作循环

- 流式接收、会话落库与记录持久化
- 上下文丢空仍超即回一句，不调模型
"""

import asyncio
import time
from collections.abc import AsyncGenerator
from pathlib import Path
from typing import Any, Literal

from finshin_sdk import LogLevel, log
from finshin_sdk.contracts import HandlerContext
from finshin_sdk.domain.ids import SessionKey
from finshin_sdk.dto import InboundEventDTO
from finshin_sdk.exceptions import DomainError, MessageVanishedError

from .._config import AIConfig
from .._markdown import strip_model_marks
from .._messages import ChatMessage
from .._utils import (
    build_turns,
    compose_user_text,
    fit_history,
    learn_turn_overhead,
    make_rows,
    make_session_key,
    open_window,
)
from ..core import AIClient, StreamUsage, purge_stale, save_session


def _save_conversation_record(
    key: SessionKey, event: InboundEventDTO, final_msg: str, record_dir: Path
) -> None:
    """写入对话记录

    - 一群一份、一私聊一份，条目内注明发言人
    - 问句按原文落盘（网址留原文），交模型的那份网址已换占位
    - 落盘失败只记错误，不影响本轮应答
    """
    wrt = (
        f"{time.strftime('%Y-%m-%d %H:%M:%S', time.localtime())}\n\n"
        f"{compose_user_text(event)}\n\n"
        f"AI回复：\n{final_msg}\n\n\n"
    )
    try:
        record_dir.mkdir(parents=True, exist_ok=True)
        with open(record_dir / f"{key}.md", "a", encoding="utf8") as f:
            f.write(wrt)
    except Exception as e:
        log("Plg.AI.Worker", LogLevel.ERROR, "保存本地对话记录失败", e)


async def _handle_ai_message(
    msg: list[dict[str, str]], usage: StreamUsage, config: AIConfig
) -> AsyncGenerator[tuple[Literal["final", "error"], Any], None]:
    """处理 AI 流式数据

    - 产出 (事件类型, 数据)
    """
    current_msg = ""

    try:
        async for delta in AIClient.stream_chat(config, msg, usage):
            if (content := delta.get("content")) is not None:
                if content.startswith("\n\n"):
                    content = content[2:]
                current_msg += content
        yield "final", current_msg
    except Exception as e:
        yield "error", e


async def _collect_reply(
    turns: list[dict[str, str]], key: SessionKey, tokens: int, config: AIConfig
) -> tuple[str, bool]:
    """收全一轮应答

    - 交出正文与是否出错
    - 拿到端点读数即倒推每条消息的打包开销并记一行
    """
    final_msg = ""
    has_error = False
    usage = StreamUsage()
    async for event_type, data in _handle_ai_message(turns, usage, config):
        match event_type:
            case "final":
                final_msg = data
            case "error":
                log("Plg.AI.Worker", LogLevel.ERROR, "流式处理错误", data)
                has_error = True
    if usage.prompt_tokens is not None:
        learn_turn_overhead(turns, usage.prompt_tokens)
        log(
            "Plg.AI.Worker",
            LogLevel.DEBUG,
            f"{key} 上下文估算 {tokens}，{len(turns)} 条，端点报 {usage.prompt_tokens}",
        )
    return final_msg, has_error


async def worker_loop(ctx: HandlerContext, config: AIConfig) -> None:
    """核心工作循环"""
    text = ctx.event.content.text
    if not text:
        log("Plg.AI.Worker", LogLevel.DEBUG, "消息无文本，跳过")
        return

    # 任务开始前探一次，原消息已删即中断，不持续轮询
    if not await ctx.interaction.probe_existence(ctx.event.ref):
        raise MessageVanishedError(ctx.event.ref)

    session_key = make_session_key(ctx.event.principal)

    # 发模型正文每轮按当前配置与人设生效存档重取，主人身份现填
    prompt_text = config.prompt

    # 发模型正文版本对不上即清全部历史
    snapshot = await purge_stale(config, session_key)

    window = open_window(prompt_text, snapshot.messages)
    prompt = compose_user_text(ctx.event)

    # 超线从最旧一组问答丢起，丢空仍超即不再调模型，本轮不入库不落记录
    limit = config.context_tokens
    history, tokens = fit_history(prompt_text, window[1:], prompt, limit)
    if tokens > limit:
        await ctx.send(ChatMessage.AI_CONTEXT_OVERFLOW, quote=True)
        return
    window = (window[0], *history)

    msg = build_turns(persona=prompt_text, history=history, thisinput=prompt)

    try:
        final_msg, has_error = await _collect_reply(msg, session_key, tokens, config)
        if has_error or not final_msg:
            await ctx.send(ChatMessage.AI_UNAVAILABLE, quote=True)
            return

        # 漏网样式在入库前洗掉，发出、落记录与回喂模型的三路拿到的都是纯文本
        final_msg = strip_model_marks(final_msg)

        # 分段与防频控归适配层端口，此处只交整段正文
        await ctx.send(final_msg, quote=True)

        await save_session(
            config, session_key, (*window, *make_rows(ctx.event, final_msg))
        )

        await asyncio.to_thread(
            _save_conversation_record,
            session_key,
            ctx.event,
            final_msg,
            config.record_dir,
        )

    except DomainError:
        raise
    except Exception as e:
        log("Plg.AI.Worker", LogLevel.ERROR, "Worker 运行时错误", e)
        await ctx.send(ChatMessage.AI_UNAVAILABLE, quote=True)
