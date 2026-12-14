"""引擎运行时

- 后台线程跑事件循环，托管轮询的启停与日志
- 插件常驻协程随轮询起停，订阅了「引擎开跑前」的件在轮询开跑前调完
- 启动派发已发起时先派停机，随后停常驻协程、关平台连接、挂空闲旗
"""

import asyncio
import threading
from collections.abc import Awaitable, Callable
from typing import TYPE_CHECKING

from finshin_sdk.contracts import BackgroundLoop
from skin.messages import EngineMessage
from utils.logger import get_logger
from utils.network import link_report

if TYPE_CHECKING:
    from finshin_sdk.contracts import BaseAdapter, CapabilityCall, InteractionPort


# 引擎线程握手
_LOOP_READY_TIMEOUT = 5.0  # 等事件循环线程就绪最多 5 秒
_POLL_RETRY_DELAY = 3.0  # 起轮询撞上链路故障后的退避秒数
_BACKGROUND_STOP_TIMEOUT = 2.0  # 等插件常驻协程收拢最多 2 秒
_IDLE_WAIT_TIMEOUT = 3.0  # 等引擎收尾跑完最多 3 秒

_logger = get_logger("Service")


class AdapterRuntime:
    """适配器运行时

    - 每个平台各用一条线程托管一个事件循环
    """

    def __init__(
        self,
        adapter: "BaseAdapter",
        capability: "CapabilityCall",
        background_loops: tuple[BackgroundLoop, ...] = (),
        dispatch_start: Callable[["CapabilityCall"], Awaitable[bool]] | None = None,
        dispatch_stop: Callable[["CapabilityCall"], Awaitable[bool]] | None = None,
    ) -> None:
        self._adapter = adapter
        self._capability = capability
        self._background_loops = background_loops
        self._dispatch_start = dispatch_start
        self._dispatch_stop = dispatch_stop
        self._loop: asyncio.AbstractEventLoop | None = None
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._idle_event = threading.Event()

    @property
    def interaction(self) -> "InteractionPort":
        """这套运行时对外说话的出口"""
        return self._adapter.interaction

    def start(self) -> None:
        """启动服务线程"""
        if self._thread and self._thread.is_alive():
            _logger.error(EngineMessage.ALREADY_RUNNING)
            return

        _logger.debug(EngineMessage.STARTING)
        self._stop_event.clear()
        self._idle_event.clear()
        ready = threading.Event()
        self._thread = threading.Thread(
            target=self._run_loop, args=(ready,), name="AdapterRuntime", daemon=True
        )
        self._thread.start()

        # 阻塞等待 loop 创建完成，超时保护
        if not ready.wait(timeout=_LOOP_READY_TIMEOUT):
            raise RuntimeError("AdapterRuntime event loop 启动超时")
        _logger.debug("引擎线程已运行")

    def stop(self) -> None:
        """停止轮询并等引擎收尾

        - 取消与收拢都跑在引擎线程，本线程限时等它挂上收尾完成旗
        """
        if not self._thread or not self._thread.is_alive():
            self._idle_event.set()
            return

        _logger.debug("正在收尾资源...")
        self._stop_event.set()
        link_report.reset("引擎停止")

        if self._loop and not self._loop.is_closed():
            try:
                # 适配器的停止是协程：threadsafe 投递才会 await，同步调度传协程不会真停
                asyncio.run_coroutine_threadsafe(self._adapter.stop(), self._loop)
            except RuntimeError:
                # polling 停止后收尾关闭 loop（轮询协程退出时自行处理）
                pass

        if not self._idle_event.wait(timeout=_IDLE_WAIT_TIMEOUT):
            _logger.error(f"引擎收尾未在 {_IDLE_WAIT_TIMEOUT} 秒内完成")
        _logger.debug("服务已停止")

    def _run_loop(self, ready: threading.Event) -> None:
        """后台线程入口"""
        self._loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self._loop)
        ready.set()  # 通知主线程 loop 已就绪

        try:
            self._loop.run_until_complete(self._polling_task())
        except RuntimeError as e:
            # 协程未完成即停循环时 asyncio 抛此错，按收尾处理
            if "stopped before Future completed" not in str(e):
                _logger.send_error("AdapterRuntime loop 异常", e)
        except Exception as e:
            _logger.send_error("AdapterRuntime loop 异常", e)
        finally:
            link_report.reset("引擎线程收尾")  # 弹窗挂着走表会一直计时
            try:
                self._loop.run_until_complete(self._loop.shutdown_asyncgens())
            except Exception:
                pass
            self._loop.close()
            self._loop = None

    async def _polling_task(self) -> None:
        """执行自动重连轮询

        - 常驻协程与轮询同起同停
        - 启动派发已发起时派停机，关连接与挂空闲旗无条件执行
        """
        tasks: list[asyncio.Task] = []
        dispatch_attempted = self._dispatch_start is not None
        try:
            if self._dispatch_start is not None:
                await self._dispatch_start(self._capability)
            for hook in self._background_loops:
                tasks.append(asyncio.create_task(hook()))
            await self._start_polling()
        except asyncio.CancelledError:
            _logger.debug("轮询被取消")
        finally:
            # 闸门只看启动派发是否已发起，不看回调返回值
            try:
                if dispatch_attempted and self._dispatch_stop is not None:
                    await self._dispatch_stop(self._capability)
            finally:
                try:
                    await self._stop_background_loops(tasks)
                finally:
                    try:
                        await self._adapter.close()
                    except Exception as e:
                        _logger.send_error("释放连接资源失败", e)
                    finally:
                        self._idle_event.set()

    async def _stop_background_loops(self, tasks: list[asyncio.Task]) -> None:
        """收掉插件常驻协程

        - 取消后限时等待，超时即放行
        - 穿透出来的异常按原样记录，不外抛
        """
        if not tasks:
            return
        for task in tasks:
            task.cancel()
        _, pending = await asyncio.wait(tasks, timeout=_BACKGROUND_STOP_TIMEOUT)
        if pending:
            _logger.error(f"插件后台协程未在 {_BACKGROUND_STOP_TIMEOUT} 秒内收拢")
        for task in tasks:
            if task.cancelled() or not task.done():
                continue
            error = task.exception()
            if isinstance(error, Exception):
                _logger.send_error("插件后台协程出错", error)

    async def _start_polling(self) -> None:
        """启动轮询任务

        - 链路故障时退避重试到连上或收到停服，非链路异常外抛
        """
        _logger.info(EngineMessage.POLLING_START)
        try:
            while not self._stop_event.is_set():
                try:
                    await self._adapter.start()
                    return
                except asyncio.CancelledError:
                    _logger.info(EngineMessage.POLLING_CANCELLED)
                    return
                except Exception as exc:
                    if not self._adapter.is_link_failure(exc):
                        raise
                    if await asyncio.to_thread(
                        self._stop_event.wait, _POLL_RETRY_DELAY
                    ):
                        return
        finally:
            _logger.debug("轮询已停止")
