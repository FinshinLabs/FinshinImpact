"""两侧同值串的钉死用例

- 本体侧与生成侧、启动器侧各写一遍的串，逐样比对
- 目录段名与键位对不上，生成的目录本体读不出
- Pages 地址与镜像名单对不上，取件就取到别处去
- 包内布局名与解释器名对不上，升级保留与运行环境各说各话
- 注释点名「两处同值」的串逐条比对，改了另一侧没改这侧即红
"""

import ast
import sys
import unittest
from pathlib import Path

from finshin_sdk import (
    OWNER_PLACEHOLDER,
    PLUGIN_ENTRY_MODULE,
    PROJECT_MANIFEST_FILE,
    PROJECT_NAME_PATTERN,
    SDK_DISTRIBUTION,
)

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "packaging"))
sys.path.insert(0, str(ROOT / "packaging" / "launch"))

from system.distributions import requires_of
from system.profile_env import set_profile

set_profile("tg.000000")

import build
import gen_catalog
import gen_release
import instancelock as launch_instancelock
import pack_spec
from launch import runtime as launch_runtime

from services import catalog as catalog_mod
from services import release_feed
from services.env_setup import _wheel_fetch, toolchain
from system import (
    app_identity,
    instance_lock,
    links,
    plugin_manifest,
    plugin_roster,
    proc,
    profile_env,
    tool_settings,
)

_WORKFLOW = ROOT / ".github" / "workflows" / "static.yml"


class TestCatalogShape(unittest.TestCase):
    """目录文本的段名与键位"""

    def test_sections_match_generator(self) -> None:
        """段名两处同值，改一处即读不出"""
        self.assertEqual(catalog_mod._SECTION_SDK, gen_catalog._SECTION_SDK)
        self.assertEqual(catalog_mod._SECTION_ADAPTER, gen_catalog._SECTION_ADAPTER)

    def test_keys_match_generator(self) -> None:
        """键位两处同值，改一处即读不出"""
        self.assertEqual(
            {str(key) for key in catalog_mod._RowKey},
            {
                gen_release.KEY_PLATFORM,
                gen_release.KEY_PLUGIN,
                gen_release.KEY_DISTRIBUTION,
                gen_release.KEY_VERSION,
                gen_release.KEY_URL,
                gen_release.KEY_SHA256,
                gen_release.KEY_SDK_REQUIRES,
                gen_release.KEY_VERSIONS,
            },
        )

    def test_wheel_suffix_matches_generator(self) -> None:
        """wheel 附件名后缀两处同值"""
        self.assertEqual(_wheel_fetch._WHEEL_SUFFIX, gen_release._WHEEL_SUFFIX)

    def test_catalog_path_matches_workflow(self) -> None:
        """本体读的目录文件名与工作流部署的那个同名"""
        tail = links.GITHUB.catalog_path.rpartition("/")[2]
        deployed = [
            line.strip()
            for line in _WORKFLOW.read_text(encoding="utf-8").splitlines()
            if f"site/{tail}" in line
        ]
        self.assertEqual(len(deployed), 1, deployed)


