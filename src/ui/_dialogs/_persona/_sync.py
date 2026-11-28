"""内置模板更新弹窗

- 提示内置模板有更新，并给出一键覆盖实例副本的入口
"""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from finshin_sdk.domain.config import ConfigRef
from skin.qss import build_notice_dialog_qss
from skin.theme import NOTICE_DIALOG, ButtonStyle
from utils.config_state import config_view

from ..._bridge import gui_bridge
from ..._primitives import BaseDialog, make_button, set_margins
from .._notice import NoticeDialog


class PersonaSyncDialog(BaseDialog):
    """内置模板更新提示弹窗

    - 覆盖副本由按钮当场授权，点确认才把正文交本体改写
    """

    RESULT_WINDOW = True

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent=parent, title=NOTICE_DIALOG.persona_title)
        self.setStyleSheet(build_notice_dialog_qss())

        layout = QVBoxLayout(self)
        set_margins(layout, NOTICE_DIALOG.pad)
        layout.setSpacing(NOTICE_DIALOG.spacing)
        tip = QLabel(
            NOTICE_DIALOG.persona_text.format(button=NOTICE_DIALOG.persona_apply_text)
        )
        tip.setWordWrap(True)
        tip.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(tip)
        layout.addStretch()
        layout.addLayout(self._make_buttons())

        self.setFixedWidth(NOTICE_DIALOG.width)
        height = max(NOTICE_DIALOG.height, layout.sizeHint().height())
        self.setFixedHeight(height)

    @staticmethod
    def notify_update(
        parent: QWidget | None = None,
        *,
        source: str,
        item: ConfigRef,
        root: Path | None,
    ) -> None:
        """提示本版模板，确认后交本体落盘"""
        view = config_view(source, root)
        template = view.template_text(item)
        if not template:
            NoticeDialog.notify(NOTICE_DIALOG.persona_apply_fail, parent=parent)
            return
        dialog = PersonaSyncDialog(parent=parent)
        dialog.raise_()
        dialog.activateWindow()
        accepted = dialog.exec() == dialog.DialogCode.Accepted
        view.stamp_template(item)
        if accepted:
            gui_bridge.persona_committed.emit(template, "内置模板", source, item)

    def _make_buttons(self) -> QHBoxLayout:
        """建两颗选择按钮"""
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_keep = make_button(NOTICE_DIALOG.persona_keep_text, ButtonStyle.OUTLINE)
        btn_keep.clicked.connect(self.reject)
        btn_apply = make_button(
            NOTICE_DIALOG.persona_apply_text, ButtonStyle.PRIMARY, default=True
        )
        btn_apply.clicked.connect(self.accept)
        btn_layout.addWidget(btn_keep)
        btn_layout.addWidget(btn_apply)
        return btn_layout
