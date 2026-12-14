"""共用版本窗

- 左列选版，右栏读正文，底栏不随正文滚动
- 只有交入安装回调时才建安装按钮
"""

from collections.abc import Callable, Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QListWidget, QVBoxLayout, QWidget

from skin.messages import DialogMessage, PlatformMessage
from skin.qss import build_release_notes_dialog_qss
from skin.theme import RELEASE_NOTES_DIALOG, ButtonStyle

from ._dialog import BaseDialog
from ._factory import make_button
from ._layout import set_margins
from ._release_panes import PaneEntry, ReleasePanes


class VersionsDialog(BaseDialog):
    """版本清单与发布说明弹窗"""

    def __init__(
        self,
        parent: QWidget | None,
        title: str,
        *,
        summary: str = "",
        waiting: str = "",
        on_install: Callable[[int], None] | None = None,
    ) -> None:
        super().__init__(parent=parent, title=title)
        self.setStyleSheet(build_release_notes_dialog_qss())
        self.setFixedSize(RELEASE_NOTES_DIALOG.width, RELEASE_NOTES_DIALOG.height)
        self._layout = QVBoxLayout(self)
        set_margins(self._layout, RELEASE_NOTES_DIALOG.pad)
        self._layout.setSpacing(RELEASE_NOTES_DIALOG.spacing)
        if summary:
            self._layout.addWidget(QLabel(summary, self))
        self._message = QLabel(self)
        self._message.setTextFormat(Qt.TextFormat.PlainText)
        self._message.setWordWrap(True)
        self._layout.addWidget(self._message, 1)
        self._foot = QWidget(self)
        self._layout.addWidget(self._foot)
        bar = QHBoxLayout(self._foot)
        bar.setContentsMargins(0, 0, 0, 0)
        self._on_install = on_install
        if on_install is None:
            ok = make_button(
                RELEASE_NOTES_DIALOG.ok_text,
                ButtonStyle.PRIMARY,
                default=True,
                on_click=self.accept,
            )
            bar.addWidget(ok, alignment=Qt.AlignmentFlag.AlignCenter)
        else:
            self._hint = QLabel(self)
            self._hint.setTextFormat(Qt.TextFormat.PlainText)
            self._hint.setWordWrap(True)
            bar.addWidget(self._hint, 1)
            close = make_button(
                DialogMessage.BTN_CLOSE, ButtonStyle.OUTLINE, on_click=self.reject
            )
            close.setAutoDefault(False)
            bar.addWidget(close)
            self._install = make_button(
                PlatformMessage.BTN_CANNOT_INSTALL,
                ButtonStyle.PRIMARY,
                on_click=self._install_current,
            )
            self._install.setAutoDefault(False)
            self._install.setEnabled(False)
            bar.addWidget(self._install)
        self._message.setText(waiting)
        self._foot.setVisible(not waiting)

    def show_failure(self, reason: str) -> None:
        """等待结束但没有清单，只显示原因并允许关窗"""
        self._message.setText(reason)
        self._foot.show()

    def show_entries(
        self,
        entries: Sequence[PaneEntry],
        initial: int = 0,
        *,
        actions: Sequence[tuple[str, str]] = (),
    ) -> None:
        """用双栏替下等待行，安装场景按清单顺序交入版号和挡装原因"""
        self._message.hide()
        self._panes = ReleasePanes(entries, self)
        self._layout.insertWidget(self._layout.indexOf(self._foot), self._panes, 1)
        self._panes.set_current_row(initial)
        self._foot.show()
        listing = self._panes.findChild(QListWidget)
        if listing is not None:
            listing.setFocus()
        if self._on_install is not None:
            self._entries = entries
            self._actions = actions
            self._panes.current_changed.connect(self._select)
            self._select(self._panes.current_row())

    def _select(self, index: int) -> None:
        """灰行仍能读正文，安装按钮跟着同一行的灰态走"""
        if not 0 <= index < len(self._actions):
            self._hint.clear()
            self._install.setText(PlatformMessage.BTN_CANNOT_INSTALL)
            self._install.setEnabled(False)
            return
        version, reason = self._actions[index]
        self._hint.setText(reason or version)
        self._install.setText(PlatformMessage.BTN_INSTALL_THIS.format(version=version))
        self._install.setEnabled(not self._entries[index].dimmed)

    def _install_current(self) -> None:
        """安装期间防止重复请求"""
        if self._on_install is not None and self._install.isEnabled():
            self.setEnabled(False)
            self._on_install(self._panes.current_row())
