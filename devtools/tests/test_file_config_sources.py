"""文件型配置来源覆盖

- AI 对话段与 tg 代理段的演示文件项走同一套模板对账
- 合成来源两个模板字段按声明顺序入队，一次只开一只窗
"""

import os
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from PySide6.QtWidgets import QApplication, QWidget  # noqa: E402

from finshin_sdk.contracts import FieldSpec, SectionSpec  # noqa: E402
from finshin_sdk.domain.config import ConfigRef  # noqa: E402
from system.profile_env import set_profile  # noqa: E402

set_profile("tg.000000")

from bundled.ai._config import (  # noqa: E402
    CONFIG_SOURCE,
    PluginSections,
)
from ui._windows import _file_reviews as reviews  # noqa: E402
from utils.config import (  # noqa: E402
    SourceEntry,
    SourceKind,
    _assemble,
    current_plan,
    source_identity,
)
from utils.config._schema import build_schema  # noqa: E402
from utils.config_state import SourceConfigView, _ConfigManager  # noqa: E402


def _file_field(section: str, key: str, label: str, template: str) -> FieldSpec:
    return FieldSpec(
        section=section,
        key=key,
        value_type=str,
        default="",
        label=label,
        desc="",
        template=template,
    )


def _ai_entry(root: Path) -> SourceEntry:
    """AI 对话段：原有文件项加一只演示项"""
    demo = _file_field(PluginSections.CHAT, "demo_test", "演示正文", "demo.md")
    sections = tuple(
        SectionSpec(tab.section, tab.title, tab.fields + (demo,))
        if tab.section == PluginSections.CHAT
        else tab
        for tab in CONFIG_SOURCE.sections
    )
    return SourceEntry(
        SourceKind.PLUGIN, "ai", "AI 设置", sections, template_root=root / "ai"
    )


def _tg_entry(root: Path) -> SourceEntry:
    """tg 代理段：演示文件项"""
    field = _file_field("proxy", "demo", "代理演示", "proxy.md")
    return SourceEntry(
        SourceKind.ADAPTER,
        "tg",
        "TG 设置",
        (SectionSpec("proxy", "代理", (field,)),),
        template_root=root / "tg",
    )


def _synthetic_entry(root: Path) -> SourceEntry:
    """合成来源：一段两只模板字段"""
    fields = (
        _file_field("one", "first", "第一份", "first.md"),
        _file_field("one", "second", "第二份", "second.md"),
    )
    return SourceEntry(
        SourceKind.PLUGIN,
        "demo",
        "合成来源",
        (SectionSpec("one", "一段", fields),),
        template_root=root / "demo",
    )


class FileConfigSourcesTest(unittest.TestCase):
    """多来源文件项对账与排队"""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        stage = tempfile.TemporaryDirectory(prefix="finshin-files-")
        self.addCleanup(stage.cleanup)
        self.root = Path(stage.name)
        self.entries = (
            _ai_entry(self.root),
            _tg_entry(self.root),
            _synthetic_entry(self.root),
        )
        self.manager = _ConfigManager()
        self.manager._schema = build_schema(_assemble(self.entries))
        self.manager._schema_plan = current_plan()
        self.manager.load({})
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(
            patch("utils.config._files.CONFIG_DIR", self.root / "config")
        )
        from bot._managers import _initialization

        self.initialization = _initialization
        self.stack.enter_context(
            patch.object(_initialization, "config_view", side_effect=self._view)
        )
        self.stack.enter_context(
            patch.object(reviews, "config_view", side_effect=self._view)
        )
        self.initializer = _initialization.InitializationManager(lambda: self.entries)

    def _view(self, source: str, template_root: Path | None = None) -> SourceConfigView:
        return SourceConfigView(self.manager, source, template_root)

    @staticmethod
    def _template_text(key: str) -> str:
        return f"# {key} 模板\n"

    @staticmethod
    def _disk_text(key: str) -> str:
        return f"# {key} 盘上改动\n"

    def _seed(self) -> None:
        """模板铺底后改盘上正文，留下待复核的差异"""
        for entry in self.entries:
            source = source_identity(entry.kind, entry.code)
            view = self._view(source, entry.template_root)
            for tab in entry.sections:
                for field in tab.fields:
                    if not field.template:
                        continue
                    template = entry.template_root / field.template
                    template.parent.mkdir(parents=True, exist_ok=True)
                    template.write_text(
                        self._template_text(field.key), encoding="utf-8"
                    )
                    item = ConfigRef(tab.section, field.key)
                    self.assertTrue(view.ensure_text(item))
                    target = view.text_path(item)
                    self.assertIsNotNone(target)
                    target.write_text(self._disk_text(field.key), encoding="utf-8")

    def _declared_order(self) -> list[tuple[str, str, str]]:
        """按来源、页签、字段枚举全部文件项"""
        order: list[tuple[str, str, str]] = []
        for entry in self.entries:
            source = source_identity(entry.kind, entry.code)
            for tab in entry.sections:
                for field in tab.fields:
                    if field.template:
                        order.append((str(source), tab.section, field.key))
        return order

    def test_ai_and_tg_items_review_in_declaration_order(self) -> None:
        """三处来源全部收进复核，顺序按来源、页签、字段"""
        self._seed()

        updates, reviews_found = self.initializer.scan_file_configs()

        self.assertEqual(updates, ())
        got = [
            (str(review.source), review.item.section, review.item.key)
            for review in reviews_found
        ]
        self.assertEqual(got, self._declared_order())
        for review in reviews_found:
            self.assertEqual(review.old, self._template_text(review.item.key))
            self.assertEqual(review.new, self._disk_text(review.item.key))

    def test_reviews_queue_one_dialog_at_a_time(self) -> None:
        """五只复核按扫描顺序串行开窗"""
        self._seed()
        _, reviews_found = self.initializer.scan_file_configs()
        parent = QWidget()
        self.addCleanup(parent.deleteLater)
        queue = reviews.FileReviewQueue(parent)
        opened: list[tuple[str, str, str]] = []
        focus: list[tuple[object, object]] = []
        pending = list(reviews_found)

        def feed(review: object) -> None:
            queue.add_content(
                review.old,
                review.new,
                review.old_label,
                review.new_label,
                review.source,
                review.item,
                review.root,
            )

        def resolve(*args: object, **kwargs: object) -> None:
            view = kwargs["view"]
            item = kwargs["item"]
            opened.append((str(view.source), item.section, item.key))
            focus.append((kwargs["on_top"], kwargs["activate"]))
            if pending:
                feed(pending.pop(0))

        with (
            patch.object(reviews.FileResolveDialog, "resolve", side_effect=resolve),
            patch.object(reviews.gui_bridge, "file_reviews_finished") as finished,
        ):
            feed(pending.pop(0))

        self.assertEqual(opened, self._declared_order())
        self.assertTrue(focus and all(flag == (True, False) for flag in focus))
        finished.emit.assert_called_once_with()


if __name__ == "__main__":
    unittest.main(verbosity=2)
