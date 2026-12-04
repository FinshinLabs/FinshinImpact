"""插件加载记录读取的单元测试

- 源码仓只读项目声明与包内声明，不执行插件主体
- 两组入口点的键与值逐字对上才收
- 外部短名撞内置、接口包区间不合、档位越界都整只拒收
- 源码仓先读，已装同名进被顶掉表
- 面板与启动判定读统一清单服务
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.contracts import (
    CommandHelp,
    PluginDeclaration,
    PluginManifestDTO,
    SectionHelp,
)
from services.env_setup import deps_manifest
from system import plugin_manifest

_ENTRY_POINTS = (
    '[project.entry-points."finshin.plugins"]\n'
    'plugin = "plugin:Plugin"\n\n'
    '[project.entry-points."finshin.plugin_declarations"]\n'
    'declaration = "declaration:DECLARATION"\n'
)


def _write_repo(
    root: Path,
    kind: str,
    short: str,
    *,
    title: str = "演示",
    priority: str = "",
    deps: tuple[str, ...] = ("finshin-sdk>=0.4.0,<0.5.0",),
    project_name: str | None = None,
    entry_value: str = "plugin:Plugin",
    plugin_body: str = "",
) -> Path:
    """在临时根下造一只源码仓"""
    repo = root / "finshin" / kind / short
    code = repo / "src"
    code.mkdir(parents=True)
    name = project_name or f"finshin-{kind}-{short}"
    pins = ", ".join(f'"{pin}"' for pin in deps)
    priority_line = f", priority=PluginPriority.{priority}" if priority else ""
    priority_import = (
        "from finshin_sdk.domain import PluginPriority\n" if priority else ""
    )
    entries = _ENTRY_POINTS.replace("plugin:Plugin", entry_value)
    (repo / "pyproject.toml").write_text(
        "[project]\n"
        f'name = "{name}"\n'
        'version = "9.9.9"\n'
        f"dependencies = [{pins}]\n\n"
        f"{entries}",
        encoding="utf-8",
    )
    (code / "declaration.py").write_text(
        "from finshin_sdk.contracts import PluginDeclaration\n"
        f"{priority_import}"
        "DECLARATION = PluginDeclaration("
        f'title="{title}", summary="摘要", assets=()'
        f"{priority_line})\n",
        encoding="utf-8",
    )
    (code / "plugin.py").write_text(
        plugin_body or '"""演示插件主体"""\n', encoding="utf-8"
    )
    return repo


class TestSourceRead(unittest.TestCase):
    """源码仓读取"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        patcher = patch.object(plugin_manifest, "ROOT_DIR", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        installed = patch.object(plugin_manifest, "installed_plugins", list)
        installed.start()
        self.addCleanup(installed.stop)

    def test_manifests_from_both_roots(self) -> None:
        """随包与外部两路仓都读出，字段取自项目声明与包内声明"""
        _write_repo(self.root, "bundled", "help", title="帮助")
        _write_repo(self.root, "plugin", "extra", title="扩展")

        found = {
            manifest.name: manifest
            for manifest in plugin_manifest.load_plugin_manifests()
        }

        self.assertEqual(sorted(found), ["extra", "help"])
        help_row = found["help"]
        self.assertTrue(help_row.bundled)
        self.assertEqual(help_row.module, "finshin_bundled_help")
        self.assertEqual(help_row.entry, "finshin_bundled_help")
        self.assertEqual(help_row.distribution, "finshin-bundled-help")
        self.assertEqual(help_row.version, "9.9.9")
        self.assertEqual(help_row.deps, ("finshin-sdk>=0.4.0,<0.5.0",))
        self.assertEqual(help_row.declaration.title, "帮助")
        self.assertFalse(found["extra"].bundled)

    def test_plugin_body_not_executed(self) -> None:
        """读取只挂包壳，插件主体的导入期代码不跑"""
        _write_repo(
            self.root,
            "plugin",
            "boom",
            plugin_body='raise RuntimeError("导入期不该跑")\n',
        )

        found = plugin_manifest.load_plugin_manifests()

        self.assertEqual([manifest.name for manifest in found], ["boom"])

    def test_entry_value_literal_mismatch_refused(self) -> None:
        """入口点值不是约定记号即整只不收"""
        _write_repo(self.root, "plugin", "odd", entry_value="plugin:Other")

        self.assertEqual(plugin_manifest.load_plugin_manifests(), [])

    def test_project_kind_must_match_root(self) -> None:
        """项目名里的来源类别与所在仓根不符即拒"""
        _write_repo(
            self.root,
            "plugin",
            "moved",
            project_name="finshin-bundled-moved",
        )

        self.assertEqual(plugin_manifest.load_plugin_manifests(), [])

    def test_external_short_name_collision_refused(self) -> None:
        """外部短名撞内置短名整只拒收"""
        _write_repo(self.root, "bundled", "help")
        _write_repo(self.root, "plugin", "help")

        found = plugin_manifest.load_plugin_manifests()

        self.assertEqual([(m.name, m.bundled) for m in found], [("help", True)])

    def test_sdk_range_missing_refused(self) -> None:
        """依赖表里没有接口包整只拒收"""
        _write_repo(self.root, "plugin", "nodep", deps=("markdown==3.10.2",))

        self.assertEqual(plugin_manifest.load_plugin_manifests(), [])

    def test_sdk_range_unsatisfied_refused(self) -> None:
        """接口包区间不含当前版本整只拒收"""
        _write_repo(self.root, "plugin", "future", deps=("finshin-sdk>=0.5.0",))

        self.assertEqual(plugin_manifest.load_plugin_manifests(), [])

    def test_external_priority_must_be_normal(self) -> None:
        """外部件写非常规档即拒，随包件照收"""
        _write_repo(self.root, "plugin", "early", priority="FIRST")
        _write_repo(self.root, "bundled", "first", priority="FIRST")

        found = plugin_manifest.load_plugin_manifests()

        self.assertEqual([(m.name, m.bundled) for m in found], [("first", True)])

    def test_missing_entry_module_refused(self) -> None:
        """包内缺入口模块即整只拒"""
        repo = _write_repo(self.root, "plugin", "half")
        (repo / "src" / "plugin.py").unlink()

        self.assertEqual(plugin_manifest.load_plugin_manifests(), [])


