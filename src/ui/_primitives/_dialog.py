"""弹窗基类

- 统一「只锁调出它的窗」的共有窗口行为
- 需要压过系统窗口时调 hold_on_top，短暂压在最上后自动退回
- 窗每次显示打一行调试日志，引导期没有实例路径就不写
- 底排按 spec 列表装配，按钮形状仍由工厂与词表决定
"""

from collections.abc import Sequence

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QShowEvent
from PySide6.QtWidgets import QDialog, QLayout, QWidget

from system.profile_env import get_profile
from system.shell import drop_topmost

from ._buttons import ButtonBar, ButtonSpec

# 短暂置顶的默认时长：够看清提示，又不至于一直压住随后要操作的窗口
_TOPMOST_BRIEF_MS = 2000


def _log_shown(title: str, kind: str) -> None:
    """日志文件挂在实例目录下，身份码落定前无处可写"""
    if not get_profile():
        return
    from utils.logger import get_logger

    get_logger("GUI.Dialog").debug(f"窗已显示 {title}（{kind}）")


class BaseDialog(QDialog):
    """所有自定义弹窗的基类"""

    RESULT_WINDOW = False  # 契约声明：报结果的窗改 True，同场只出现一只

    def __init__(self, parent: QWidget | None = None, title: str = "") -> None:
        super().__init__(parent=parent)

        self.setWindowTitle(title)
        self.setWindowModality(Qt.WindowModality.WindowModal)
        self._topmost_ms: int | None = None
        self._topmost_timer = QTimer(self)
        self._topmost_timer.setSingleShot(True)
        self._topmost_timer.timeout.connect(self._drop_topmost)

    def showEvent(self, event: QShowEvent) -> None:  # noqa: N802
        """记下窗真正显示出来的那一刻"""
        super().showEvent(event)
        _log_shown(self.windowTitle() or "无题", type(self).__name__)
        if self._topmost_ms is not None:
            self._topmost_timer.start(self._topmost_ms)

    def hold_on_top(self, duration_ms: int = _TOPMOST_BRIEF_MS) -> None:
        """显示时压在最上，到点自动退回普通层级

        - 要在显示前调用，窗出现的那一下才压住随后弹出的系统窗口
        - 到点只摘旗，不激活、不挪位
        """
        self._topmost_ms = duration_ms
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)

    def _drop_topmost(self) -> None:
        """摘旗退回普通层级，不动显示状态与焦点"""
        armed, self._topmost_ms = self._topmost_ms, None
        if armed is None or not self.isVisible():
            return
        # 显示中改 Qt 窗口标志会把窗藏起来，模态 exec 随即按"拒绝"收场。
        # 系统层摘旗不动标志，窗不藏也不丢模态
        drop_topmost(int(self.winId()))

    def set_closable(self, closable: bool) -> None:
        """切换标题栏关闭按钮可用态

        - 置灰态无悬停与按下反馈，防用户误以为可点
        - 重设后按原位置重新显示
        """
        flags = self.windowFlags()
        flags |= Qt.WindowType.WindowCloseButtonHint
        if not closable:
            flags &= ~Qt.WindowType.WindowCloseButtonHint
        was_visible = self.isVisible()
        pos = self.pos()
        self.setWindowFlags(flags)
        if was_visible:
            self.move(pos)
            self.show()

    def install_button_bar(
        self,
        layout: QLayout,
        specs: Sequence[ButtonSpec],
        *,
        align_left: bool = False,
    ) -> ButtonBar:
        """在给定布局里装一排按钮"""
        bar = ButtonBar(specs, self, align_left=align_left)
        layout.addWidget(bar)
        return bar
