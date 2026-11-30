"""文件复核队列回归"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

from finshin_sdk.domain.config import ConfigRef  # noqa: E402
from system.profile_env import set_profile  # noqa: E402

set_profile("tg.000000")

from bot._main import Main  # noqa: E402
from ui._windows import _file_reviews as reviews  # noqa: E402


class FileReviewQueueTest(unittest.TestCase):
    """复核按入队顺序串行完成"""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.parent = QWidget()
        self.addCleanup(self.parent.deleteLater)
        self.queue = reviews.FileReviewQueue(self.parent)
        self.first = ConfigRef("chat", "first")
        self.second = ConfigRef("chat", "second")

    def test_content_replaces_same_template_and_runs_serially(self) -> None:
        calls: list[tuple[str, ConfigRef]] = []

        def content(*args: object, **kwargs: object) -> None:
            item = kwargs["item"]
            self.assertIsInstance(item, ConfigRef)
            calls.append(("content", item))
            self.queue.add_template("plugin.ai", item, Path("templates"))

        def template(*args: object, **kwargs: object) -> None:
            item = kwargs["item"]
            self.assertIsInstance(item, ConfigRef)
            calls.append(("template", item))
            if item == self.second:
                self.queue.add_template("plugin.ai", self.first, Path("templates"))
                self.queue.add_content(
                    "old", "new", "旧", "新", "plugin.ai", self.first, Path("templates")
                )

        with (
            patch.object(reviews.FileResolveDialog, "resolve", side_effect=content),
            patch.object(reviews.FileSyncDialog, "notify_update", side_effect=template),
            patch.object(reviews.gui_bridge, "file_reviews_finished") as finished,
        ):
            self.queue.add_template("plugin.ai", self.second, Path("templates"))

        self.assertEqual(
            calls,
            [("template", self.second), ("content", self.first)],
        )
        finished.emit.assert_called_once_with()

    def test_active_item_is_not_enqueued_twice(self) -> None:
        def duplicate(*args: object, **kwargs: object) -> None:
            self.queue.add_template("plugin.ai", self.first, None)
            self.queue.add_content(
                "old", "newer", "旧", "更新", "plugin.ai", self.first, None
            )

        with (
            patch.object(
                reviews.FileResolveDialog, "resolve", side_effect=duplicate
            ) as resolve,
            patch.object(reviews.gui_bridge, "file_reviews_finished") as finished,
        ):
            self.queue.add_content(
                "old", "new", "旧", "新", "plugin.ai", self.first, None
            )

        resolve.assert_called_once()
        finished.emit.assert_called_once_with()

    def test_startup_ready_shows_main_window(self) -> None:
        ready: list[str] = []
        main = Main.__new__(Main)
        main._on_ready = lambda: ready.append("ready")
        main._t0 = 0.0
        main.logger = MagicMock()
        window = MagicMock()

        main._startup_ready(window)

        window.show.assert_called_once_with()
        window.raise_.assert_called_once_with()
        window.activateWindow.assert_called_once_with()
        self.assertEqual(ready, ["ready"])

    def test_review_dialogs_dismiss_wait_card_first(self) -> None:
        """复核窗弹出前先收启动提示卡"""
        events: list[str] = []
        main = Main.__new__(Main)
        main._close_wait = lambda: events.append("wait")
        window = MagicMock()
        window.show_file_update.side_effect = lambda *args: events.append("update")
        window.show_file_resolve.side_effect = lambda *args: events.append("resolve")

        main._show_file_update(window, "plugin.ai", self.first, None)
        main._show_file_resolve(
            window, "old", "new", "旧", "新", "plugin.ai", self.first, None
        )

        self.assertEqual(events, ["wait", "update", "wait", "resolve"])
        window.show_file_update.assert_called_once_with("plugin.ai", self.first, None)
        window.show_file_resolve.assert_called_once_with(
            "old", "new", "旧", "新", "plugin.ai", self.first, None
        )

    def test_review_dialogs_work_without_wait_hook(self) -> None:
        """引导层没交收起回调时照常开窗"""
        main = Main.__new__(Main)
        main._close_wait = None
        window = MagicMock()

        main._show_file_update(window, "plugin.ai", self.first, None)

        window.show_file_update.assert_called_once_with("plugin.ai", self.first, None)


if __name__ == "__main__":
    unittest.main(verbosity=2)
