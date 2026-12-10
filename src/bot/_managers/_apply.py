"""配置应用

- 校验当前配置并决定是否重启引擎
- 单个来源的校验与写盘
- 插件来源重绑后派发配置应用，适配器来源留到关面板前重启
"""

import asyncio
from typing import TYPE_CHECKING

from exceptions import ConfigOutputError, PluginMigrationError
from finshin_sdk.contracts import FieldErrors, PluginManifestDTO
from finshin_sdk.domain.config import ConfigPath
from finshin_sdk.domain.ids import SourceCode
from skin.messages import CheckMessage
from system.profile_env import get_profile, read_token
from ui import gui_bridge
from utils.config import (
    ProbeRecord,
    SourceKind,
    SourceSaveRequest,
    ensure_source_files,
    load_config,
    load_pending,
    merge_source_config,
    save_config,
    source_identity,
)
from utils.config_state import config_manager
from utils.network import link_report
from utils.paths import PLATFORM
from utils.plugin import bind_plugin_config, instance_enabled_manifests

from .._adapter_host import parts_for
from ..error_guard import error_guard
from ._pending_flow import PendingStampFlow, _PendingState

if TYPE_CHECKING:
    from ._manager import BotManager


def get_token_func() -> str:
    """读取校验用的凭证"""
    return read_token(get_profile())


def _is_token_fatal(errors: FieldErrors) -> bool:
    """判定是否凭证致命错

    - 面板改不了凭证，报错即致命
    """
    item = parts_for(PLATFORM).credential
    path = ConfigPath(
        source=SourceCode(source_identity(SourceKind.ADAPTER, str(PLATFORM))),
        section=item.section,
        key=item.fields[0].key,
    )
    return path in errors


