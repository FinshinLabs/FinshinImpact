"""共用版本窗的选版、只读边界与关窗回收"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication,
    QLabel,
    QListWidget,
    QPushButton,
    QTextBrowser,
    QWidget,
)

from services.catalog import ReleaseRow
from services.env_setup.platform_state import VersionEntry, VersionState
from services.release_feed import ReleaseNote
from skin.messages import PlatformMessage
from skin.theme import RELEASE_NOTES_DIALOG
from ui._primitives import PaneEntry, ReleasePanes, VersionsDialog


class VersionsDialogTest(unittest.TestCase):
    """两端使用同一份双栏与底栏"""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.parent = QWidget()
        self.addCleanup(self.parent.deleteLater)

    def test_read_only(self) -> None:
        """只读窗保留焦点行、链接和唯一的确定按钮"""
        dialog = VersionsDialog(self.parent, "版本")
        dialog.show_entries((PaneEntry("v2", "新版"), PaneEntry("v1", "旧版")), 1)
        self.assertEqual(dialog.findChild(ReleasePanes).current_row(), 1)
        view = dialog.findChild(QTextBrowser)
        self.assertEqual(view.toPlainText(), "旧版")
        self.assertTrue(view.openExternalLinks())
        self.assertEqual(
            [button.text() for button in dialog.findChildren(QPushButton)],
            [RELEASE_NOTES_DIALOG.ok_text],
        )

    def test_empty(self) -> None:
        """空表没有可执行的安装"""
        install = Mock()
        dialog = VersionsDialog(self.parent, "版本", on_install=install)
        dialog.show_entries(())
        self.assertEqual(dialog.findChild(ReleasePanes).current_row(), -1)
        self.assertFalse(dialog._install.isEnabled())
        dialog._install.click()
        install.assert_not_called()

    def test_selection(self) -> None:
        """首行和键盘切换同步正文、版号与原因，回车不安装"""
        install = Mock()
        dialog = VersionsDialog(self.parent, "版本", on_install=install)
        dialog.show_entries(
            (
                PaneEntry("当前", "甲", True),
                PaneEntry("旧版", "乙\n\n" * 200),
                PaneEntry("冲突", "丙", True),
            ),
            actions=(("2.0", "当前使用"), ("1.9", ""), ("1.8", "接口包不匹配")),
        )
        dialog.show()
        listing = dialog.findChild(QListWidget)
        view = dialog.findChild(QTextBrowser)
        button = dialog._install
        self.assertFalse(button.isEnabled())
        self.assertEqual(dialog._hint.text(), "当前使用")
        QTest.keyClick(listing, Qt.Key.Key_Down)
        self.assertTrue(button.isEnabled())
        self.assertFalse(button.autoDefault())
        self.assertEqual(button.text(), "安装 1.9")
        view.verticalScrollBar().setValue(view.verticalScrollBar().maximum())
        self.assertTrue(button.isVisible())
        QTest.keyClick(listing, Qt.Key.Key_Return)
        install.assert_not_called()
        QTest.keyClick(listing, Qt.Key.Key_Down)
        self.assertEqual(view.toPlainText(), "丙")
        self.assertEqual(dialog._hint.text(), "接口包不匹配")
        self.assertFalse(button.isEnabled())
        QTest.keyClick(listing, Qt.Key.Key_Up)
        button.click()
        button.click()
        install.assert_called_once_with(1)

    def _guide(
        self, platform: str, notes: tuple[ReleaseNote, ...] | None
    ) -> tuple[VersionsDialog, Mock, Mock, ReleaseRow]:
        """用真实信号送入正文，截住模态循环与实际安装"""
        from ui._guide import _versions_dialog as guide

        newest = ReleaseRow("sample", "2.0", "https://example.org/sample", "")
        older = ReleaseRow("sample", "1.9", "", "")
        row = Mock(platform=platform, release=newest)
        entries = (
            VersionEntry(newest, VersionState.CURRENT, "当前使用"),
            VersionEntry(older, VersionState.LOCAL, ""),
        )
        task = guide.VersionsTask(newest.url)
        done = Mock()
        flow = self.enterContext(patch.object(guide, "install_flow"))

        def execute(window: VersionsDialog) -> int:
            self.assertIn(
                PlatformMessage.WAIT_VERSIONS,
                [label.text() for label in window.findChildren(QLabel)],
            )
            task.reported.emit(notes, "离线")
            QApplication.processEvents()
            task.finished.emit()
            return 0

        with (
            patch.object(guide, "VersionsTask", return_value=task),
            patch.object(task, "start"),
            patch.object(guide, "version_cells", return_value=(("读数",), "")),
            patch.object(guide, "version_entries", return_value=entries),
            patch.object(VersionsDialog, "exec", execute),
            patch.object(VersionsDialog, "deleteLater"),
        ):
            guide.open_versions(self.parent, row, [row], done)
        return self.parent.findChildren(VersionsDialog)[0], flow, done, older

    def test_sdk(self) -> None:
        """接口包不显示安装按钮或取件来路"""
        dialog, _, _, _ = self._guide("", ())
        listing = dialog.findChild(QListWidget)
        self.assertIn(PlatformMessage.VERSION_CURRENT, listing.item(0).text())
        self.assertEqual(listing.item(1).text(), "1.9")
        self.assertEqual(len(dialog.findChildren(QPushButton)), 1)

    def test_failure(self) -> None:
        """整次失败只报原因，不能装"""
        dialog, _, _, _ = self._guide("sample", None)
        self.assertIn("离线", [label.text() for label in dialog.findChildren(QLabel)])
        self.assertIsNone(dialog.findChild(ReleasePanes))
        self.assertFalse(dialog._install.isEnabled())

    def test_plugin(self) -> None:
        """只按目录选原件，缺单篇时仍能读其他版和安装"""
        dialog, flow, done, older = self._guide(
            "sample", (ReleaseNote("v1.9", "旧版说明"),)
        )
        view = dialog.findChild(QTextBrowser)
        self.assertEqual(view.toPlainText(), PlatformMessage.MISSING_NOTES)
        dialog.findChild(ReleasePanes).set_current_row(1)
        self.assertEqual(view.toPlainText(), "旧版说明")
        dialog._install.click()
        self.assertIs(flow.call_args.args[1][0], older)
        done.assert_not_called()
        flow.call_args.args[0]()
        done.assert_called_once_with()

    def test_escape_discards_queued_result(self) -> None:
        """Esc 后排队中和迟到的结果都不再刷新，线程结束才释放"""
        from ui._guide import _tasks
        from ui._guide import _versions_dialog as guide

        row = Mock(platform="sample")
        task = guide.VersionsTask("")
        self.addCleanup(task.finished.emit)

        def execute(window: VersionsDialog) -> int:
            window.show()
            task.reported.emit((), "")
            QTest.keyClick(window, Qt.Key.Key_Escape)
            self.assertFalse(window.isVisible())
            return 0

        with (
            patch.object(guide, "VersionsTask", return_value=task),
            patch.object(task, "start"),
            patch.object(guide, "version_cells", return_value=(("读数",), "")),
            patch.object(guide, "version_entries") as entries,
            patch.object(VersionsDialog, "exec", execute),
        ):
            guide.open_versions(self.parent, row, [row], Mock())
            task.reported.emit((), "")
            QApplication.processEvents()
            entries.assert_not_called()
            self.assertIn(task, _tasks._RUNNING)
            task.finished.emit()
            self.assertNotIn(task, _tasks._RUNNING)
