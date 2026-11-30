"""配置应用

- 校验当前配置并决定是否重启引擎
- 单个来源的校验与写盘
- 插件来源重绑后派发配置应用，适配器来源留到关面板前重启
"""

from pathlib import Path
from typing import TYPE_CHECKING

from exceptions import ConfigOutputError
from finshin_sdk.contracts import (
    FieldErrors,
    Moment,
)
from finshin_sdk.domain.config import ConfigPath, ConfigRef
from finshin_sdk.domain.ids import SourceCode
from skin.messages import CheckMessage, DialogMessage
from system.profile_env import INSTANCE_PROFILE_NAME, get_profile, read_token
from ui import gui_bridge
from utils.config import (
    ProbeRecord,
    SourceSaveRequest,
    ensure_source_files,
    load_config,
    merge_source_config,
    save_config,
)
from utils.config.pending import (
    PendingAction,
    PendingConfig,
    clear_pending,
    read_pending,
    write_pending,
)
from utils.config.sources import SourceKind, source_identity
from utils.config_state import config_manager, config_view
from utils.network import link_report
from utils.paths import PLATFORM, PROFILE_DIR
from utils.plugin import bind_plugin_config, enabled_manifests

from .._adapter_host import parts_for
from ..error_guard import error_guard

if TYPE_CHECKING:
    from ._manager import BotManager


def get_token_func() -> str:
    """读取校验用的凭证"""
    return read_token(get_profile())


def _is_token_fatal(errors: FieldErrors) -> bool:
    """判定是否凭证致命错

    - 面板改不了凭证，报错即致命
    """
    item = parts_for(PLATFORM).credential.item
    path = ConfigPath(
        source=SourceCode(source_identity(SourceKind.ADAPTER, str(PLATFORM))),
        section=item.section,
        key=item.key,
    )
    return path in errors


def _combined_pending(
    action: PendingAction, changed: tuple[ConfigRef, ...]
) -> tuple[PendingConfig, PendingConfig | None]:
    """把新动作并入尚未结清的待办"""
    previous = read_pending()
    items = set(changed)
    if previous is not None:
        items.update(previous.changed)
    ordered = tuple(sorted(items, key=lambda item: (item.section, item.key)))
    if action == "restart" or (previous is not None and previous.action == "restart"):
        return PendingConfig("restart", ordered), previous
    return PendingConfig("dispatch", ordered), previous


class ConfigApplier:
    """配置应用器"""

    def __init__(self, host: "BotManager") -> None:
        self._host = host
        self._last_applied: tuple[str, str | None] | None = None
        self._resolved_proxy: str | None = None
        self._pending_restart = False
        self._startup_applied: list[str] = []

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

        pending = read_pending()
        if pending is not None and pending.action == "restart":
            clear_pending()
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
            applied = await self._dispatch_pending(pending)
            if not applied:
                gui_bridge.request_notice.emit(CheckMessage.CONFIG_APPLY_FAILED, False)
            else:
                clear_pending()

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
        """校验并保存单个来源"""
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
            pending, previous = _combined_pending(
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
                    item
                    for item in enabled_manifests(PROFILE_DIR / INSTANCE_PROFILE_NAME)
                    if item.name == name
                )
                bind_plugin_config(manifest)
                if not await self._dispatch_now(pending, previous, changed):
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

    async def _write_source(
        self,
        request: SourceSaveRequest,
        pending: PendingConfig,
        previous: PendingConfig | None,
    ) -> bool:
        """先落待办戳再写配置，任一失败都不报保存成功"""
        host = self._host
        source = request.source
        candidate = merge_source_config(
            config_manager.schema, load_config(), source, request.candidate
        )
        stamped = False
        try:
            write_pending(pending)
            stamped = True
            save_config(candidate)
        except (OSError, ConfigOutputError) as e:
            if stamped:
                try:
                    if previous is None:
                        clear_pending()
                    else:
                        write_pending(previous)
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
            pending = read_pending()
            if self._pending_restart:
                pending = PendingConfig(
                    "dispatch", pending.changed if pending is not None else ()
                )
                write_pending(pending)
                await self._restart_verified(force=True)
                self._pending_restart = False
            ok = pending is None or await self._dispatch_pending(pending)
            if ok and pending is not None:
                clear_pending()
        except Exception as exc:
            host._logger.send_error("关闭面板时应用配置失败", exc)
            gui_bridge.config_finished.emit(False)
            return
        gui_bridge.config_finished.emit(ok)

    async def _dispatch_pending(self, pending: PendingConfig) -> bool:
        """按落盘待办重放同一批改动"""
        return await self._host._service_manager.dispatch(
            Moment.CONFIG_APPLIED, frozenset(pending.changed)
        )

    async def _dispatch_now(
        self,
        pending: PendingConfig,
        previous: PendingConfig | None,
        changed: tuple[ConfigRef, ...],
    ) -> bool:
        """立即重放本批改动，成后清待办或恢复原来的待重启"""
        immediate = (
            pending
            if previous is None or previous.action == "dispatch"
            else PendingConfig("dispatch", changed)
        )
        if not await self._dispatch_pending(immediate):
            return False
        if previous is None or previous.action == "dispatch":
            clear_pending()
        else:
            write_pending(previous)
        return True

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

    async def commit_file_config(
        self,
        text: str,
        label: str,
        source: str,
        item: ConfigRef,
        root: Path | None,
        *,
        dispatch: bool = True,
        notify: bool = True,
        summarize: bool = False,
    ) -> None:
        """文件正文落盘，正文变化才派发订阅

        - summarize 为真时记账待汇总，不逐条弹生效提示
        """
        view = config_view(source, root)
        changed = view.read_applied(item) != text
        if not view.write_text(item, text):
            gui_bridge.request_notice.emit(
                DialogMessage.SETUP_FILE_CREATE_FAIL.format(
                    label=view.field_label(item)
                ),
                False,
            )
            return
        if text == view.template_text(item):
            view.stamp_template(item)
        if changed:
            pending, previous = _combined_pending("dispatch", (item,))
            write_pending(pending)
            if dispatch and not await self._dispatch_now(pending, previous, (item,)):
                gui_bridge.request_notice.emit(CheckMessage.CONFIG_APPLY_FAILED, False)
                return
        if summarize:
            self._startup_applied.append(f"{view.field_label(item)}：{label}")
        if notify:
            tip = DialogMessage.FILE_APPLIED.format(label=label)
            gui_bridge.request_file_applied.emit(tip)

    async def acknowledge_file_template(
        self, source: str, item: ConfigRef, root: Path | None
    ) -> None:
        """保留原文件时记下已看过的模板"""
        config_view(source, root).stamp_template(item)

    def take_startup_applied(self) -> str | None:
        """取走启动复核期间的生效记账，转成一条汇总

        - 没有记过账回 None
        """
        if not self._startup_applied:
            return None
        lines = "\n".join(self._startup_applied)
        self._startup_applied.clear()
        return DialogMessage.FILES_APPLIED.format(lines=lines)

    def _request_setup(self, field_errors: FieldErrors | None = None) -> None:
        """弹出强制配置向导"""
        self._host._logger.info("检测到配置有误，弹出配置向导...")
        gui_bridge.request_force_setup.emit(field_errors or {})

    def get_config_func(self) -> tuple[str, str | None]:
        """读取 Token 与生效 Proxy"""
        return get_token_func(), self._resolved_proxy
