"""组件版本读数与操作

- 接口包只供选版阅读，适配器可按平台卸载
"""

from collections.abc import Sequence

from finshin_sdk.domain.ids import PlatformCode
from services.env_setup.platform_rows import (
    ComponentRow,
    ComponentSource,
)
from services.env_setup.platform_state import (
    deps_text,
    source_origin,
    target_note,
    update_target,
    upgrade_target,
)
from skin.messages import PlatformMessage
from skin.theme import ButtonSize, ButtonStyle

from .._primitives import SearchRow, make_button
from ._catalog_dialog import CatalogDialog
from ._platform_flow import install_flow, uninstall_flow
from ._platform_text import action_text, origin_text, source_text, version_cells
from ._versions_dialog import open_versions


def add_component(
    host: CatalogDialog,
    widget: SearchRow,
    row: ComponentRow,
    rows: Sequence[ComponentRow],
) -> str:
    """装配组件读数并交出版本搜索文本"""
    cells, version = version_cells(rows, row)
    widget.add_cells(cells)
    if row.platform:
        target = (
            upgrade_target(rows, row) if row.installed else update_target(rows, row)
        )
        note = target_note(rows, row)
        if not row.plugin:
            widget.add_line(f"{PlatformMessage.LABEL_SOURCE}：{source_text(row)}")
            compatible = update_target(rows, row)
            origin = origin_text(
                source_origin(rows, row), compatible.version if compatible else ""
            )
            if origin:
                widget.add_line(f"{PlatformMessage.LABEL_ORIGIN}：{origin}")
            requires = deps_text(row)
            if requires:
                widget.add_line(f"{PlatformMessage.LABEL_DEPS}：{requires}")
        if row.release and not row.source_protected and (target or note):
            button = make_button(action_text(row), ButtonStyle.PRIMARY)
            button.setAutoDefault(False)
            button.setEnabled(target is not None and not note)
            if target is not None:
                button.clicked.connect(
                    lambda: install_flow(host.refresh_rows, [target])
                )
            widget.head.addWidget(button)
            widget.add_line(note)
        if not row.plugin and row.source == ComponentSource.INSTALLED:
            widget.head.addWidget(
                make_button(
                    PlatformMessage.BTN_UNINSTALL,
                    ButtonStyle.DANGER,
                    on_click=lambda: uninstall_flow(
                        host, host.refresh_rows, PlatformCode(row.platform)
                    ),
                )
            )
    if row.release:
        widget.head.addWidget(
            make_button(
                PlatformMessage.BTN_OTHER_VERSIONS,
                ButtonStyle.OUTLINE,
                size=ButtonSize.SMALL,
                on_click=lambda: open_versions(host, row, rows, host.refresh_rows),
            )
        )
    return version
