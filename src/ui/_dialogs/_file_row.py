"""文件型配置项入口行

- 标题取字段展示名，动作依次为预览、编辑与本地文件
- 编辑与本地文件都先比对，拍板后才交宿主写盘
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from finshin_sdk.domain.config import ConfigRef
from skin.theme import NOTICE_DIALOG, SETTINGS_DIALOG, ButtonSize, ButtonStyle
from system.profile_env import inject_owner
from system.shell import open_directory
from utils.config import FieldSchema
from utils.config_state import SourceConfigView

from .._primitives import ButtonBar, ButtonSpec, set_margins
from ._file import FileEditorDialog, FilePreviewDialog, FileResolveDialog
from ._notice import NoticeDialog


class ConfigFileRow(QWidget):
    """文件型配置项入口行"""

    def __init__(
        self,
        field: FieldSchema,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._field = field
        self._view: SourceConfigView | None = None
        self._item: ConfigRef | None = None

        layout = QVBoxLayout(self)
        set_margins(layout, SETTINGS_DIALOG.margin)
        layout.setSpacing(SETTINGS_DIALOG.desc_spacing)

        title_label = QLabel(field.label)
        title_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        button_bar = ButtonBar(
            (
                ButtonSpec(
                    SETTINGS_DIALOG.file_preview_text,
                    ButtonStyle.PRIMARY,
                    size=ButtonSize.SMALL,
                    on_click=self._on_preview_clicked,
                ),
                ButtonSpec(
                    SETTINGS_DIALOG.file_edit_text,
                    ButtonStyle.PRIMARY,
                    size=ButtonSize.SMALL,
                    on_click=self._on_edit_clicked,
                ),
                ButtonSpec(
                    SETTINGS_DIALOG.file_open_file_text,
                    ButtonStyle.PRIMARY,
                    size=ButtonSize.SMALL,
                    on_click=self._on_open_file_clicked,
                ),
            ),
            self,
            align_left=True,
            spacing=SETTINGS_DIALOG.desc_spacing,
        )
        layout.addWidget(title_label)
        layout.addWidget(button_bar)

    def bind(self, view: SourceConfigView, item: ConfigRef) -> None:
        """绑定来源视图与文件型配置项"""
        self._view = view
        self._item = item

    def _applied(self) -> str:
        if self._view is None or self._item is None:
            return ""
        applied = self._view.read_applied(self._item)
        if applied is not None:
            return applied
        target = self._view.text_path(self._item)
        if target is not None and target.is_file():
            return self._view.read_text(self._item)
        return self._view.template_text(self._item)

    def _on_preview_clicked(self) -> None:
        """弹窗渲染注入主人后的正文"""
        if self._view is None or self._item is None:
            return
        text = inject_owner(self._applied(), self._view.owner_id)
        FilePreviewDialog(text, self._view, self._item, parent=self.window()).exec()

    def _on_edit_clicked(self) -> None:
        """编辑正文后先比对，内容变了才开拍板窗"""
        if self._view is None or self._item is None:
            return
        applied = self._applied()
        edited = FileEditorDialog.edit(
            applied, applied, self._view, self._item, parent=self.window()
        )
        if edited is None:
            return
        if edited == applied:
            NoticeDialog.notify(SETTINGS_DIALOG.file_no_change, parent=self.window())
            return
        FileResolveDialog.resolve(
            applied,
            edited,
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_edited,
            parent=self.window(),
            view=self._view,
            item=self._item,
        )

    def _on_open_file_clicked(self) -> None:
        """打开文件目录，确认后按盘上正文进拍板窗"""
        if self._view is None or self._item is None:
            return
        target = self._view.text_path(self._item)
        if target is None:
            NoticeDialog.notify(
                SETTINGS_DIALOG.file_read_fail.format(label=self._field.label),
                parent=self.window(),
            )
            return
        try:
            # 无模板又没落过盘的项启动时不会建目录，打开前先补齐
            target.parent.mkdir(parents=True, exist_ok=True)
            target.touch(exist_ok=True)
        except OSError:
            NoticeDialog.notify(
                SETTINGS_DIALOG.file_read_fail.format(label=self._field.label),
                parent=self.window(),
            )
            return
        try:
            open_directory(target.parent)
        except OSError:
            NoticeDialog.notify(
                SETTINGS_DIALOG.file_open_dir_fail.format(label=self._field.label),
                parent=self.window(),
            )
            return
        NoticeDialog.require(
            SETTINGS_DIALOG.file_open_file_tip.format(
                label=self._field.label,
                name=target.name,
                button=NOTICE_DIALOG.ok_text,
            ),
            parent=self.window(),
            on_top=True,
            activate=False,
        )
        if not target.is_file():
            NoticeDialog.notify(
                SETTINGS_DIALOG.file_read_fail.format(label=self._field.label),
                parent=self.window(),
            )
            return
        disk = self._view.read_text(self._item)
        applied = self._applied()
        if disk == applied:
            NoticeDialog.notify(SETTINGS_DIALOG.file_resolve_same, parent=self.window())
            return
        FileResolveDialog.resolve(
            applied,
            disk,
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_file,
            parent=self.window(),
            view=self._view,
            item=self._item,
        )
