"""Bot 总控管理器

- 总控入口与 GUI 信号接入点
- 按初始化、校验、启动的顺序调度子管理器
"""

import asyncio

from finshin_sdk.domain.config import ConfigRef
from utils.config import ProbeRecord, SourceSaveRequest
from utils.logger import get_logger

from ..error_guard import error_guard
from ._apply import ConfigApplier, get_token_func
from ._config_sources import config_sources
from ._initialization import InitializationManager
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

        # 配置应用器持有生效通道与指纹，其读取函数供引擎与校验注入子管理器
        self._applier = ConfigApplier(self)
        self._service_manager = ServiceManager(self._applier.get_config_func)
        self._settings_manager = SettingsManager(get_token_func)
        self._signals = SignalHandler(self)

    @error_guard("Bot 启动", catch_all=True)
    async def start(self) -> None:
        """启动服务"""
        await self._initializer.execute()
        await self._settings_manager.execute()
        await self._applier.apply_config()

        self._initializer.detect_external_persona()
        for source, item, text in self._initializer.sync_persona():
            await self._applier.commit_persona(text, "内置模板", source, item)

    def on_persona_committed(
        self, text: str, label: str, source: str, item: ConfigRef
    ) -> None:
        """人设正文定稿回调"""
        self._loop.call_soon_threadsafe(
            self._signals.handle_persona_committed, text, label, source, item
        )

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