class TestSameValuePairs(unittest.TestCase):
    """注释点名同值的串逐条比对"""

    def test_mirrored_literals_match(self) -> None:
        """引导锁名、任务栏身份变量、后台窗口标志与翻页保护都两处同值"""
        pairs = (
            (
                "引导锁名",
                instance_lock._BOOTSTRAP_MUTEX_NAME,
                launch_instancelock._BOOTSTRAP_MUTEX_NAME,
            ),
            (
                "任务栏身份变量",
                app_identity._AUMID_ANCHOR_VAR,
                pack_spec.AUMID_ANCHOR_VAR,
            ),
            ("后台窗口标志", proc._CREATE_NO_WINDOW, pack_spec.CREATE_NO_WINDOW),
            (
                "翻页保护",
                release_feed._RELEASE_MAX_PAGES,
                gen_release._RELEASE_MAX_PAGES,
            ),
        )
        for label, here, there in pairs:
            with self.subTest(label=label):
                self.assertEqual(here, there)

    def test_launcher_bundled_names_match_roster(self) -> None:
        """启动器随包三只名与本体名册同源，跨侧改名即红"""
        self.assertEqual(
            {
                name.removeprefix("finshin-bundled-")
                for name in launch_runtime._BUNDLED_DISTS
            },
            set(plugin_roster.BUNDLED_PLUGINS),
        )

    def test_plugin_entry_module_matches_sdk_and_packaging(self) -> None:
        """插件入口模块名宿主、打包与 SDK 同源，适配器入口仍是 entry:parts"""
        self.assertIs(build.PLUGIN_ENTRY_MODULE, PLUGIN_ENTRY_MODULE)
        self.assertIs(plugin_manifest.PLUGIN_ENTRY_MODULE, PLUGIN_ENTRY_MODULE)
        self.assertEqual(PLUGIN_ENTRY_MODULE, "entry")
        entry_src = (
            ROOT / "finshin" / "adapter" / "tg" / "src" / f"{PLUGIN_ENTRY_MODULE}.py"
        ).read_text(encoding="utf-8")
        funcs = {
            node.name
            for node in ast.parse(entry_src).body
            if isinstance(node, ast.FunctionDef)
        }
        self.assertIn("parts", funcs)

    def test_persona_placeholder_is_in_the_template(self) -> None:
        """人设模板里写的那个占位符与注入读的那份同串"""
        text = (
            ROOT / "finshin" / "bundled" / "ai" / "src" / "assets" / "persona.md"
        ).read_text(encoding="utf-8")
        self.assertIn(OWNER_PLACEHOLDER, text)


class TestEndpoints(unittest.TestCase):
    """取数地址"""

    def test_pages_host_matches_launcher(self) -> None:
        """版本页与在线目录同主机，本体与启动器各写一遍"""
        self.assertTrue(
            pack_spec._PAGES_PYPROJECT_URL.startswith(links.GITHUB.pages_base_url)
        )

    def test_api_host_matches_generator(self) -> None:
        """发布接口主机名本体与生成侧同值"""
        self.assertEqual(pack_spec.API_HOST, links.GITHUB.api_base_url)

    def test_mirrors_come_from_the_setting_table(self) -> None:
        """镜像名单只有配置表一个出处"""
        self.assertEqual(
            tuple(toolchain.GITHUB_MIRRORS), tuple(pack_spec.release_mirrors())
        )

    def test_download_host_matches_tool_setting(self) -> None:
        """下载件基址与打包脚本的下载主机同值"""
        self.assertEqual(pack_spec.DOWNLOAD_HOST, toolchain.GITHUB_BASE.rstrip("/"))

    def test_sdk_release_url_is_built_from_constants(self) -> None:
        """接口包地址由常量拼出，取件序列逐条拼镜像前缀"""
        version = pack_spec.sdk_version()
        wheel = f"finshin_sdk-{version}-py3-none-any.whl"
        official = (
            "https://github.com/FinshinLabs/FinshinSDK/releases/download/"
            f"{version}/{wheel}"
        )
        self.assertEqual(pack_spec.SDK_RELEASE_URL.format(ver=version), official)
        mirrors = pack_spec.release_mirrors()
        self.assertEqual(
            links.mirror_sources(official, mirrors),
            [mirror + official for mirror in mirrors],
        )


