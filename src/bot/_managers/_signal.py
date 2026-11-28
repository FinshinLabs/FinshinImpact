"""信号处理

- asyncio 线程执行 GUI 信号回调
- 持有配置应用与人设定稿两个任务句柄，同一时间只跑一次配置应用
"""

import asyncio
from typing import TYPE_CHECKING

from finshin_sdk.domain.config import ConfigRef
from ui import gui_bridge
from utils.config import ProbeRecord, SourceSaveRequest, load_config
from utils.config_state import config_manager

if TYPE_CHECKING:
    from ._manager import BotManager


class SignalHandler:
    """信号处理器

    - 所有方法都跑在同一个事件循环线程
    """

    def __init__(self, host: "BotManager") -> None:
        self._host = host

        # 当前在途的配置应用任务，串行化防重入
        self._apply_task: asyncio.Task[None] | None = None

        # 在途的人设落盘任务，停服时一并取消
        self._commit_task: asyncio.Task[None] | None = None

    def handle_source(self, request: SourceSaveRequest) -> None:
        """单类保存请求入队"""
        host = self._host
        if host._shutdown:
            host._logger.info("关闭流程中忽略单类保存请求")
            return
        if self._apply_task is not None and not self._apply_task.done():
            host._logger.debug("上一次配置应用尚未完成，跳过本次触发")
            return
        self._apply_task = host._loop.create_task(host._applier.apply_source(request))

    def handle_verified(self, probes: dict[str, ProbeRecord]) -> None:
        """按向导交来的检测记录启动服务"""
        host = self._host
        if host._shutdown:
            return
        if self._apply_task is not None and not self._apply_task.done():
            host._logger.debug("上一次配置应用尚未完成，跳过本次启动")
            return
        self._apply_task = host._loop.create_task(
            host._applier.apply_config(probes, force_restart=True)
        )

    def handle_finish(self) -> None:
        """关面板前应用待办"""
        host = self._host
        if host._shutdown or (
            self._apply_task is not None and not self._apply_task.done()
        ):
            gui_bridge.config_finished.emit(False)
            return
        self._apply_task = host._loop.create_task(host._applier.finish_config())

    def handle_abort(self) -> None:
        """取消校验

        - 中止进行中的校验，配置回退上次可信值并宣告就绪
        """
        if self._apply_task is not None and not self._apply_task.done():
            self._apply_task.cancel()
        config_manager.load(load_config())
        gui_bridge.config_ready_changed.emit(True)

    def handle_shutdown_cancel(self) -> None:
        """在事件循环线程复位关闭标志"""
        host = self._host
        if host._shutdown:
            host._logger.info("关闭已取消，恢复配置事件响应")
            host._shutdown = False

    def handle_persona_committed(
        self, text: str, label: str, source: str, item: ConfigRef
    ) -> None:
        """人设正文定稿

        - 关闭流程中不落盘
        """
        host = self._host
        if host._shutdown:
            host._logger.info("关闭流程中忽略人设定稿请求")
            return
        self._commit_task = host._loop.create_task(
            host._applier.commit_persona(text, label, source, item)
        )

    def handle_shutdown(self) -> None:
        """停止服务并放行 GUI 退出"""
        host = self._host
        host._logger.info("Manager 收到关闭请求")
        host._shutdown = True
        if self._apply_task is not None and not self._apply_task.done():
            self._apply_task.cancel()
        if self._commit_task is not None and not self._commit_task.done():
            self._commit_task.cancel()
        host.stop_service()
        gui_bridge.shutdown_completed_event.set()
