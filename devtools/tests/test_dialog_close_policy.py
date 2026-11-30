"""弹窗关闭策略

- 锁定态拦住系统关闭、Esc 与直接 reject
- 自由态三种关闭入口都能收窗
- 挂钩态只发关闭请求，不直接收窗
- 等待窗结果前锁 Esc，结果后放行且不改窗口标志
- 检测窗与等待窗的取消按钮仍能中断当轮
"""

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from PySide6.QtCore import Qt, QTimer  # noqa: E402
from PySide6.QtGui import QCloseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from system.profile_env import set_profile  # noqa: E402

set_profile("tg.000000")

from ui._dialogs._check import CheckDialog, Round  # noqa: E402
from ui._dialogs._wait import WaitDialog  # noqa: E402
from ui._primitives import BaseDialog, ClosePolicy  # noqa: E402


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

    def test_wait_finish_keeps_modal_open(self) -> None:
        """等待窗在模态显示中出结果不隐藏，仍等用户确认"""
        dialog = WaitDialog("请稍候")
        self.addCleanup(dialog.deleteLater)

        def finish() -> None:
            dialog.finish("已完成")
            QTimer.singleShot(0, dialog.accept)

        QTimer.singleShot(0, finish)
        result = dialog.exec()

        self.assertEqual(result, dialog.DialogCode.Accepted)

    def test_wait_cancel_button_still_interrupts(self) -> None:
        """可取消等待窗的按钮仍能中断，直接 reject 仍被锁定"""
        dialog = WaitDialog("请稍候", cancelable=True)
        self.addCleanup(dialog.deleteLater)
        dialog.show()
        self.app.processEvents()

        dialog.reject()
        self.assertTrue(dialog.isVisible())
        dialog._btn.click()
        self.assertFalse(dialog.isVisible())

    def test_check_cancel_button_interrupts_but_escape_does_not(self) -> None:
        """检测窗取消按钮中断当轮，Esc 与直接 reject 不绕过锁定"""
        results: list[int] = []
        dialog = CheckDialog()
        self.addCleanup(dialog.deleteLater)
        dialog.begin_round(Round.VERIFY, True, [], results.append)

        QTest.keyClick(dialog, Qt.Key.Key_Escape)
        dialog.reject()
        self.assertTrue(dialog.isVisible())
        self.assertTrue(dialog.is_running)

        dialog._btn.click()

        self.assertFalse(dialog.isVisible())
        self.assertFalse(dialog.is_running)
        self.assertEqual(results, [dialog.DialogCode.Rejected])

    def test_check_finish_allows_close(self) -> None:
        """检测窗出结果后系统关闭放行"""
        dialog = CheckDialog()
        self.addCleanup(dialog.deleteLater)
        dialog.begin_round(Round.VERIFY, False, [], lambda _result: None)
        self.assertFalse(self._close_event(dialog).isAccepted())

        dialog._finish(True)

        self.assertTrue(self._close_event(dialog).isAccepted())
        self.assertFalse(dialog.isVisible())


if __name__ == "__main__":
    unittest.main(verbosity=2)
