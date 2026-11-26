"""文件入口行

- 标题在上，动作按钮在下一排
- 按钮参数与回调都由调用方提供
"""

from collections.abc import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from skin.theme import SETTINGS_DIALOG

from .._primitives import ButtonBar, ButtonSpec, set_margins


class ConfigFileRow(QWidget):
    """文件入口行"""

    def __init__(
        self,
        title: str,
        actions: Sequence[ButtonSpec],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        set_margins(layout, SETTINGS_DIALOG.margin)
        layout.setSpacing(SETTINGS_DIALOG.desc_spacing)

        title_label = QLabel(title)
        title_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        button_bar = ButtonBar(
            actions,
            self,
            align_left=True,
            spacing=SETTINGS_DIALOG.desc_spacing,
        )

        layout.addWidget(title_label)
        layout.addWidget(button_bar)