class TestNaming(unittest.TestCase):
    """分发名与包内目录名"""

    def test_sdk_requirement_matches_generator(self) -> None:
        """宿主与发布工具只取首条匹配声明，保留原文且不求值"""
        cases = (
            ([], ""),
            (["Finshin_SDK>=1", "other-finshin-sdk>=1"], ""),
            (["other", " finshin-sdk[extra] <2,>=1 ; python_version < '2'"], "<2,>=1"),
            (["finshin-sdk>=1", "finshin-sdk<2"], ">=1"),
            (["finshin-sdk", "finshin-sdk>=2"], ""),
            (["finshin-sdk>=bad"], ">=bad"),
        )
        for pins, expected in cases:
            with self.subTest(pins=pins):
                data = {"project": {"dependencies": pins}}
                self.assertEqual(gen_release._sdk_requires(data), expected)
                self.assertEqual(requires_of(pins, SDK_DISTRIBUTION), expected)

    def test_sdk_distribution_matches_launcher(self) -> None:
        """启动器在接口包装好前使用的发行名与接口包同值"""
        self.assertEqual(pack_spec.SDK_DIST, SDK_DISTRIBUTION)

    def test_sdk_distribution_matches_generator(self) -> None:
        """目录生成侧直接取接口包的发行名"""
        self.assertIs(SDK_DISTRIBUTION, gen_release.SDK_DISTRIBUTION)

    def test_sdk_distribution_matches_project_name(self) -> None:
        """包名派生的发行名与 SDK 项目声明同值"""
        name = pack_spec.project_name(ROOT / "finshin" / "sdk")
        self.assertEqual(SDK_DISTRIBUTION, name)

    def test_distribution_names_match_dev_sources(self) -> None:
        """开发工具清单里的本地源码都落在接口包认的那三族里"""
        sources = _read_uv_sources()
        self.assertIn(gen_release.SDK_DISTRIBUTION, sources)
        kinds = {
            PROJECT_NAME_PATTERN.fullmatch(name).group("kind")
            for name in sources
            if name != gen_release.SDK_DISTRIBUTION
        }
        self.assertEqual(kinds, {"adapter", "bundled", "plugin"})

    def test_layout_names_match_toolchain_and_build(self) -> None:
        """包内运行目录名、解释器名与图标文件名各自两侧同值"""
        pairs = (
            ("运行目录", toolchain.RUNTIME_DIR.name, pack_spec.PackLayout.RUNTIME_DIR),
            ("解释器", toolchain._PY_EXE.name, pack_spec.PackLayout.PYTHON_EXE),
            ("图标", app_identity.APP_ICON_PATH.name, pack_spec.PackLayout.ICON),
        )
        for label, here, there in pairs:
            with self.subTest(label=label):
                self.assertEqual(here, there)

    def test_declaration_name_comes_from_sdk(self) -> None:
        """项目声明文件名各处与接口包同值

        - 启动器装接口包之前就要读项目声明，打包规格自带一份同值串
        """
        self.assertIs(PROJECT_MANIFEST_FILE, profile_env.PROJECT_MANIFEST_FILE)
        self.assertIs(PROJECT_MANIFEST_FILE, tool_settings.PROJECT_MANIFEST_FILE)
        self.assertEqual(PROJECT_MANIFEST_FILE, pack_spec.PROJECT_MANIFEST_FILE)
        self.assertEqual(PROJECT_MANIFEST_FILE, build.PROJECT_MANIFEST_FILE)
        self.assertEqual(PROJECT_MANIFEST_FILE, gen_release.PROJECT_MANIFEST_FILE)
        self.assertEqual(tool_settings._ROOT_DECLARATION.name, PROJECT_MANIFEST_FILE)
        self.assertEqual(tool_settings.DEVTOOLS_DECLARATION.name, PROJECT_MANIFEST_FILE)


class TestLauncherBuild(unittest.TestCase):
    """编译进启动器的源文件名录"""

    def test_root_imports_are_fingerprinted(self) -> None:
        """启动器顶层引的打包根模块全部计入重编译判据"""
        listed = {path.resolve() for path in build._launcher_sources()}
        for name in _launcher_root_imports():
            path = (ROOT / "packaging" / f"{name}.py").resolve()
            self.assertTrue(path.is_file(), name)
            self.assertIn(path, listed, name)

    def test_launcher_sources_do_not_import_sdk(self) -> None:
        """启动器源码不在顶层导入接口包

        - 接口包装好之前启动器就要跑，冻结包里的接口包没有安装信息
        """
        for path in build._launcher_sources():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in tree.body:
                if isinstance(node, ast.Import):
                    modules = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    modules = [node.module or ""]
                else:
                    continue
                self.assertNotIn("finshin_sdk", modules, path.name)


def _launcher_root_imports() -> set[str]:
    """启动器与 launch 域顶层引的打包根模块名"""
    pkg = ROOT / "packaging"
    files = [pkg / "launcher.py", *(pkg / "launch").glob("*.py")]
    names: set[str] = set()
    for path in files:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.Import):
                names.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.add(node.module)
    return {name for name in names if (pkg / f"{name}.py").is_file()}


def _read_uv_sources() -> set[str]:
    """取开发工具清单里的本地源码分发名"""
    import tomllib

    data = tomllib.loads(
        (ROOT / "devtools" / PROJECT_MANIFEST_FILE).read_text(encoding="utf-8")
    )
    return set(data.get("tool", {}).get("uv", {}).get("sources", {}))


if __name__ == "__main__":
    unittest.main()
