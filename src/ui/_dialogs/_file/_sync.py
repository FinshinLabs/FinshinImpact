"""文件型配置项模板更新弹窗

- 提示内置模板有更新，并给出一键覆盖实例副本的入口
- 覆盖由按钮当场授权，确认才把正文交本体改写
"""

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from finshin_sdk.domain.config import ConfigRef
from skin.qss import build_notice_dialog_qss
from skin.theme import NOTICE_DIALOG, SETTINGS_DIALOG, ButtonStyle
from utils.config_state import SourceConfigView, config_view

from ..._bridge import gui_bridge
from ..._primitives import make_button, set_margins
from .._notice import NoticeDialog
from ._base import FileConfigDialog


class FileSyncDialog(FileConfigDialog):
    """文件模板更新提示弹窗"""

    RESULT_WINDOW = True

    def __init__(
        self,
        view: SourceConfigView,
        item: ConfigRef,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(
            NOTICE_DIALOG.file_title,
            build_notice_dialog_qss(),
            view,
            item,
            parent,
        )
        label = view.field_label(item)

        layout = QVBoxLayout(self)
        set_margins(layout, NOTICE_DIALOG.pad)
        layout.setSpacing(NOTICE_DIALOG.spacing)
        tip = QLabel(
            NOTICE_DIALOG.file_text.format(
                button=NOTICE_DIALOG.file_apply_text, label=label
            )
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
            label = view.field_label(item)
            NoticeDialog.notify(
                NOTICE_DIALOG.file_apply_fail.format(label=label), parent=parent
            )
            return
        dialog = FileSyncDialog(view, item, parent)

        # 启动复核不抢前台：短暂置顶让人看得见，到点原地退回
        result = dialog.present(on_top=True, activate=False)
        if result == dialog.DialogCode.Accepted:
            dialog._commit(template, SETTINGS_DIALOG.file_label_template)
        else:
            gui_bridge.file_template_reviewed.emit(source, item, view.template_root)

    def _make_buttons(self) -> QHBoxLayout:
        """建两颗选择按钮"""
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_keep = make_button(NOTICE_DIALOG.file_keep_text, ButtonStyle.OUTLINE)
        btn_keep.clicked.connect(self.reject)
        btn_apply = make_button(
            NOTICE_DIALOG.file_apply_text, ButtonStyle.PRIMARY, default=True
        )
        btn_apply.clicked.connect(self.accept)
        btn_layout.addWidget(btn_keep)
        btn_layout.addWidget(btn_apply)
        return btn_layout
