"""会话清理服务

- 过期记录与闲置会话按保留期后台清理
- 清理轮间隔改了当轮即按新值重排
"""

import asyncio
import contextlib
import time
from pathlib import Path
from typing import NoReturn

from finshin_sdk import LogLevel, log, task_queue
from finshin_sdk.contracts import MomentEvent
from finshin_sdk.domain.ids import SessionKey

from .._config import AIConfig
from ..core import (
    close_session_db,
    purge_idle_sessions,
    purge_pending,
    purge_sessions,
)

# 配置生效那一叫的旗，醒了就按新间隔重排
_wakeup = asyncio.Event()


async def _sleep_or_wake(seconds: float) -> None:
    """睡等清理间隔

    - 配置生效时提前醒来
    """
    _wakeup.clear()
    with contextlib.suppress(TimeoutError):
        await asyncio.wait_for(_wakeup.wait(), timeout=seconds)


async def wake_cleanup(config: AIConfig, event: MomentEvent) -> None:
    """叫醒清理循环"""
    _wakeup.set()


def _purge_records(deadline: float, record_dir: Path) -> tuple[SessionKey, ...]:
    """清除过期落盘记录

    - 一群一份、一私聊一份，文件时间即最后一次问答时间
    - 交出被清文件的会话键
    """
    expired: list[SessionKey] = []
    for path in record_dir.glob("*.md"):
        try:
            if path.stat().st_mtime < deadline:
                path.unlink(missing_ok=True)
                log("Plg.AI.Cleanup", LogLevel.INFO, f"清理过期记录: {path.name}")
                expired.append(SessionKey(path.stem))
        except OSError as e:
            log(
                "Plg.AI.Cleanup",
                LogLevel.ERROR,
                f"清理记录文件失败: {path.name}",
                e,
            )
    return tuple(expired)


async def _release_inflight() -> None:
    """收掉在途问答"""
    await task_queue().release()


async def cleanup_loop(config: AIConfig) -> NoReturn:
    """后台清理过期记录与闲置会话

    - 记录按文件时间清，库内上下文按最后问答时间清
    - 起手先按记号补完上次断掉的历史清理
    """
    try:
        await purge_pending(config)
        while True:
            deadline = time.time() - config.keep_seconds

            purged = await purge_sessions(
                config, _purge_records(deadline, config.record_dir)
            )
            purged += await purge_idle_sessions(config, deadline)
            if purged:
                log("Plg.AI.Cleanup", LogLevel.INFO, f"清理过期上下文: {purged} 串")

            # 扫完再睡，启动即扫一遍重启前攒下的记录
            await _sleep_or_wake(config.waiting_time)
    finally:
        await _release_inflight()
        await close_session_db()
