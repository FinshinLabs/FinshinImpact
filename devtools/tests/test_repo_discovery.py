"""挂载子仓发现的同源用例

- 闸门与仓形状检查拿到同一组仓
- 旧壳与接口包不进插件或适配器族
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import gates
import scan_targets
from _style_checks import _s15_repo_shape as shape_mod
from _style_checks._doc_carriers import iter_md
from subrepos import discover_subrepos

_DECL = """
[project]
name = "{name}"

[tool.setuptools]
package-dir = {{ "{pkg}" = "src" }}
"""


class TestSharedDiscovery(unittest.TestCase):
    """闸门与仓形状共用发现，文档载体按发现取"""

    def setUp(self) -> None:
        """铺一棵假仓根"""
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = Path(holder.name)
        self._repo(
            "finshin/adapter/tg",
            "finshin-adapter-tg",
            "finshin_adapter_tg",
            with_md=True,
        )
        self._repo(
            "finshin/bundled/demo",
            "finshin-bundled-demo",
            "finshin_bundled_demo",
            with_md=True,
        )
        self._repo("finshin/sdk", "finshin-sdk", "finshin_sdk", with_md=True)
        old = self.root / "finshin" / "plugin" / "old"
        (old / "src").mkdir(parents=True)
        (old / "src" / "plugin.py").write_text('"""旧壳"""\n', encoding="utf-8")
        (old / "README.md").write_text("旧壳\n", encoding="utf-8")
        (old / "CHANGELOG.md").write_text("旧壳\n", encoding="utf-8")

    def _repo(self, rel: str, name: str, pkg: str, *, with_md: bool) -> None:
        """落一只带改名声明与入口文件的子仓"""
        base = self.root / rel
        (base / "src").mkdir(parents=True)
        (base / "src" / "entry.py").write_text('"""入口"""\n', encoding="utf-8")
        (base / "pyproject.toml").write_text(
            _DECL.format(name=name, pkg=pkg), encoding="utf-8"
        )
        if with_md:
            (base / "README.md").write_text("载体\n", encoding="utf-8")
            (base / "CHANGELOG.md").write_text("载体\n", encoding="utf-8")

    def test_gates_and_shared_module_agree(self) -> None:
        """闸门目标与共享发现同源"""
        found = discover_subrepos(self.root)
        self.assertIs(gates.source_targets, scan_targets.source_targets)
        self.assertEqual(
            scan_targets.source_targets(self.root),
            (
                "src",
                "packaging",
                "devtools",
                *(d for sub in found for d in sub.sources),
            ),
        )
        self.assertEqual(
            gates._pytest_targets(self.root),
            ("devtools/tests", *(sub.tests for sub in found if sub.tests)),
        )

    def test_doc_carriers_follow_subrepo_discovery(self) -> None:
        """发现到的子仓文档全部在列，无改名声明的旧壳不在列"""
        names = {
            path.relative_to(self.root).as_posix()
            for path in iter_md(self.root, "CHANGELOG.md")
        }
        for sub in discover_subrepos(self.root):
            self.assertIn(f"{sub.rel}/README.md", names)
            self.assertIn(f"{sub.rel}/CHANGELOG.md", names)
        self.assertNotIn("finshin/plugin/old/README.md", names)
        self.assertNotIn("finshin/plugin/old/CHANGELOG.md", names)

    def test_old_shell_and_sdk_stay_out_of_families(self) -> None:
        """旧壳无改名声明不发现，接口包不归插件或适配器族"""
        rels = {sub.rel for sub in discover_subrepos(self.root)}
        self.assertNotIn("finshin/plugin/old", rels)
        self.assertIsNone(shape_mod._KIND_ROOTS.get(shape_mod._kind_of("finshin/sdk")))
        self.assertIs(
            shape_mod._KIND_ROOTS.get(shape_mod._kind_of("finshin/bundled/demo")),
            shape_mod._PLUGIN_ROOT,
        )
        self.assertIs(
            shape_mod._KIND_ROOTS.get(shape_mod._kind_of("finshin/adapter/tg")),
            shape_mod._ADAPTER_ROOT,
        )
