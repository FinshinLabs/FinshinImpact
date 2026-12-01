"""Bot 总控管理器

- 总控入口与 GUI 信号接入点
- 按初始化、校验、启动的顺序调度子管理器
"""

import asyncio
from concurrent.futures import Future
from pathlib import Path

from finshin_sdk.domain.config import ConfigRef
from skin.messages import DialogMessage
from ui import gui_bridge
from utils.config import ProbeRecord, SourceSaveRequest
from utils.logger import get_logger

from ..error_guard import error_guard
from ._apply import ConfigApplier, get_token_func
from ._config_sources import config_sources
from ._file_apply import FileApplier
from ._initialization import FileContentReview, InitializationManager
from ._pending_flow import PendingStampFlow
from ._service import ServiceManager
from ._settings import SettingsManager
from ._signal import SignalHandler


class BotManager:
    """Bot 业务管理器"""

    def __init__(self, loop: asyncio.AbstractEventLoop) -> None:
        if hasattr(self, "_is_initialized") and self._is_initialized:
            return
        self._is_initialized = True
        self._logger = get_logger("Manager")
        self._loop = loop
        self._initializer = InitializationManager(config_sources)

        # asyncio 线程私有状态
        self._shutdown = False
        self._starting = True
        self._file_reviews_done: Future[None] | None = None

        # 待办戳经注入的派发入口取引擎，调用时才解析，构造顺序不成前向引用
        self._pending_flow = PendingStampFlow(
            lambda moment, changed: self._service_manager.dispatch(moment, changed)
        )
        self._file_applier = FileApplier(self._pending_flow)

        # 配置应用器持有生效通道与指纹，其读取函数供引擎与校验注入子管理器
        self._applier = ConfigApplier(self, self._pending_flow)
        self._service_manager = ServiceManager(self._applier.get_config_func)
        self._settings_manager = SettingsManager(get_token_func)
        self._signals = SignalHandler(self)

    @error_guard("Bot 启动", catch_all=True)
    async def start(self) -> None:
        """启动服务"""
        self._starting = True
        await self._initializer.execute()
        await self._settings_manager.execute()
        updates, reviews = self._initializer.scan_file_configs()
        for update in updates:
            await self._file_applier.commit_file_config(
                update.text,
                DialogMessage.SETUP_FILE_LABEL_TEMPLATE,
                update.source,
                update.item,
                update.root,
                dispatch=False,
                notify=False,
            )
        self._file_reviews_done = Future()
        for review in reviews:
            if isinstance(review, FileContentReview):
                gui_bridge.request_file_resolve.emit(
                    review.old,
                    review.new,
                    review.old_label,
                    review.new_label,
                    review.source,
                    review.item,
                    review.root,
                )
            else:
                gui_bridge.request_file_update.emit(
                    review.source, review.item, review.root
                )
        if reviews:
            await asyncio.wrap_future(self._file_reviews_done)
        self._file_reviews_done = None
        self._starting = False
        if self._shutdown:
            return
        await self._applier.apply_config()
        gui_bridge.startup_ready.emit()

        # 复核期间的生效提示攒到最后统一报，避免与逐条复核窗叠在一起
        summary = self._file_applier.take_startup_applied()
        if summary is not None:
            gui_bridge.request_file_applied.emit(summary)

    def on_file_committed(
        self,
        text: str,
        label: str,
        source: str,
        item: ConfigRef,
        root: Path | None,
    ) -> None:
        """文件正文定稿回调"""
        self._loop.call_soon_threadsafe(
            self._signals.handle_file_committed, text, label, source, item, root
        )

    def on_file_template_reviewed(
        self, source: str, item: ConfigRef, root: Path | None
    ) -> None:
        """模板已查看回调"""
        self._loop.call_soon_threadsafe(
            self._signals.handle_file_template_reviewed, source, item, root
        )

    def on_file_reviews_finished(self) -> None:
        """文件复核队列清空回调"""
        self._loop.call_soon_threadsafe(self._signals.handle_file_reviews_finished)

    def on_config_finish(self) -> None:
        """关闭配置面板前应用待办"""
        self._loop.call_soon_threadsafe(self._signals.handle_finish)

    def on_config_source(self, request: SourceSaveRequest) -> None:
        """单类配置待验回调"""
        self._loop.call_soon_threadsafe(self._signals.handle_source, request)

    def on_config_sources_verified(self, probes: dict[str, ProbeRecord]) -> None:
        """向导检测记录回调"""
        self._loop.call_soon_threadsafe(self._signals.handle_verified, probes)

    def on_config_abort(self) -> None:
        """中止进行中校验的回调"""
        self._loop.call_soon_threadsafe(self._signals.handle_abort)

    def on_shutdown_request(self) -> None:
        """关闭请求回调"""
        self._loop.call_soon_threadsafe(self._signals.handle_shutdown)

    def on_shutdown_cancelled(self) -> None:
        """取消关闭回调"""
        self._loop.call_soon_threadsafe(self._signals.handle_shutdown_cancel)

    def stop_service(self) -> None:
        """关闭服务并清理资源"""
        self._service_manager.stop_service()
