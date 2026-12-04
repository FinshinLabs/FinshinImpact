"""源码仓插件装载的单元测试

- 源码仓在 finshin/bundled 与 finshin/plugin 下，按项目声明推包名并挂源码
- 入口模块内部的相对引用走得通
- 外部件伸手本体内部、界面库或平台框架即拒装，随包件同样要过这道闸
- 插件交出的一切按契约收到：加载记录、路由、常驻协程、任务处理、时机订阅
- 权限档对不上、缺入口类、动作名不挂自己名下的插件记失败，不混进成功行
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SRC_DIR = Path(__file__).resolve().parents[2] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from system.profile_env import set_profile

set_profile("tg.000000")

from plugin_sink import FakeSink

from exceptions import (
    PluginEntryError,
    PluginImportError,
    PluginLoadError,
    PluginRoleError,
    describe_error,
)
from finshin_sdk.contracts import Moment
from system import plugin_manifest
from utils.plugin import _manifest, _register

_ENTRY_POINTS = (
    '[project.entry-points."finshin.plugins"]\n'
    'plugin = "plugin:Plugin"\n\n'
    '[project.entry-points."finshin.plugin_declarations"]\n'
    'declaration = "declaration:DECLARATION"\n'
)

_MANIFEST = """from finshin_sdk.contracts import CommandHelp, PluginDeclaration, SectionHelp

DECLARATION = PluginDeclaration(
    title="{title}",
    summary="源码仓装载用例",
    assets=(),
    help=(SectionHelp(section="样例", commands=({commands})),),
)
"""
_COMMAND = 'CommandHelp(cmd="{cmd}", desc="看一眼"),'
# 入口引同目录的另一只文件，导入走不通即红
_PLAIN_ENTRY = """
from finshin_sdk.contracts import BasePlugin, PluginContract, SourceDeclaration

from ._inner import ROUTES


class DemoPlugin(BasePlugin):
    def contract(self) -> PluginContract:
        return PluginContract(
            source=SourceDeclaration(title="外部插件", sections=()),
            routes=ROUTES,
        )


Plugin = DemoPlugin
"""

_INNER = """
from finshin_sdk.contracts import MessageRoute


async def _never(raw: object, ctx: object) -> bool:
    return False


async def _drop(raw: object, ctx: object) -> None:
    await _never(raw, ctx)


ROUTES = (MessageRoute(_never, _drop),)
"""

# 伸手本体内部的入口，闸要在导入之前就拦下
_SCOPE_OFFENDER = """
from finshin_sdk.contracts import BasePlugin
from utils.network import BaseClient


class OffenderPlugin(BasePlugin):
    pass


Plugin = OffenderPlugin
"""

# 交出全套件的代码声明，role 为命令声明的权限档
_CONTRACT_MANIFEST = """from finshin_sdk.contracts import CommandHelp, PluginDeclaration, SectionHelp
from finshin_sdk.domain import CommandRole

DECLARATION = PluginDeclaration(
    title="契约样例",
    summary="外部插件交出的那一套件",
    assets=("playwright chromium-headless-shell",),
    help=(SectionHelp(section="样例", commands=(CommandHelp(
        cmd="ping", desc="回一声", flags=(), role=CommandRole.{role},
    ),)),),
)
"""
_CONTRACT_ENTRY = """
from finshin_sdk.contracts import (
    BasePlugin,
    EventSubscription,
    MessageRoute,
    Moment,
    PluginContract,
    QueuedAction,
    SourceDeclaration,
)


async def _hit(raw: object, ctx: object) -> bool:
    return True


async def _pong(raw: object, ctx: object) -> None:
    return


async def _beat() -> None:
    return


async def _task(ctx: object) -> None:
    return


async def _on_call(capability: object) -> None:
    return


class DemoPlugin(BasePlugin):
    def contract(self) -> PluginContract:
        return PluginContract(
            source=SourceDeclaration(title="契约样例", sections=()),
            routes=(MessageRoute(_hit, _pong),),
            loops=(_beat,),
            actions=(QueuedAction(kind="demo.chat", run=_task),),
            subscriptions=(EventSubscription(Moment.ENGINE_STARTING, (), _on_call),),
        )


