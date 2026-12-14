"""插件加载记录读取的单元测试

- 源码仓只读项目声明与包内声明，不执行插件主体
- 已装发行件按名字认回，不读入口点
- 外部短名撞内置、接口包区间不合、档位越界都整只拒收
- 源码仓成功读出时压过同名已装件，读不出时回落已装件
- 同名后读到的副本进被顶掉表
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
from system import plugin_manifest, plugin_rejections


def _write_repo(
    root: Path,
    kind: str,
    short: str,
    *,
    title: str = "演示",
    priority: str = "",
    deps: tuple[str, ...] = ("finshin-sdk>=0.4.0,<0.5.0",),
    project_name: str | None = None,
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
    (repo / "pyproject.toml").write_text(
        f'[project]\nname = "{name}"\nversion = "9.9.9"\ndependencies = [{pins}]\n',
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
    (code / "entry.py").write_text(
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
        installed = patch.object(plugin_manifest, "_installed_plugins", list)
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
        self.assertEqual(help_row.entry, "finshin_bundled_help")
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

    def test_collision_records_rejection(self) -> None:
        """撞内置名的外部件被丢弃后，收集器交出名与原因"""
        _write_repo(self.root, "bundled", "help")
        _write_repo(self.root, "plugin", "help")

        plugin_manifest.load_plugin_manifests()
        records = plugin_rejections.take_rejections()

        self.assertEqual(records, [("help", "短名撞内置")])

    def test_each_scan_gets_own_rejections(self) -> None:
        """连扫两轮只取一次时，第二轮结果不叠第一轮"""
        _write_repo(self.root, "plugin", "help")

        plugin_manifest.load_plugin_manifests()
        plugin_manifest.shadowed_plugins()
        records = plugin_rejections.take_rejections()

        self.assertEqual(records, [("help", "短名撞内置")])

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
        (repo / "src" / "entry.py").unlink()

        self.assertEqual(plugin_manifest.load_plugin_manifests(), [])


class TestShadowing(unittest.TestCase):
    """源码仓成功读出时压过同名已装件，读不出时回落"""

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
            deps=("finshin-sdk>=0.4.0,<0.5.0",),
            declaration=PluginDeclaration(title="已装", summary="", assets=()),
            entry="finshin_plugin_dup",
            bundled=False,
        )

    def test_source_wins_and_installed_is_omitted(self) -> None:
        """源码同名已装件不进入清单或被顶掉表"""
        _write_repo(self.root, "plugin", "dup", title="源码")
        with patch.object(
            plugin_manifest, "_installed_plugins", lambda: [self._installed()]
        ):
            found = plugin_manifest.load_plugin_manifests()
            losers = plugin_manifest.shadowed_plugins()

        self.assertEqual([m.declaration.title for m in found], ["源码"])
        self.assertEqual(found[0].version, "")
        self.assertEqual(losers, [])

    def test_unreadable_source_falls_back_to_installed(self) -> None:
        """同名源码声明读不出时仍收已装件"""
        repo = _write_repo(self.root, "plugin", "dup")
        (repo / "pyproject.toml").write_text("[project\n", encoding="utf-8")
        with patch.object(
            plugin_manifest, "_installed_plugins", lambda: [self._installed()]
        ):
            found = plugin_manifest.load_plugin_manifests()
            losers = plugin_manifest.shadowed_plugins()

        self.assertEqual([m.declaration.title for m in found], ["已装"])
        self.assertEqual(losers, [])

    def test_duplicate_source_goes_to_shadowed(self) -> None:
        """同名源码后读到的一份进被顶掉表"""
        first = _write_repo(self.root, "plugin", "dup", title="源码甲")
        first.rename(first.with_name("dup2"))
        _write_repo(self.root, "plugin", "dup", title="源码乙")

        found = plugin_manifest.load_plugin_manifests()
        losers = plugin_manifest.shadowed_plugins()

        self.assertEqual(
            [m.declaration.title for m in found if m.name == "dup"], ["源码乙"]
        )
        self.assertEqual(
            [(m.declaration.title, name) for m, name in losers],
            [("源码甲", "dup")],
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
        installed = patch.object(plugin_manifest, "_installed_plugins", list)
        installed.start()
        self.addCleanup(installed.stop)

    def test_bundled_group_first_then_pinyin(self) -> None:
        """随包成组在前，组内按显示名拼音序"""
        _write_repo(self.root, "plugin", "aardvark", title="啊")
        _write_repo(self.root, "bundled", "help", title="权限授权")
        _write_repo(self.root, "bundled", "grant", title="AI 对话")

        rows = deps_manifest.load_manifests()

        self.assertEqual([row.name for row in rows], ["grant", "help", "aardvark"])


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
        return PluginManifestDTO(name=name, deps=deps, declaration=declaration)

    def test_ignores_title_help_and_row_order(self) -> None:
        """标题、帮助与行序变化不改目录指纹"""
        first = self._manifest("demo", ("foo==1",), ("asset",))
        second = self._manifest("other", (), ())
        changed = self._manifest("demo", ("foo==1",), ("asset",))
        changed = type(changed)(
            name=changed.name,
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


class TestInstalledRead(unittest.TestCase):
    """已装发行件按名字认回"""

    def test_distribution_without_entry_points_is_recognised(self) -> None:
        """不带入口点的发行件凭项目名与包内两文件认回"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = "finshin_plugin_bare"
            package_dir = root / package
            package_dir.mkdir()
            (package_dir / "declaration.py").write_text(
                "from finshin_sdk.contracts import PluginDeclaration\n"
                'DECLARATION = PluginDeclaration(title="裸件", summary="", assets=())\n',
                encoding="utf-8",
            )
            (package_dir / "entry.py").write_text('"""裸件入口"""\n', encoding="utf-8")
            dist_info = root / f"{package}-1.0.0.dist-info"
            dist_info.mkdir()
            (dist_info / "METADATA").write_text(
                "Metadata-Version: 2.1\n"
                "Name: finshin-plugin-bare\n"
                "Version: 1.0.0\n"
                "Requires-Dist: finshin-sdk>=0.4.0,<0.5.0\n",
                encoding="utf-8",
            )
            (dist_info / "RECORD").write_text(
                f"{package}/declaration.py,,\n{package}/entry.py,,\n",
                encoding="utf-8",
            )
            sys.path.insert(0, str(root))
            try:
                found = [
                    item
                    for item in plugin_manifest._installed_plugins()
                    if item.name == "bare"
                ]
            finally:
                sys.path.remove(str(root))

        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].entry, package)
        self.assertEqual(found[0].version, "1.0.0")
        self.assertEqual(found[0].declaration.title, "裸件")

    def test_broken_duplicate_does_not_shadow_good_one(self) -> None:
        """同名发行件先读到缺文件的坏件，后面完整那只仍收"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def write_dist(where: Path, title: str) -> None:
                package_dir = where / "finshin_plugin_dup"
                package_dir.mkdir(parents=True)
                (package_dir / "declaration.py").write_text(
                    "from finshin_sdk.contracts import PluginDeclaration\n"
                    f'DECLARATION = PluginDeclaration(title="{title}", summary="", assets=())\n',
                    encoding="utf-8",
                )
                (package_dir / "entry.py").write_text('"""入口"""\n', encoding="utf-8")
                dist_info = where / "finshin_plugin_dup-1.0.0.dist-info"
                dist_info.mkdir()
                (dist_info / "METADATA").write_text(
                    "Metadata-Version: 2.1\n"
                    "Name: finshin-plugin-dup\n"
                    "Version: 1.0.0\n"
                    "Requires-Dist: finshin-sdk>=0.4.0,<0.5.0\n",
                    encoding="utf-8",
                )
                (dist_info / "RECORD").write_text(
                    "finshin_plugin_dup/declaration.py,,\n"
                    "finshin_plugin_dup/entry.py,,\n",
                    encoding="utf-8",
                )

            write_dist(root / "bad", "坏件")
            write_dist(root / "good", "好件")
            (root / "bad" / "finshin_plugin_dup" / "declaration.py").unlink()
            paths = [str(root / "bad"), str(root / "good")]
            sys.path[:0] = paths
            try:
                found = [
                    item
                    for item in plugin_manifest._installed_plugins()
                    if item.name == "dup"
                ]
            finally:
                for path in paths:
                    sys.path.remove(path)

        self.assertEqual([item.declaration.title for item in found], ["好件"])


if __name__ == "__main__":
    unittest.main()
