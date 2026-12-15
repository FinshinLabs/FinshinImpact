"""弹窗关闭策略

- 锁定态拦住系统关闭、Esc 与直接 reject
- 自由态三种关闭入口都能收窗
- 挂钩态只发关闭请求，不直接收窗
- 等待窗结果前锁 Esc，关窗不改变窗口标志"""

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from system.profile_env import set_profile

set_profile("tg.000000")

from ui._dialogs._wait import WaitDialog
from ui._primitives import BaseDialog, ClosePolicy


class DialogClosePolicyTest(unittest.TestCase):
    """基类三种关闭策略"""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def _dialog(
        self,
        policy: ClosePolicy = ClosePolicy.FREE,
        *,
        close_button: bool = True,
    ) -> BaseDialog:
        dialog = BaseDialog(
            title="关闭策略",
            close_policy=policy,
            close_button=close_button,
        )
        self.addCleanup(dialog.deleteLater)
        dialog.show()
        self.app.processEvents()
        return dialog

    @staticmethod
    def _close_event(dialog: BaseDialog) -> QCloseEvent:
        event = QCloseEvent()
        dialog.closeEvent(event)
        return event

    def test_lock_blocks_system_close_escape_and_reject(self) -> None:
        """× 与 Alt+F4 的关闭事件、Esc、reject 都穿不过锁定态"""
        for name in ("system_close", "escape", "reject"):
            with self.subTest(name=name):
                dialog = self._dialog(ClosePolicy.LOCK)
                if name == "system_close":
                    self.assertFalse(self._close_event(dialog).isAccepted())
                elif name == "escape":
                    QTest.keyClick(dialog, Qt.Key.Key_Escape)
                else:
                    dialog.reject()
                self.assertTrue(dialog.isVisible())

    def test_free_allows_system_close_escape_and_reject(self) -> None:
        """三种关闭入口在自由态都能收窗"""
        for name in ("system_close", "escape", "reject"):
            with self.subTest(name=name):
                dialog = self._dialog()
                if name == "system_close":
                    self.assertTrue(self._close_event(dialog).isAccepted())
                elif name == "escape":
                    QTest.keyClick(dialog, Qt.Key.Key_Escape)
                else:
                    dialog.reject()
                self.assertFalse(dialog.isVisible())

    def test_hook_only_emits_close_request(self) -> None:
        """挂钩态三种入口都只发信号，窗继续显示"""
        dialog = self._dialog(ClosePolicy.HOOK)
        requested: list[bool] = []
        dialog.close_requested.connect(lambda: requested.append(True))

        self.assertFalse(self._close_event(dialog).isAccepted())
        QTest.keyClick(dialog, Qt.Key.Key_Escape)
        dialog.reject()

        self.assertEqual(requested, [True, True, True])
        self.assertTrue(dialog.isVisible())

    def test_wait_locks_escape_until_finish_without_changing_flags(self) -> None:
        """等待窗结果前按 Esc 无效，结果后放行且窗标志不变"""
        dialog = WaitDialog("请稍候")
        self.addCleanup(dialog.deleteLater)
        dialog.show()
        self.app.processEvents()
        flags = dialog.windowFlags()

        QTest.keyClick(dialog, Qt.Key.Key_Escape)
        self.assertTrue(dialog.isVisible())
        self.assertFalse(self._close_event(dialog).isAccepted())
        dialog.reject()
        self.assertTrue(dialog.isVisible())

        dialog.finish("已完成")

        self.assertTrue(dialog.isVisible())
        self.assertEqual(dialog.windowFlags(), flags)
        self.assertFalse(flags & Qt.WindowType.WindowCloseButtonHint)
        QTest.keyClick(dialog, Qt.Key.Key_Escape)
        self.assertFalse(dialog.isVisible())


if __name__ == "__main__":
    unittest.main(verbosity=2)