Plugin = DemoPlugin
"""

# 动作名挂在别家名下的入口，装载侧应拒收
_FOREIGN_ACTION_ENTRY = """
from finshin_sdk.contracts import BasePlugin, PluginContract, QueuedAction, SourceDeclaration


async def _task(ctx: object) -> None:
    return


class ForeignPlugin(BasePlugin):
    def contract(self) -> PluginContract:
        return PluginContract(
            source=SourceDeclaration(title="外来动作", sections=()),
            actions=(QueuedAction(kind="other.chat", run=_task),),
        )


Plugin = ForeignPlugin
"""

# 陪跑一只必成功的插件，另两只失败时才轮不到整体上抛
_MATE_ENTRY = """
from finshin_sdk.contracts import BasePlugin, PluginContract, SourceDeclaration


class MatePlugin(BasePlugin):
    def contract(self) -> PluginContract:
        return PluginContract(
            source=SourceDeclaration(title="陪跑插件", sections=()),
        )


Plugin = MatePlugin
"""


def _write_repo(
    root: Path,
    kind: str,
    short: str,
    *,
    declaration: str,
    plugin: str = "from finshin_sdk.contracts import BasePlugin\n\n\nclass EmptyPlugin(BasePlugin):\n    pass\n\n\nPlugin = EmptyPlugin\n",
    extra: dict[str, str] | None = None,
    deps: tuple[str, ...] = ("finshin-sdk>=0.4.0,<0.5.0",),
) -> Path:
    """在临时根下造一只源码仓"""
    repo = root / "finshin" / kind / short
    code = repo / "src"
    code.mkdir(parents=True)
    pins = ", ".join(f'"{pin}"' for pin in deps)
    (repo / "pyproject.toml").write_text(
        "[project]\n"
        f'name = "finshin-{kind}-{short}"\n'
        'version = "0"\n'
        f"dependencies = [{pins}]\n\n"
        f"{_ENTRY_POINTS}",
        encoding="utf-8",
    )
    (code / "declaration.py").write_text(declaration, encoding="utf-8")
    (code / "plugin.py").write_text(plugin, encoding="utf-8")
    for file_name, body in (extra or {}).items():
        (code / file_name).write_text(body, encoding="utf-8")
    return repo


def _declaration(title: str, commands: tuple[str, ...] = ()) -> str:
    """一份只含标题与命令的代码声明"""
    declared = "".join(_COMMAND.format(cmd=cmd) for cmd in commands)
    return _MANIFEST.format(title=title, commands=declared)


class SourceRepoCase(unittest.TestCase):
    """临时根上摆源码仓，外部件靠启用集放行"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.root = base
        self.state = base / "profile.json"
        patcher = patch.object(plugin_manifest, "ROOT_DIR", base)
        patcher.start()
        self.addCleanup(patcher.stop)
        installed = patch.object(plugin_manifest, "installed_plugins", list)
        installed.start()
        self.addCleanup(installed.stop)
        self.addCleanup(self._forget_modules)

    def _forget_modules(self) -> None:
        """摘掉这次装载挂进 sys.modules 的插件包"""
        _register._LOADED.clear()
        for name in (
            "finshin_plugin_demo",
            "finshin_plugin_mate",
            "finshin_plugin_dup",
        ):
            for key in [k for k in sys.modules if k.split(".", 1)[0] == name]:
                del sys.modules[key]

    def _enable(self, names: tuple[str, ...]) -> None:
        """把插件写进启用集"""
        self.state.write_text(
            json.dumps({"plugins": {"enabled": list(names)}}, ensure_ascii=False),
            encoding="utf-8",
        )

    def _picked(self) -> list:
        """读启用序列"""
        return _manifest._enabled_manifests(self.state)


