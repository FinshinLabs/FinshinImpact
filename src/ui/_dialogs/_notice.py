"""通用提示弹窗

- 一行正文配一颗确认按钮
- 正文一律左对齐，超宽先按分隔符、再按字符折行，不出横向滚动条
- 正文超过窗高上限即在窗内滚动
- must_confirm 为真时只认确认，标题栏关闭、Esc 与 Alt+F4 都不放行
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QStyle, QVBoxLayout, QWidget

from skin.qss import build_notice_dialog_qss
from skin.theme import NOTICE_DIALOG, ButtonStyle

from .._primitives import (
    BaseDialog,
    ClosePolicy,
    make_button,
    make_scroller,
    set_margins,
)

# 滚动区最少留这么高，防止扣掉窗头与按钮后挤成一条缝
_MIN_SCROLL_HEIGHT = 48

# 一长串无间隔字符的还手位：优先在这些分隔符后折行，保住整段名字
_BREAK_AFTER = frozenset("/\\-_.:?&=")

# 连分隔符都没有的超长串每这么多字符插一个零宽空格，保证折行而不是被裁掉
_BREAK_EVERY = 24


class NoticeDialog(BaseDialog):
    """统一通知弹窗

    - critical 为真时改标题与按钮文案
    - 标题缺省按 critical 取通用提示或致命错误，调用点可覆盖
    """

    RESULT_WINDOW = True

    def __init__(
        self,
        text: str,
        critical: bool = False,
        parent: QWidget | None = None,
        *,
        title: str | None = None,
        must_confirm: bool = False,
    ) -> None:
        super().__init__(
            parent=parent,
            title=title
            or (NOTICE_DIALOG.fatal_title if critical else NOTICE_DIALOG.title),
            close_policy=ClosePolicy.LOCK if must_confirm else ClosePolicy.FREE,
            close_button=not must_confirm,
        )
        self.setStyleSheet(build_notice_dialog_qss())

        layout = QVBoxLayout(self)
        set_margins(layout, NOTICE_DIALOG.pad)
        layout.setSpacing(NOTICE_DIALOG.spacing)
        if critical:
            head = QLabel(NOTICE_DIALOG.fatal_head)
            head.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(head)

        content_width = NOTICE_DIALOG.width - 2 * NOTICE_DIALOG.pad
        body = self._body_label(text, content_width)
        content_index = layout.count()
        layout.addWidget(body)
        layout.addStretch()
        btn = make_button(
            NOTICE_DIALOG.fatal_ok if critical else NOTICE_DIALOG.ok_text,
            ButtonStyle.PRIMARY,
            default=True,
        )
        btn.clicked.connect(self.accept)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setFixedWidth(NOTICE_DIALOG.width)
        height = max(NOTICE_DIALOG.height, layout.sizeHint().height())
        if height > NOTICE_DIALOG.max_height:
            height = self._capped_height(
                layout, content_index, text, body.height(), height
            )
        self.setFixedHeight(height)

    @staticmethod
    def _body_label(text: str, width: int) -> QLabel:
        """把正文摆成一块定宽标签

        - 左对齐、按给定宽度折行，量出的高度再锁死
        - 超长无间隔串先插零宽空格，QLabel 不会替它折行
        """
        label = QLabel(_wrappable(text))
        label.setWordWrap(True)
        label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        label.setFixedWidth(width)
        label.setFixedHeight(label.sizeHint().height())
        return label

    def _capped_height(
        self,
        layout: QVBoxLayout,
        content_index: int,
        text: str,
        body_height: int,
        natural: int,
    ) -> int:
        """正文超上限时换进滚动区，返回封顶后的窗高

        - 内容按滚动条让出的宽度重排，横向不出滚动条
        """
        item = layout.takeAt(content_index)
        body = item.widget() if item is not None else None
        if body is not None:
            body.hide()
            body.deleteLater()
        bar = self.style().pixelMetric(QStyle.PixelMetric.PM_ScrollBarExtent)
        inner = self._body_label(
            text, NOTICE_DIALOG.width - 2 * NOTICE_DIALOG.pad - bar
        )
        scroller = make_scroller(inner)
        scroller.setFrameShape(QFrame.Shape.NoFrame)
        scroller.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        chrome = natural - body_height
        available = max(NOTICE_DIALOG.max_height - chrome, _MIN_SCROLL_HEIGHT)
        scroller.setFixedHeight(available)
        layout.insertWidget(content_index, scroller)
        return chrome + available

    @staticmethod
    def notify(
        text: str,
        parent: QWidget | None = None,
        *,
        title: str | None = None,
    ) -> None:
        """模态展示一行提示"""
        NoticeDialog(text, parent=parent, title=title).exec()

    @staticmethod
    def require(
        text: str,
        parent: QWidget | None = None,
        *,
        title: str | None = None,
        on_top: bool = False,
        activate: bool = True,
    ) -> None:
        """模态展示多行提示，只认确认按钮"""
        NoticeDialog(
            text,
            parent=parent,
            title=title,
            must_confirm=True,
        ).present(on_top=on_top, activate=activate)


def _wrappable(text: str) -> str:
    """给超长无间隔串插零宽空格，让 QLabel 能按字符折行

    - 分隔符后立刻给折行位，路径与链接优先按段断开
    - 连分隔符都没有的串按固定字数兜底断开，免得整串被裁
    """
    lines: list[str] = []
    for line in text.split("\n"):
        chars: list[str] = []
        run = 0
        for char in line:
            chars.append(char)
            if char.isspace():
                run = 0
                continue
            if char in _BREAK_AFTER:
                chars.append("\u200b")
                run = 0
                continue
            run += 1
            if run >= _BREAK_EVERY:
                chars.append("\u200b")
                run = 0
        lines.append("".join(chars))
    return "\n".join(lines)
