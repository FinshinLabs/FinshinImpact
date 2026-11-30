"""文件型配置项正文编辑窗

- 按字段展示名与说明定标题和提示
- 确认只交回待生效正文，从模板读取先开拍板窗
"""

from PySide6.QtWidgets import QHBoxLayout, QLabel, QTextEdit, QVBoxLayout, QWidget

from finshin_sdk.domain.config import ConfigRef
from skin.qss import build_settings_dialog_qss
from skin.theme import SETTINGS_DIALOG, ButtonStyle, ObjectName
from utils.config_state import SourceConfigView

from ..._primitives import ButtonBar, ButtonSpec, set_margins
from .._notice import NoticeDialog
from ._base import FileConfigDialog
from ._resolve import FileResolveDialog


class FileEditorDialog(FileConfigDialog):
    """文件正文编辑器"""

    def __init__(
        self,
        text: str,
        baseline: str,
        view: SourceConfigView,
        item: ConfigRef,
        parent: QWidget | None = None,
    ) -> None:
        label = view.field_label(item)
        super().__init__(
            SETTINGS_DIALOG.file_editor_title.format(label=label),
            build_settings_dialog_qss(),
            view,
            item,
            parent,
        )
        self._baseline = baseline

        layout = QVBoxLayout(self)
        set_margins(layout, SETTINGS_DIALOG.input_padding_h)
        layout.setSpacing(SETTINGS_DIALOG.desc_spacing)

        body = QTextEdit()
        body.setObjectName(ObjectName.FILE_PREVIEW)
        body.setMinimumSize(
            SETTINGS_DIALOG.file_preview_width,
            SETTINGS_DIALOG.file_editor_height,
        )
        body.setPlainText(text)
        layout.addWidget(body, stretch=1)

        tip = QLabel(view.field_desc(item) or SETTINGS_DIALOG.file_editor_tip)
        tip.setWordWrap(True)
        layout.addWidget(tip)

        btn_layout = QHBoxLayout()
        left_bar = ButtonBar(
            [
                ButtonSpec(
                    SETTINGS_DIALOG.file_use_template,
                    ButtonStyle.DANGER,
                    on_click=self._on_use_template,
                )
            ],
            self,
            align_left=True,
        )
        btn_layout.addWidget(left_bar)
        right_bar = self.install_button_bar(
            btn_layout,
            [
                ButtonSpec(
                    SETTINGS_DIALOG.cancel_text,
                    ButtonStyle.OUTLINE,
                    on_click=self.reject,
                ),
                ButtonSpec(
                    SETTINGS_DIALOG.confirm_text,
                    ButtonStyle.PRIMARY,
                    on_click=self.accept,
                    default=True,
                ),
            ],
        )
        btn_layout.setStretchFactor(right_bar, 1)
        layout.addLayout(btn_layout)

        self._body = body

    @staticmethod
    def edit(
        text: str,
        baseline: str,
        view: SourceConfigView,
        item: ConfigRef,
        parent: QWidget | None = None,
    ) -> str | None:
        """模态展示并取回待生效正文"""
        dialog = FileEditorDialog(text, baseline, view, item, parent)
        if dialog.exec() != dialog.DialogCode.Accepted:
            return None
        return dialog._body.toPlainText()

    def _on_use_template(self) -> None:
        """读取模板正文，先交拍板窗确认"""
        template = self._view.template_text(self._item)
        if not template:
            NoticeDialog.notify(SETTINGS_DIALOG.file_no_template, parent=self)
            return
        parent = self.parentWidget()
        self.reject()
        FileResolveDialog.resolve(
            self._baseline,
            template,
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_template,
            parent=parent,
            view=self._view,
            item=self._item,
        )
