"""文件型配置项正文入口

- 面板给预览、编辑与打开本地文件三个入口
- 预览注入主人，编辑与按文件确认都交拍板窗
"""

from PySide6.QtWidgets import QHBoxLayout, QTextEdit, QVBoxLayout, QWidget

from finshin_sdk.domain.config import ConfigRef
from skin.qss import build_settings_dialog_qss
from skin.theme import (
    NOTICE_DIALOG,
    SETTINGS_DIALOG,
    ButtonSize,
    ButtonStyle,
    ObjectName,
)
from system.profile_env import inject_owner
from system.shell import open_directory
from utils.config_state import SourceConfigView

from ..._primitives import BaseDialog, ButtonSpec, make_button, set_margins
from .._file_row import ConfigFileRow
from .._notice import NoticeDialog
from ._edit import PersonaEditorDialog
from ._resolve import PersonaResolveDialog


class _PersonaPreviewDialog(BaseDialog):
    """人设正文预览"""

    def __init__(self, text: str, parent: QWidget | None = None) -> None:
        super().__init__(parent=parent, title=SETTINGS_DIALOG.persona_title)
        self.setStyleSheet(build_settings_dialog_qss())

        layout = QVBoxLayout(self)
        set_margins(layout, SETTINGS_DIALOG.input_padding_h)
        layout.setSpacing(SETTINGS_DIALOG.desc_spacing)

        body = QTextEdit()
        body.setObjectName(ObjectName.PERSONA_PREVIEW)
        body.setReadOnly(True)
        body.setMinimumSize(
            SETTINGS_DIALOG.persona_preview_width,
            SETTINGS_DIALOG.persona_preview_height,
        )
        body.setMarkdown(text)
        layout.addWidget(body, stretch=1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close = make_button(
            SETTINGS_DIALOG.persona_close_text, ButtonStyle.OUTLINE, default=True
        )
        close.clicked.connect(self.accept)
        btn_layout.addWidget(close)
        layout.addLayout(btn_layout)


class PersonaPreviewRow(ConfigFileRow):
    """人设正文入口行"""

    def __init__(self, parent: QWidget | None = None) -> None:
        self._view: SourceConfigView | None = None
        self._item: ConfigRef | None = None
        super().__init__(
            SETTINGS_DIALOG.persona_label,
            (
                ButtonSpec(
                    SETTINGS_DIALOG.persona_preview_text,
                    ButtonStyle.PRIMARY,
                    size=ButtonSize.SMALL,
                    on_click=self._on_preview_clicked,
                ),
                ButtonSpec(
                    SETTINGS_DIALOG.persona_edit_text,
                    ButtonStyle.PRIMARY,
                    size=ButtonSize.SMALL,
                    on_click=self._on_edit_clicked,
                ),
                ButtonSpec(
                    SETTINGS_DIALOG.persona_open_file_text,
                    ButtonStyle.PRIMARY,
                    size=ButtonSize.SMALL,
                    on_click=self._on_open_file_clicked,
                ),
            ),
            parent,
        )

    def bind(self, view: SourceConfigView, item: ConfigRef) -> None:
        """绑定来源视图与文件型配置项"""
        self._view = view
        self._item = item

    def _applied(self) -> str:
        if self._view is None or self._item is None:
            return ""
        return (
            self._view.read_applied(self._item)
            or self._view.read_text(self._item)
            or self._view.template_text(self._item)
        )

    def _on_preview_clicked(self) -> None:
        """弹窗渲染注入主人后的正文"""
        if self._view is None:
            return
        text = inject_owner(self._applied(), self._view.owner_id)
        _PersonaPreviewDialog(text, parent=self.window()).exec()

    def _on_edit_clicked(self) -> None:
        """编辑正文后交拍板窗"""
        if self._view is None or self._item is None:
            return
        applied = self._applied()
        edited = PersonaEditorDialog.edit(
            applied, applied, self._view, self._item, parent=self.window()
        )
        if edited is None:
            return
        PersonaResolveDialog.resolve(
            applied,
            edited,
            SETTINGS_DIALOG.persona_label_active,
            SETTINGS_DIALOG.persona_label_edited,
            parent=self.window(),
            view=self._view,
            item=self._item,
        )

    def _on_open_file_clicked(self) -> None:
        """打开人设目录，确认后按文件正文进拍板窗"""
        if self._view is None or self._item is None:
            return
        target = self._view.text_path(self._item)
        if target is None or not self._view.read_text(self._item):
            NoticeDialog.notify(
                SETTINGS_DIALOG.persona_file_missing, parent=self.window()
            )
            return
        try:
            open_directory(target.parent)
        except OSError:
            NoticeDialog.notify(
                SETTINGS_DIALOG.persona_open_dir_fail, parent=self.window()
            )
            return
        NoticeDialog.require(
            SETTINGS_DIALOG.persona_open_file_tip.format(
                name=target.name, button=NOTICE_DIALOG.ok_text
            ),
            parent=self.window(),
        )
        disk = self._view.read_text(self._item)
        if not disk:
            NoticeDialog.notify(
                SETTINGS_DIALOG.persona_file_read_fail, parent=self.window()
            )
            return
        applied = self._applied()
        if disk == applied:
            NoticeDialog.notify(
                SETTINGS_DIALOG.persona_resolve_same, parent=self.window()
            )
            return
        PersonaResolveDialog.resolve(
            applied,
            disk,
            SETTINGS_DIALOG.persona_label_active,
            SETTINGS_DIALOG.persona_label_file,
            parent=self.window(),
            view=self._view,
            item=self._item,
        )
