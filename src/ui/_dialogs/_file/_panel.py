"""文件型配置项正文预览窗

- 按字段展示名定标题
- 只读展示注入主人后的正文
"""

from PySide6.QtWidgets import QHBoxLayout, QTextEdit, QVBoxLayout, QWidget

from finshin_sdk.domain.config import ConfigRef
from skin.qss import build_settings_dialog_qss
from skin.theme import SETTINGS_DIALOG, ButtonStyle, ObjectName
from utils.config_state import SourceConfigView

from ..._primitives import make_button, set_margins
from ._base import FileConfigDialog


class FilePreviewDialog(FileConfigDialog):
    """文件正文预览窗"""

    def __init__(
        self,
        text: str,
        view: SourceConfigView,
        item: ConfigRef,
        parent: QWidget | None = None,
    ) -> None:
        label = view.field_label(item)
        super().__init__(
            SETTINGS_DIALOG.file_preview_title.format(label=label),
            build_settings_dialog_qss(),
            view,
            item,
            parent,
        )

        layout = QVBoxLayout(self)
        set_margins(layout, SETTINGS_DIALOG.input_padding_h)
        layout.setSpacing(SETTINGS_DIALOG.desc_spacing)

        body = QTextEdit()
        body.setObjectName(ObjectName.FILE_PREVIEW)
        body.setReadOnly(True)
        body.setMinimumSize(
            SETTINGS_DIALOG.file_preview_width,
            SETTINGS_DIALOG.file_preview_height,
        )
        body.setMarkdown(text)
        layout.addWidget(body, stretch=1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close = make_button(
            SETTINGS_DIALOG.file_close_text, ButtonStyle.OUTLINE, default=True
        )
        close.clicked.connect(self.accept)
        btn_layout.addWidget(close)
        layout.addLayout(btn_layout)
