"""平台组件面板

- 已装与未装按组展示，一键更新按完整清单执行
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget

from services.env_setup.platform_rows import ComponentBucket, component_rows
from services.env_setup.platform_state import update_targets
from skin.messages import PlatformMessage
from skin.theme import PLATFORM_DIALOG, ButtonStyle

from .._lifecycle import ensure_app
from .._primitives import SearchRow, make_button, set_margins
from ._catalog_dialog import CatalogDialog
from ._platform_block import add_component
from ._platform_flow import install_flow
from ._platform_text import name_text


class _PlatformDialog(CatalogDialog):
    """平台组件面板"""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(
            parent,
            PLATFORM_DIALOG.title,
            (PlatformMessage.NAME, PlatformMessage.LABEL_VERSION),
            placeholder=PlatformMessage.SEARCH_PLACEHOLDER,
        )
        set_margins(self.body, PLATFORM_DIALOG.pad)
        self.body.setSpacing(PLATFORM_DIALOG.spacing)
        self._all = make_button(PlatformMessage.BTN_UPDATE_ALL, ButtonStyle.PRIMARY)
        self._all.clicked.connect(self._update_all)
        self.body.addWidget(self._all, alignment=Qt.AlignmentFlag.AlignCenter)
        self._all.hide()
        self.setFixedSize(PLATFORM_DIALOG.width, PLATFORM_DIALOG.height)

    def _update_all(self) -> None:
        """按当前环境重新核对整批目标"""
        install_flow(self.refresh_rows, update_targets(component_rows(self.catalog)))

    def populate(self) -> None:
        """列出接口包及各适配器"""
        self.search.clear()
        rows = component_rows(self.catalog)
        for row in rows:
            name = name_text(row)
            widget = SearchRow(name)
            version = add_component(self, widget, row, rows)
            self.search.add_row(
                widget,
                {PlatformMessage.NAME: name, PlatformMessage.LABEL_VERSION: version},
                installed=bool(row.installed),
            )
        self._all.setVisible(
            any(row.bucket == ComponentBucket.UPGRADABLE for row in rows)
        )


def open_platform_dialog(parent: QWidget | None = None) -> None:
    """打开平台组件面板"""
    ensure_app()
    _PlatformDialog(parent).exec()
