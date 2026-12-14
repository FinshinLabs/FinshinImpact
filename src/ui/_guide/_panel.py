"""插件设置面板

- 已装插件按命令抢占结果显示勾选位，未装行只提供安装和选版
- 重扫保留当前选择，保存时按全局保留清单增量补装缺件
"""

from PySide6.QtWidgets import QCheckBox, QLabel, QListWidgetItem, QWidget

from finshin_sdk.contracts import PluginManifestDTO
from services.env_setup.deps_install import install_deps
from services.env_setup.deps_manifest import catalog_digest, load_manifests
from services.env_setup.deps_startup import missing_global
from services.env_setup.platform_rows import ComponentSource, component_rows, plugin_row
from services.env_setup.subprocess_ops import is_pin_installed
from services.env_setup.toolchain import dev_mode
from services.tasks import settle_disabled
from skin.messages import DialogMessage, PlatformMessage, PluginMessage
from skin.theme import GLOBAL, PANEL, ButtonStyle, ObjectName
from system.distributions import installed_version
from system.plugin_manifest import display_name, shadowed_plugins
from system.plugin_rejections import take_rejections
from system.plugin_roster import is_plugin_enabled, resolve_claims
from system.plugin_state import (
    StateKeys,
    load_instance_enabled,
    save_state,
    state_path_of,
)

from .._lifecycle import ensure_app
from .._primitives import SearchRow, TickedCheckBox, make_button
from ._catalog_dialog import CatalogDialog
from ._conflict import claims_of, clash_lines, make_clash_button, make_command_button
from ._platform_block import add_component
from ._popup import show_popup
from ._progress import run_with_progress

MODE_AUTO = "auto"
MODE_EDIT = "edit"


def _status_label(manifest: PluginManifestDTO) -> str:
    """插件依赖状态"""
    missing = sum(1 for pin in manifest.deps if not is_pin_installed(pin))
    if not missing:
        return PluginMessage.STATUS_INSTALLED
    if dev_mode():
        return PluginMessage.STATUS_DEV_SKIP
    return PluginMessage.STATUS_MISSING.format(count=missing)


def _search_fields(manifest: PluginManifestDTO) -> dict[str, str]:
    """插件显示名与可搜索的命令名"""
    return {
        PlatformMessage.NAME: display_name(manifest),
        PluginMessage.SEARCH_SCOPE_CMD: "\n".join(
            f"/{command.cmd}"
            for section in manifest.declaration.help
            for command in section.commands
        ),
    }