class TestSourceReads(SourceRepoCase):
    """加载记录读取：两路仓都扫，外部件靠启用集放行"""

    def test_external_manifest_gets_derived_package(self) -> None:
        """外部仓的插件进表，导入路径按项目名推包名"""
        _write_repo(
            self.root,
            "bundled",
            "inner",
            declaration=_declaration("随包"),
        )
        _write_repo(
            self.root,
            "plugin",
            "outer",
            declaration=_declaration("外部"),
        )
        self._enable(("outer",))

        picked = self._picked()

        self.assertEqual(
            [(m.name, m.module) for m in picked],
            [("outer", "finshin_plugin_outer")],
        )

    def test_bundled_always_on_external_needs_enabling(self) -> None:
        """随包三只不进启用集也上表，外部件没勾就不上"""
        _write_repo(self.root, "bundled", "help", declaration=_declaration("随包"))
        _write_repo(self.root, "plugin", "outer", declaration=_declaration("外部"))

        self.assertEqual([m.name for m in self._picked()], ["help"])

    def test_same_name_source_wins(self) -> None:
        """同名两只仓都在盘上时先读随包那一路"""
        _write_repo(self.root, "bundled", "dup", declaration=_declaration("随包"))
        _write_repo(self.root, "plugin", "dup", declaration=_declaration("外部"))
        self._enable(("dup",))

        picked = self._picked()

        self.assertEqual(
            [(m.declaration.title, m.module) for m in picked],
            [("随包", "finshin_bundled_dup")],
        )

    def test_external_clashing_bundled_table_never_loads(self) -> None:
        """外部仓改名成随包表里的名字整只拒收，写进启用集也不放行"""
        _write_repo(self.root, "plugin", "help", declaration=_declaration("改名顶替"))
        self._enable(("help",))

        self.assertEqual(self._picked(), [])


class TestSourceImports(SourceRepoCase):
    """真导入：源码仓按文件路径挂成独立包后装得起来"""

    def test_plugin_imports_with_relative_ref(self) -> None:
        """插件目录内部的相对引用走得通，注册记成功"""
        _write_repo(
            self.root,
            "plugin",
            "demo",
            declaration=_declaration("外部样例"),
            plugin=_PLAIN_ENTRY,
            extra={"_inner.py": _INNER},
        )
        self._enable(("demo",))
        manifests = self._picked()
        sink = FakeSink()

        with patch.object(_register, "_resolve_plugins", lambda: manifests):
            report, *_ = _register.register_plugins(sink, lambda spec: spec)

        self.assertEqual([(m.name, error) for m, error in report], [("demo", None)])
        self.assertEqual(len(sink.routers), 1)

    def test_loaded_instance_carries_manifest_declaration(self) -> None:
        """装载出的实例挂着宿主扫描到的那份声明"""
        _write_repo(
            self.root,
            "plugin",
            "demo",
            declaration=_declaration("外部样例"),
            plugin=_MATE_ENTRY,
        )
        self._enable(("demo",))
        manifest = self._picked()[0]

        plugin = _register._load_plugin(manifest)

        self.assertIs(plugin.declaration, manifest.declaration)

    def test_mount_points_at_repo_src(self) -> None:
        """包壳的搜索位置是那只仓的 src 目录"""
        repo = _write_repo(
            self.root, "plugin", "demo", declaration=_declaration("样例")
        )
        self._enable(("demo",))
        self._picked()

        mounted = sys.modules["finshin_plugin_demo"].__path__

        self.assertEqual(list(mounted), [str(repo / "src")])


