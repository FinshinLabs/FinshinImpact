"""通用提示弹窗

- 一行正文配一颗确认按钮
- must_confirm 为真时只认确认，标题栏关闭、Esc 与 Alt+F4 都不放行
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent, QFont
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from skin.qss import build_notice_dialog_qss
from skin.theme import NOTICE_DIALOG, ButtonStyle

from .._primitives import BaseDialog, make_button, set_margins


class NoticeDialog(BaseDialog):
    """统一通知弹窗

    - critical 为真时改标题与按钮文案
    - 标题缺省按 critical 取通用提示或致命错误，调用点可覆盖
    - bold 为真时正文加粗
    - on_top 为真时短暂压住随后弹出的系统窗口，到点自动退回
    """

    RESULT_WINDOW = True

    def __init__(
        self,
        text: str,
        critical: bool = False,
        parent: QWidget | None = None,
        *,
        title: str | None = None,
        bold: bool = False,
        must_confirm: bool = False,
        on_top: bool = False,
    ) -> None:
        self._must_confirm = must_confirm
        super().__init__(
            parent=parent,
            title=title
            or (NOTICE_DIALOG.fatal_title if critical else NOTICE_DIALOG.title),
        )
        if on_top:
            self.hold_on_top()
        self.setStyleSheet(build_notice_dialog_qss())
        if must_confirm:
            self.set_closable(False)

        layout = QVBoxLayout(self)
        set_margins(layout, NOTICE_DIALOG.pad)
        layout.setSpacing(NOTICE_DIALOG.spacing)
        if critical:
            head = QLabel(NOTICE_DIALOG.fatal_head)
            head.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(head)
        label = QLabel(text)
        if bold:
            font = QFont(label.font())
            font.setBold(True)
            label.setFont(font)
        label.setWordWrap(True)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(label)
        layout.addStretch()
        btn = make_button(
            NOTICE_DIALOG.fatal_ok if critical else NOTICE_DIALOG.ok_text,
            ButtonStyle.PRIMARY,
            default=True,
        )
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        # 宽度定死，高度交内容撑开：数换行会漏掉超宽自动折行的部分，裁掉末行
        self.setFixedWidth(NOTICE_DIALOG.width)
        height = max(NOTICE_DIALOG.height, layout.sizeHint().height())
        self.setFixedHeight(height)

    def reject(self) -> None:
        if self._must_confirm:
            return
        super().reject()

    def closeEvent(self, event: QCloseEvent) -> None:  # noqa: N802
        if self._must_confirm:
            event.ignore()
            return
        super().closeEvent(event)

    @staticmethod
    def notify(
        text: str,
        parent: QWidget | None = None,
        *,
        title: str | None = None,
        bold: bool = False,
    ) -> None:
        """模态展示一行提示"""
        NoticeDialog(text, parent=parent, title=title, bold=bold).exec()

    @staticmethod
    def require(
        text: str,
        parent: QWidget | None = None,
        *,
        title: str | None = None,
        bold: bool = False,
        on_top: bool = False,
    ) -> None:
        """模态展示一行提示，只认确认按钮"""
        NoticeDialog(
            text,
            parent=parent,
            title=title,
            bold=bold,
            must_confirm=True,
            on_top=on_top,
        ).exec()