class _PluginPanelDialog(CatalogDialog):
    """插件设置面板"""

    def __init__(
        self, code: str, *, mode: str = MODE_AUTO, parent: QWidget | None = None
    ) -> None:
        super().__init__(
            parent,
            PluginMessage.TITLE.format(code=code),
            (PlatformMessage.NAME,),
            placeholder=PluginMessage.SEARCH_PLACEHOLDER,
            local_scope=PluginMessage.SEARCH_SCOPE_CMD,
            empty_local=PluginMessage.EMPTY_LOCAL,
            search_empty=PluginMessage.SEARCH_EMPTY,
        )
        self._code = code
        self._manifests: list[PluginManifestDTO] = []
        self._items: dict[str, QListWidgetItem] = {}
        self._titles: dict[str, str] = {}
        self._lines: dict[str, list[str]] = {}
        self._enabled = load_instance_enabled(state_path_of(code), StateKeys.ENABLED)
        self.resize(PANEL.width, PANEL.height)
        self.setMinimumSize(PANEL.min_width, PANEL.min_height)
        self._save = make_button(
            PluginMessage.BTN_SAVE_START
            if mode == MODE_AUTO
            else DialogMessage.BTN_SAVE,
            ButtonStyle.PRIMARY,
            default=True,
            on_click=self._on_save,
        )
        self._save.hide()
        self._save.setEnabled(False)
        self.body.addWidget(self._save)

    def populate(self) -> None:
        """按短名合并本地加载记录和在线发行件"""
        if self._save.isEnabled():
            self._enabled = frozenset(self._checked_names())
        self._items.clear()
        self.search.clear()
        self._rows = component_rows(self.catalog)
        self._manifests = load_manifests()
        rejected = dict(take_rejections())
        self._titles = {m.name: display_name(m) for m in self._manifests}
        _, conflicts = resolve_claims(claims_of(self._manifests), self._enabled)
        self._lines = {
            m.name: clash_lines(conflicts.get(m.name, ()), self._titles)
            for m in self._manifests
        }
        for manifest in self._manifests:
            name = manifest.name
            widget = self._make_row(
                manifest, is_plugin_enabled(name, self._enabled), self._lines[name]
            )
            self._items[name] = self.search.add_row(
                widget, _search_fields(manifest), installed=True
            )
        for loser, winner in shadowed_plugins():
            clash = [PluginMessage.CONFLICT_NAME.format(claimant=self._titles[winner])]
            widget = self._make_row(loser, False, clash, shadowed=True)
            self.search.add_row(widget, _search_fields(loser), installed=True)
        if self.catalog:
            for name, release in self.catalog.plugins.items():
                if name in self._titles:
                    continue
                version = installed_version(release.distribution)
                source = ComponentSource.INSTALLED if version else ComponentSource.NONE
                row = plugin_row(name, version, release, source=source)
                widget = SearchRow(name, summary=release.distribution)
                if version:
                    widget.add_line(
                        PlatformMessage.UNLOADED.format(
                            reason=rejected.get(name, PlatformMessage.NOT_LOADED)
                        )
                    )
                add_component(self, widget, row, (*self._rows, row))
                self.search.add_row(
                    widget,
                    {PlatformMessage.NAME: f"{name} {release.distribution}"},
                    installed=bool(version),
                )
        self._save.setEnabled(True)
        self._save.show()

    def _make_row(
        self,
        manifest: PluginManifestDTO,
        checked: bool,
        lines: list[str],
        *,
        shadowed: bool = False,
    ) -> SearchRow:
        """装配本地插件行"""
        if lines:
            label = (
                PluginMessage.BTN_DUP_NAME if shadowed else PluginMessage.BTN_CONFLICT
            )
            slot: QWidget = make_clash_button(self, lines, label)
        elif manifest.bundled:
            slot = QLabel(PluginMessage.ROW_BUNDLED)
            slot.setObjectName(ObjectName.ROW_BUNDLED_MARK)
        else:
            check = TickedCheckBox(GLOBAL.check_size, PANEL.col_gap)
            check.setChecked(checked)
            check.clicked.connect(self._apply_clashes)
            slot = check
        slot.setFixedWidth(PANEL.check_width)
        widget = SearchRow(
            display_name(manifest),
            leading=slot,
            summary=manifest.declaration.summary,
        )
        widget.head.addWidget(QLabel(_status_label(manifest)))
        widget.head.addWidget(make_command_button(self, manifest))
        release = (
            self.catalog.plugins.get(manifest.name)
            if self.catalog and not (shadowed or manifest.bundled)
            else None
        )
        source = (
            ComponentSource.INSTALLED if manifest.version else ComponentSource.TREE_ONLY
        )
        row = plugin_row(manifest.name, manifest.version, release, source=source)
        add_component(self, widget, row, (*self._rows, row))
        return widget

    def _apply_clashes(self) -> None:
        """按全表勾选更新命令冲突"""
        enabled = frozenset(self._checked_names())
        _, conflicts = resolve_claims(claims_of(self._manifests), enabled)
        for manifest in self._manifests:
            name = manifest.name
            lines = clash_lines(conflicts.get(name, ()), self._titles)
            if lines == self._lines[name]:
                continue
            self._lines[name] = lines
            widget = self._make_row(manifest, name in enabled, lines)
            self.search.rows.setItemWidget(self._items[name], widget)
        self.search.refresh()

    def _checked_names(self) -> list[str]:
        """取全部已勾选的外部插件名"""
        names: list[str] = []
        for name, item in self._items.items():
            widget = self.search.rows.itemWidget(item)
            check = widget.findChild(QCheckBox) if widget else None
            if check and check.isChecked():
                names.append(name)
        return names

    def _on_save(self) -> None:
        """保存启用集与目录指纹并补装缺件"""
        enabled = self._checked_names()
        path = state_path_of(self._code)
        previous = load_instance_enabled(path, StateKeys.ENABLED) or ()
        manifests = load_manifests()
        catalog = catalog_digest(manifests) if manifests else ""
        save_state(path, enabled, catalog)
        settle_disabled(name for name in previous if name not in enabled)
        if not dev_mode():
            missing = missing_global()
            if missing:
                failed = run_with_progress(
                    PluginMessage.PROGRESS_RUNTIME,
                    lambda on_line: install_deps(missing, on_line),
                )
                if failed:
                    show_popup(
                        PluginMessage.SETTLE_TITLE,
                        PluginMessage.SAVE_FAIL.format(items="\n".join(failed)),
                        parent=self,
                    )
        self.accept()


def open_panel(
    code: str, *, mode: str = MODE_AUTO, parent: QWidget | None = None
) -> bool:
    """打开面板并返回是否保存"""
    if not code:
        raise ValueError(PluginMessage.PANEL_NEED_CODE)
    ensure_app()
    dialog = _PluginPanelDialog(code, mode=mode, parent=parent)
    return bool(dialog.exec())