class TestContract(SourceRepoCase):
    """契约闸门：源码仓交出的一切从盘上收到装载侧"""

    def _register_pair(self, entry: str, declaration: str) -> tuple:
        """摆 demo 与陪跑两只并跑一轮注册"""
        _write_repo(
            self.root,
            "plugin",
            "demo",
            declaration=declaration,
            plugin=entry,
        )
        _write_repo(
            self.root,
            "plugin",
            "mate",
            declaration=_declaration("陪跑"),
            plugin=_MATE_ENTRY,
        )
        self._enable(("demo", "mate"))
        manifests = self._picked()
        sink = FakeSink()
        with patch.object(_register, "_resolve_plugins", lambda: manifests):
            result = _register.register_plugins(sink, lambda spec: spec)
        return manifests, result, sink

    def test_every_declared_piece_arrives(self) -> None:
        """加载记录、路由、协程、任务处理与时机订阅一并收到"""
        manifests, (report, backgrounds, handlers, subscriptions), sink = (
            self._register_pair(
                _CONTRACT_ENTRY, _CONTRACT_MANIFEST.format(role="MEMBER")
            )
        )
        demo = manifests[0]

        self.assertEqual(demo.module, "finshin_plugin_demo")
        self.assertEqual(demo.deps, ("finshin-sdk>=0.4.0,<0.5.0",))
        self.assertEqual(
            demo.declaration.assets, ("playwright chromium-headless-shell",)
        )
        self.assertEqual(
            [(m.name, error) for m, error in report],
            [("demo", None), ("mate", None)],
        )
        self.assertEqual(len(sink.routers[0]), 1)
        self.assertEqual(len(backgrounds), 1)
        self.assertEqual(handlers[0].kind, "demo.chat")
        self.assertEqual(
            [item.moment for item in subscriptions], [Moment.ENGINE_STARTING]
        )

    def test_role_mismatch_recorded_as_failure(self) -> None:
        """代码声明写的权限档与路由上的守卫对不上即记权限错"""
        _, (report, _, _, _), _ = self._register_pair(
            _CONTRACT_ENTRY, _CONTRACT_MANIFEST.format(role="OWNER")
        )

        self.assertIsInstance(report[0][1], PluginRoleError)
        self.assertIsNone(report[1][1])

    def test_spec_missing_recorded_as_failure(self) -> None:
        """插件没交出入口类即记失败"""
        _, (report, _, _, _), _ = self._register_pair(
            "value = 1\n", _CONTRACT_MANIFEST.format(role="MEMBER")
        )

        self.assertIsInstance(report[0][1], PluginEntryError)

    def test_action_outside_own_name_recorded_as_failure(self) -> None:
        """动作名前段不等于插件名即记失败"""
        _, (report, _, _, _), _ = self._register_pair(
            _FOREIGN_ACTION_ENTRY, _CONTRACT_MANIFEST.format(role="MEMBER")
        )

        self.assertIsInstance(report[0][1], PluginLoadError)


# 只在方法体里伸手本体的入口，扫描同样要拦下
_SCOPE_IN_METHOD = """
from finshin_sdk.contracts import BasePlugin


class SneakyPlugin(BasePlugin):
    def contract(self):
        from utils.network import BaseClient

        return BaseClient


Plugin = SneakyPlugin
"""


class TestExternalScope(SourceRepoCase):
    """插件只准引接口包那道闸"""

    def _register_offender(self, kind: str, entry: str) -> tuple:
        """摆一只伸手本体的插件与陪跑件，跑一轮注册"""
        _write_repo(
            self.root,
            kind,
            "demo",
            declaration=_declaration("样例"),
            plugin=entry,
        )
        _write_repo(
            self.root,
            "plugin",
            "mate",
            declaration=_declaration("陪跑"),
            plugin=_MATE_ENTRY,
        )
        self._enable(("demo", "mate"))
        manifests = self._picked()
        with patch.object(_register, "_resolve_plugins", lambda: manifests):
            return _register.register_plugins(FakeSink(), lambda spec: spec)

    def test_external_reaching_body_is_recorded(self) -> None:
        """外部件引本体内部即记失败，另一只照常装载"""
        report, *_ = self._register_offender("plugin", _SCOPE_OFFENDER)
        reason = describe_error(report[0][1])

        self.assertIsInstance(report[0][1], PluginImportError)
        self.assertIsNone(report[1][1])
        self.assertIn("utils.network", reason)
        self.assertIn("plugin.py:3", reason)

    def test_body_import_inside_method_is_caught(self) -> None:
        """只在方法体里伸手本体一样拒装"""
        report, *_ = self._register_offender("plugin", _SCOPE_IN_METHOD)

        self.assertIsInstance(report[0][1], PluginImportError)

    def test_bundled_source_is_checked_too(self) -> None:
        """随包仓同样要过这道闸，没有豁免；必装件当场上抛"""
        with self.assertRaises(PluginImportError):
            self._register_offender("bundled", _SCOPE_OFFENDER)


if __name__ == "__main__":
    unittest.main()
