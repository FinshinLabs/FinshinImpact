"""文件复核队列回归"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from PySide6.QtWidgets import QApplication, QWidget

from finshin_sdk.domain.config import ConfigRef
from system.profile_env import set_profile

set_profile("tg.000000")

from ui._windows import _file_reviews as reviews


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