class ConfigApplier:
    """配置应用器"""

    def __init__(self, host: "BotManager", flow: PendingStampFlow) -> None:
        self._host = host
        self._flow = flow
        self._last_applied: tuple[str, str | None] | None = None
        self._resolved_proxy: str | None = None
        self._pending_restart = False

    @error_guard("配置校验")
    async def apply_config(
        self,
        probes: dict[str, ProbeRecord] | None = None,
        *,
        force_restart: bool = False,
    ) -> None:
        """应用当前配置

        - 校验通过才重启服务
        - 启动只补做上次留下的待派发，不补做待重启
        """
        host = self._host
        if host._shutdown:
            return

        pending = load_pending()
        if pending is not None and pending[0] == "restart":
            self._flow.clear()
            self._pending_restart = False
            pending = None

        gui_bridge.config_ready_changed.emit(False)
        await host._settings_manager.execute()
        verified = await host._settings_manager.verify_connectivity(probes=probes)
        if not verified:
            await self._settle_failure(False)
            return

        self._resolved_proxy = host._settings_manager.resolved_proxy
        await self._restart_verified(force=force_restart)
        if pending is not None:
            applied = await self._flow.replay(pending[1])
            if not applied:
                gui_bridge.request_notice.emit(CheckMessage.CONFIG_APPLY_FAILED, False)
            else:
                self._flow.clear()

    async def _restart_verified(self, *, force: bool = False) -> None:
        """重启已通过校验的服务"""
        host = self._host
        try:
            fingerprint = self.get_config_func()
        except Exception:
            fingerprint = None
        if not force and fingerprint is not None and self._last_applied == fingerprint:
            host._logger.info("配置验证通过，运行参数未变，跳过重启")
            gui_bridge.config_ready_changed.emit(True)
            return

        hot_restart = self._last_applied is not None
        if hot_restart:
            gui_bridge.service_restarting.emit(True)
        try:
            host.stop_service()
            await host._service_manager.execute()
            self._last_applied = fingerprint
            host._logger.info("配置验证通过，服务运行中")
        except Exception:
            if hot_restart:
                gui_bridge.service_restarting.emit(False)
            raise

        gui_bridge.config_ready_changed.emit(True)

    @error_guard("单类配置校验")
    async def apply_source(self, request: SourceSaveRequest) -> None:
        """校验单个来源，按请求是否写盘决定落盘"""
        host = self._host
        source = request.source
        try:
            if host._shutdown:
                return
            config_manager.load(request.candidate)
            passed = await host._settings_manager.verify_connectivity(
                selected_source=source, probes=request.probes, changed=request.changed
            )
            if not passed:
                host._logger.error(f"来源 {source} 未准备好，配置未写入")
                await self._settle_failure(True)
                gui_bridge.config_source_done.emit(
                    source, False, dict(host._settings_manager.last_errors), None
                )
                return

            entry = next(
                entry
                for entry in host._settings_manager.sources
                if source_identity(entry.kind, entry.code) == source
            )
            is_plugin = entry.kind is SourceKind.PLUGIN
            changed = tuple(
                sorted(request.changed, key=lambda item: (item.section, item.key))
            )
            pending, previous = self._flow.combine(
                "dispatch" if is_plugin else "restart", changed
            )
            if request.write and not await self._write_source(
                request, pending, previous
            ):
                return

            record = host._settings_manager.last_probe or request.probes.get(source)
            if not request.write:
                gui_bridge.config_source_done.emit(source, True, {}, record)
                return

            if is_plugin:
                name = entry.code
                manifest = next(
                    item for item in instance_enabled_manifests() if item.name == name
                )
                try:
                    bind_plugin_config(manifest)
                except PluginMigrationError:
                    await self._settle_migration_failure(manifest)
                    gui_bridge.config_source_done.emit(source, False, {}, record)
                    return
                if not await self._flow.replay_now(pending, previous, changed):
                    host._logger.error(
                        f"来源 {source} 的配置应用失败，待关闭面板时重试"
                    )
                    gui_bridge.config_source_done.emit(source, False, {}, record)
                    return
            else:
                self._pending_restart = True
            gui_bridge.config_source_done.emit(source, True, {}, record)
        except Exception:
            gui_bridge.config_source_done.emit(source, False, {}, None)
            raise

    async def _settle_migration_failure(self, manifest: PluginManifestDTO) -> None:
        """迁移失败落账，放线程里跑避开运行中的事件循环"""
        from services.env_setup.deps_startup import settle_migration_failure

        await asyncio.to_thread(settle_migration_failure, get_profile(), manifest)

    async def _write_source(
        self,
        request: SourceSaveRequest,
        pending: _PendingState,
        previous: _PendingState | None,
    ) -> bool:
        """先落待办戳再写配置，任一失败都不报保存成功"""
        host = self._host
        source = request.source
        candidate = merge_source_config(
            config_manager.schema, load_config(), source, request.candidate
        )
        stamped = False
        try:
            self._flow.stamp(pending)
            stamped = True
            save_config(candidate)
        except (OSError, ConfigOutputError) as e:
            if stamped:
                try:
                    self._flow.restore(previous)
                except OSError:
                    host._logger.error("配置待办恢复失败，详情见日志", exc_info=True)
            host._logger.error(CheckMessage.WRITE_FAILED.format(err=e))
            await host._settings_manager.execute()
            gui_bridge.config_ready_changed.emit(False)
            self._request_setup()
            gui_bridge.config_source_done.emit(
                source, False, dict(host._settings_manager.last_errors), None
            )
            return False
        config_manager.load(candidate)
        ensure_source_files(host._settings_manager.sources)
        host._logger.info(f"来源 {source} 已写入磁盘")
        return True

    async def finish_config(self) -> None:
        """关面板前做完待重启与待派发"""
        host = self._host
        try:
            pending = load_pending()
            if self._pending_restart:
                pending = (
                    "dispatch",
                    pending[1] if pending is not None else (),
                )
                self._flow.stamp(pending)
                await self._restart_verified(force=True)
                self._pending_restart = False
            ok = pending is None or await self._flow.replay(pending[1])
            if ok and pending is not None:
                self._flow.clear()
        except Exception as exc:
            host._logger.send_error("关闭面板时应用配置失败", exc)
            gui_bridge.config_finished.emit(False)
            return
        gui_bridge.config_finished.emit(ok)

    async def _settle_failure(self, reload_disk: bool = False) -> None:
        """校验没过的收尾"""
        host = self._host
        if reload_disk:
            await host._settings_manager.execute()
        if not host._settings_manager.link_verified:
            link_report.reset("配置校验没过")
        self._resolved_proxy = None

        errors = host._settings_manager.last_errors
        if host._settings_manager.last_fatal or _is_token_fatal(errors):
            host._logger.error("Token 探测失败，弹窗引导退出")
            gui_bridge.request_notice.emit(CheckMessage.TOKEN_FATAL, True)
            return
        self._request_setup(errors)

    def _request_setup(self, field_errors: FieldErrors | None = None) -> None:
        """弹出强制配置向导"""
        self._host._logger.info("检测到配置有误，弹出配置向导...")
        gui_bridge.request_force_setup.emit(field_errors or {})

    def get_config_func(self) -> tuple[str, str | None]:
        """读取 Token 与生效 Proxy"""
        return get_token_func(), self._resolved_proxy
