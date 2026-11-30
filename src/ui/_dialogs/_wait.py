"""忙碌等待弹窗

- 模态期间界面不僵死
- 后台结果到达后停圈显示，用户确认才关闭
- 可取消模式下结果到达即自动关窗
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from skin.qss import build_wait_dialog_qss
from skin.theme import GLOBAL, WAIT_DIALOG, ButtonStyle, ObjectName

from .._lifecycle import Ticker
from .._primitives import (
    BaseDialog,
    ClosePolicy,
    make_button,
    set_margins,
)


class WaitDialog(BaseDialog):
    """等待与结果确认弹窗"""

    def __init__(
        self, text: str, parent: QWidget | None = None, cancelable: bool = False
    ) -> None:
        super().__init__(
            parent=parent,
            title=WAIT_DIALOG.title,
            close_policy=ClosePolicy.LOCK,
            close_button=False,
        )
        self._cancelable = cancelable
        self._done = False
        self._idx = 0
        self._frames = WAIT_DIALOG.spinner_frames
        self.setStyleSheet(build_wait_dialog_qss())
        self.setFixedSize(WAIT_DIALOG.width, WAIT_DIALOG.height)
        layout = QVBoxLayout(self)
        set_margins(layout, WAIT_DIALOG.pad)
        layout.addStretch()
        row = QHBoxLayout()
        row.setSpacing(GLOBAL.radius)
        self._spinner = QLabel(self._frames[0])
        self._spinner.setObjectName(ObjectName.WAIT_SPINNER)
        self._label = QLabel(text)
        self._label.setWordWrap(True)
        row.addStretch()
        row.addWidget(self._spinner)
        row.addWidget(self._label)
        row.addStretch()
        layout.addLayout(row)
        layout.addStretch()
        self._btn = make_button(
            WAIT_DIALOG.cancel_text if cancelable else WAIT_DIALOG.ok_text,
            ButtonStyle.PRIMARY,
        )

        # 可取消版进行中即亮按钮，一键语义随结果翻转
        if cancelable:
            self._btn.clicked.connect(self._cancel)
        else:
            self._btn.clicked.connect(self.accept)
            self._btn.hide()
        layout.addWidget(self._btn, alignment=Qt.AlignmentFlag.AlignCenter)

        self._tick = Ticker(self, WAIT_DIALOG.tick_ms, self._advance)
        self._tick.start()

    def _advance(self) -> None:
        """播放下一帧"""
        self._idx = (self._idx + 1) % len(self._frames)
        self._spinner.setText(self._frames[self._idx])

    def finish(self, text: str, passed: bool = True) -> None:
        """结束等待

        - 停止动画并换成结果文案
        - 可取消模式结果到达自动关窗，免二次确认
        - 重复调用只认首次
        """
        if self._done:
            return
        self._done = True
        self._tick.stop()
        self._spinner.setText(WAIT_DIALOG.ok_mark if passed else WAIT_DIALOG.fail_mark)
        self._label.setText(text)

        # 两行内用默认高，多出的行数按行高撑开防截断
        extra = max(0, text.count("\n") - 1) * WAIT_DIALOG.line_height
        self.setFixedSize(WAIT_DIALOG.width, WAIT_DIALOG.height + extra)
        self.set_close_policy(ClosePolicy.FREE)

        if self._cancelable:
            # 结果即终态：收窗交给上层通知弹窗承载全文
            self.accept()
            return

        self._btn.show()

    def _cancel(self) -> None:
        """取消按钮结束等待并关闭"""
        self.set_close_policy(ClosePolicy.FREE)
        self.reject()
