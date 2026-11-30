"""通知弹窗排版与高度上限

- 正文一律左对齐，超长无间隔串也折行
- 短正文不滚动，超过窗高上限换进滚动区且窗高不超上限
"""

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import QApplication, QLabel, QScrollArea  # noqa: E402

from system.profile_env import set_profile  # noqa: E402

set_profile("tg.000000")

from skin.messages._dialog import DialogMessage  # noqa: E402
from skin.theme import NOTICE_DIALOG  # noqa: E402
from ui._dialogs._notice import NoticeDialog  # noqa: E402


class NoticeDialogLayoutTest(unittest.TestCase):
    """正文排版与滚动兜底"""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def _dialog(self, text: str) -> NoticeDialog:
        dialog = NoticeDialog(text)
        self.addCleanup(dialog.deleteLater)
        return dialog

    def _body(self, dialog: NoticeDialog) -> QLabel:
        return dialog.findChildren(QLabel)[0]

    def test_body_left_aligned(self) -> None:
        """多行正文逐行左对齐，不按首行居中"""
        dialog = self._dialog(
            DialogMessage.FILES_APPLIED.format(lines="甲：一\n乙：二")
        )
        self.assertEqual(self._body(dialog).alignment(), Qt.AlignmentFlag.AlignLeft)

    def test_short_text_has_no_scroller(self) -> None:
        """一两行的回执照旧撑开窗高，不套滚动区"""
        dialog = self._dialog(DialogMessage.FILE_APPLIED.format(label="人设正文"))
        self.assertIsNone(dialog.findChild(QScrollArea))
        self.assertLess(dialog.height(), NOTICE_DIALOG.max_height)

    def test_long_token_wraps_instead_of_clipping(self) -> None:
        """超长无间隔串折行，不出横向滚动条"""
        dialog = self._dialog("https://example.com/" + "a" * 240)
        body = self._body(dialog)
        self.assertIsNone(dialog.findChild(QScrollArea))
        self.assertEqual(dialog.width(), NOTICE_DIALOG.width)
        self.assertGreater(body.height(), body.fontMetrics().height())

    def test_long_text_scrolls_under_cap(self) -> None:
        """条目多到超上限时窗高封顶，正文在窗内滚动"""
        lines = "\n".join(f"项目{i}：上次生效" for i in range(60))
        dialog = self._dialog(DialogMessage.FILES_APPLIED.format(lines=lines))
        scroller = dialog.findChild(QScrollArea)
        self.assertIsNotNone(scroller)
        self.assertEqual(dialog.height(), NOTICE_DIALOG.max_height)
        self.assertEqual(
            scroller.verticalScrollBarPolicy(), Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

    def test_wrappable_keeps_path_segment_whole(self) -> None:
        """路径在分隔符后给折行位，段名本身不被逐字掰断"""
        from ui._dialogs._notice import _wrappable

        wrapped = _wrappable("C:\\Tools\\FinshinImpact\\config")
        self.assertIn("\\\u200b", wrapped)
        self.assertIn("FinshinImpact", wrapped)

    def test_wrappable_breaks_monster_run(self) -> None:
        """连分隔符都没有的超长串仍会兜底断开"""
        from ui._dialogs._notice import _wrappable

        self.assertIn("\u200b", _wrappable("a" * 60))


if __name__ == "__main__":
    unittest.main(verbosity=2)
