"""生命周期

- 按对象注册进程级清理入口
- 清理失败以描述列表返回上层记录
"""

import asyncio
import threading
from collections.abc import Callable
from typing import Any

_registry: list[tuple[Callable, str, asyncio.AbstractEventLoop]] = []

# 清理可能从多个线程并发进入，注册表读写必须串行
_registry_lock = threading.Lock()

# 清理等待预算
_LOOP_TASK_TIMEOUT = 5.0  # 协程投递 loop 等完成最多 5 秒


def register_lifecycle(target: Callable, desc: str) -> None:
    """进程级一条注册一条路

    - 只能在事件循环内注册
    - 同一对象重复注册只保留第一条
    """
    with _registry_lock:
        # 绑定方法按 __self__ + __func__ 相等判定，同名不同实例不误伤
        if any(item == target for item, _, _ in _registry):
            return
        _registry.append((target, desc, asyncio.get_running_loop()))


def shutdown_all() -> list[str]:
    """进程退出时统一清理

    - 返回失败项描述列表，由调用方记录
    """
    with _registry_lock:
        if not _registry:
            return []
        failures = _run_shutdown()
        _registry.clear()
        return failures


def _run_shutdown() -> list[str]:
    """执行一轮完整清理"""
    failures: list[str] = []

    def _run_on_loop(
        coro: Any,
        desc: str,
        loop: asyncio.AbstractEventLoop,
        timeout: float = _LOOP_TASK_TIMEOUT,
    ) -> None:
        """投递协程到 loop"""
        if not loop.is_running():
            # loop 已停：协程永远无人 await，手动 close 防退出警告
            failures.append(f"协程未执行（loop 未运行）: {desc}")
            coro.close()
            return
        future = asyncio.run_coroutine_threadsafe(coro, loop)
        try:
            future.result(timeout=timeout)
        except TimeoutError:
            future.cancel()
            failures.append(f"协程超时 {timeout}s: {desc}")
        except Exception as e:
            failures.append(f"协程异常 [{desc}]: {type(e).__name__}: {e}")

    # 后注册先释放
    for hook, desc, loop in reversed(_registry):
        try:
            _run_on_loop(hook(), desc, loop)
        except Exception as e:
            failures.append(f"异步钩子异常 [{desc}]: {type(e).__name__}: {e}")

    return failures
