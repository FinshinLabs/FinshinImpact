"""文件型配置项弹窗共用件

- 持有来源视图与配置项身份
- 统一发落盘信号并带上模板根
"""

from PySide6.QtWidgets import QWidget

from finshin_sdk.domain.config import ConfigRef
from utils.config_state import SourceConfigView

from ..._bridge import gui_bridge
from ..._primitives import (
    BaseDialog,
    ClosePolicy,
)


class FileConfigDialog(BaseDialog):
    """文件型配置项弹窗基类"""

    def __init__(
        self,
        title: str,
        qss: str,
        view: SourceConfigView,
        item: ConfigRef,
        parent: QWidget | None = None,
        *,
        close_policy: ClosePolicy = ClosePolicy.FREE,
        close_button: bool = True,
    ) -> None:
        super().__init__(
            parent=parent,
            title=title,
            close_policy=close_policy,
            close_button=close_button,
        )
        self.setStyleSheet(qss)
        self._view = view
        self._item = item

    def _commit(self, text: str, label: str) -> None:
        """把选定正文交宿主落盘"""
        gui_bridge.file_committed.emit(
            text, label, str(self._view.source), self._item, self._view.template_root
        )
