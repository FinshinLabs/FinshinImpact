"""服务管理器

- 引擎运行时的生命周期管理
- 组件构建、插件时机订阅与停止清理入口
"""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING

from exceptions import PluginMigrationError, describe_error
from finshin_sdk import PlatformAssembly
from finshin_sdk.contracts import (
    CapabilityCall,
    EventSubscription,
    Moment,
    MomentEvent,
    PluginManifestDTO,
    TaskItem,
    covers_hit,
)
from finshin_sdk.domain import ContentKind
from finshin_sdk.domain.config import ConfigRef
from finshin_sdk.dto import OutboundPayloadDTO
from services.tasks import TaskLedger, configure_task_service, reset_task_service
from skin.messages import EngineMessage
from system.plugin_rejections import take_rejections
from utils.paths import PLATFORM

from .._adapter_host import assemble_platform
from ._base import BaseManager

if TYPE_CHECKING:
    from finshin_sdk.dto import PrincipalDTO

    from .._service import AdapterRuntime


class ServiceManager(BaseManager):
    """服务管理器"""

    LOGGER_NAME = "Service"

    def __init__(
        self,
        get_config_func: Callable[[], tuple[str, str | None]],
    ) -> None:
        super().__init__()
        self._get_config = get_config_func
        self._service: AdapterRuntime | None = None

        # 插件交出的时机订阅，随本次注册收集
        self._subscriptions: tuple[EventSubscription, ...] = ()

    def capability_call(self) -> CapabilityCall:
        """召唤插件时交代的那份能力

        - 说话交给当时在跑的服务，正文由服务拼成文本消息
        """
        return CapabilityCall(say=self._say)

    async def _say(self, principal: PrincipalDTO, text: str) -> None:
        """把一句话拼成文本消息交给当前服务的出口"""
        if self._service is None:
            raise RuntimeError("服务未启动，插件要说话没有出口")
        payload = OutboundPayloadDTO(kind=ContentKind.TEXT, text=text)
        await self._service.interaction.send_message(principal, payload)

    async def _execute(self) -> None:
        """启动 Bot 服务"""
        from utils.paths import DB_FILE

        from .._service import AdapterRuntime

        self.stop_service()  # 停掉旧服务（如果有）

        self.logger.debug(EngineMessage.CREATING)
        parts, self._subscriptions = self._create_components()
        await self._settle_migration_failures(parts.report)
        self._log_plugin_report(parts.report)
        configure_task_service(
            parts.queued_actions,
            ledger=TaskLedger(DB_FILE, on_fault=self._report_ledger_fault),
            on_fault=self._report_task_fault,
        )
        self._service = AdapterRuntime(
            parts.adapter,
            self.capability_call(),
            parts.background_loops,
            self.dispatch_start,
            self.dispatch_stop,
        )

        await asyncio.to_thread(self._service.start)
        self.logger.debug(EngineMessage.STARTED)

    async def dispatch_start(self, capability: CapabilityCall) -> bool:
        """在引擎线程派发启动时机"""
        return await self.dispatch(Moment.ENGINE_STARTING, capability=capability)

    async def dispatch_stop(self, capability: CapabilityCall) -> bool:
        """在引擎线程派发停机时机"""
        return await self.dispatch(Moment.ENGINE_STOPPING, capability=capability)

    async def dispatch(
        self,
        moment: Moment,
        changed: frozenset[ConfigRef] = frozenset(),
        *,
        capability: CapabilityCall | None = None,
    ) -> bool:
        """按时机与改动项派发订阅，交回是否全部成功"""
        event = MomentEvent(moment, capability or self.capability_call())
        succeeded = True
        for item in self._subscriptions:
            if item.moment != moment:
                continue
            if moment is Moment.CONFIG_APPLIED and not covers_hit(item.covers, changed):
                continue
            try:
                await item.run(event)
            except Exception:
                succeeded = False
        return succeeded

    def _create_components(
        self,
    ) -> tuple[PlatformAssembly, tuple[EventSubscription, ...]]:
        """按配置装配本实例平台的适配器、插件清单与时机订阅"""
        _, proxy = self._get_config()
        return assemble_platform(PLATFORM, proxy)

    async def _settle_migration_failures(
        self, report: Sequence[tuple[PluginManifestDTO, Exception | None]]
    ) -> None:
        """把迁移失败的插件落账

        - 外部插件移出启用集并判死该只任务，随包插件只记报告
        - 同步落账放线程里跑，避开运行中的事件循环
        """
        settled = [
            (manifest, error)
            for manifest, error in report
            if isinstance(error, PluginMigrationError)
        ]
        if not settled:
            return
        from services.env_setup.deps_startup import settle_migration_failure
        from system.profile_env import get_profile

        code = get_profile()
        for manifest, _ in settled:
            await asyncio.to_thread(settle_migration_failure, code, manifest)

    def _log_plugin_report(
        self, report: Sequence[tuple[PluginManifestDTO, Exception | None]]
    ) -> None:
        """逐条落插件加载结果

        - 先逐项后汇总，汇总带成功与失败计数
        - 失败行带映射文案
        - 成功行报插件模块的导入路径
        - 扫描期被丢弃、未进本报告的那几只按 debug 各落一行
        """
        total = len(report)
        failed = sum(1 for _, error in report if error is not None)
        for index, (manifest, error) in enumerate(report, 1):
            if error is None:
                self.logger.debug(
                    EngineMessage.PLUGIN_OK.format(
                        index=index, n=total, module=manifest.entry
                    )
                )
                continue
            self.logger.send_error(
                EngineMessage.PLUGIN_FAIL.format(
                    index=index,
                    n=total,
                    name=manifest.name,
                    reason=describe_error(error),
                ),
                error,
            )
        self.logger.info(
            EngineMessage.PLUGINS_DONE.format(n=total, ok=total - failed, failed=failed)
        )
        for name, reason in take_rejections():
            self.logger.debug(f"插件 {name} 未装载：{reason}")

    def _report_task_fault(self, item: TaskItem, error: Exception) -> None:
        """任务派发失败的行落在面板

        - 异常本体下沉调试日志
        """
        self.logger.send_error(EngineMessage.TASK_FAULT.format(kind=item.kind), error)

    def _report_ledger_fault(self, item: TaskItem, error: Exception) -> None:
        """状态账写失败的行落在面板

        - 状态账出错只报一行，不拦任务派发
        - 异常本体下沉调试日志
        """
        self.logger.send_error(
            EngineMessage.TASK_LEDGER_FAULT.format(kind=item.kind), error
        )

    def stop_service(self) -> None:
        """停止 Bot 服务

        - 同时清掉任务服务装配，停服后再取为未装配
        """
        if not self._service:
            return
        self.logger.debug(EngineMessage.STOPPING)

        service = self._service
        self._service = None
        service.stop()
        reset_task_service()