class TestShadowing(unittest.TestCase):
    """源码仓先读，已装同名进被顶掉表"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        patcher = patch.object(plugin_manifest, "ROOT_DIR", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _installed(self) -> PluginManifestDTO:
        return PluginManifestDTO(
            name="dup",
            module="finshin_plugin_dup",
            deps=("finshin-sdk>=0.4.0,<0.5.0",),
            declaration=PluginDeclaration(title="已装", summary="", assets=()),
            distribution="finshin-plugin-dup",
            version="1.0.0",
            entry="finshin_plugin_dup",
            bundled=False,
        )

    def test_source_wins_and_installed_is_reported(self) -> None:
        """两路同名取源码仓那一行，已装那份带赢家名交出"""
        _write_repo(self.root, "plugin", "dup", title="源码")
        with patch.object(
            plugin_manifest, "installed_plugins", lambda: [self._installed()]
        ):
            found = plugin_manifest.load_plugin_manifests()
            losers = plugin_manifest.shadowed_plugins()

        self.assertEqual([m.declaration.title for m in found], ["源码"])
        self.assertEqual(
            [(m.declaration.title, winner) for m, winner in losers],
            [("已装", "dup")],
        )


class TestDepsFacade(unittest.TestCase):
    """统一清单服务"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        patcher = patch.object(plugin_manifest, "ROOT_DIR", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        installed = patch.object(plugin_manifest, "installed_plugins", list)
        installed.start()
        self.addCleanup(installed.stop)

    def test_bundled_group_first_then_pinyin(self) -> None:
        """随包成组在前，组内按显示名拼音序"""
        _write_repo(self.root, "plugin", "aardvark", title="啊")
        _write_repo(self.root, "bundled", "help", title="权限授权")
        _write_repo(self.root, "bundled", "grant", title="AI 对话")

        rows = deps_manifest.load_manifests()

        self.assertEqual([row.name for row in rows], ["grant", "help", "aardvark"])

    def test_shadowed_delegates(self) -> None:
        """被顶掉表与统一清单服务同源"""
        _write_repo(self.root, "plugin", "dup", title="源码")
        installed = PluginManifestDTO(
            name="dup",
            module="finshin_plugin_dup",
            deps=(),
            declaration=PluginDeclaration(title="已装", summary="", assets=()),
            distribution="finshin-plugin-dup",
            version="1",
            entry="finshin_plugin_dup",
            bundled=False,
        )
        with patch.object(plugin_manifest, "installed_plugins", lambda: [installed]):
            losers = deps_manifest.shadowed_manifests()

        self.assertEqual(
            [(row.declaration.title, name) for row, name in losers], [("已装", "dup")]
        )


class TestCatalogDigest(unittest.TestCase):
    """目录指纹只随身份、依赖与资源变化"""

    def _manifest(self, name: str, deps: tuple[str, ...], assets: tuple[str, ...]):
        declaration = PluginDeclaration(
            title=name,
            summary="摘要",
            assets=assets,
            help=(
                SectionHelp(
                    section="样例", commands=(CommandHelp(cmd=name, desc="演示"),)
                ),
            ),
        )
        return PluginManifestDTO(
            name=name, module=f"pkg.{name}", deps=deps, declaration=declaration
        )

    def test_ignores_title_help_and_row_order(self) -> None:
        """标题、帮助与行序变化不改目录指纹"""
        first = self._manifest("demo", ("foo==1",), ("asset",))
        second = self._manifest("other", (), ())
        changed = self._manifest("demo", ("foo==1",), ("asset",))
        changed = type(changed)(
            name=changed.name,
            module=changed.module,
            deps=changed.deps,
            declaration=type(changed.declaration)(
                title="新标题",
                summary="新摘要",
                assets=changed.declaration.assets,
                help=(),
            ),
        )

        self.assertEqual(
            deps_manifest.catalog_digest([first, second]),
            deps_manifest.catalog_digest([changed, second]),
        )

    def test_follows_name_dependencies_and_assets(self) -> None:
        """身份、依赖或资源任一变化都改指纹"""
        base = self._manifest("demo", ("foo==1",), ("asset",))
        variants = (
            self._manifest("other", ("foo==1",), ("asset",)),
            self._manifest("demo", ("foo==2",), ("asset",)),
            self._manifest("demo", ("foo==1",), ("other",)),
        )

        for variant in variants:
            with self.subTest(variant=variant):
                self.assertNotEqual(
                    deps_manifest.catalog_digest([base]),
                    deps_manifest.catalog_digest([variant]),
                )


if __name__ == "__main__":
    unittest.main()
