"""外部插件目录装载的单元测试

- 装载认两根：随包树在前，`finshin/plugin` 在后
- 外部插件的导入路径带外部顶层包名，目录内部的相对引用走得通
- 同名插件以先读到的根为准，随包压住外部
- 外部目录不存在时只剩随包一根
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
from finshin_sdk.domain import PluginClaim
from services.env_setup import deps_manifest
from system.plugin_roster import (
    BUNDLED_PLUGINS_PKG,
    INSTALLED_PLUGINS_DIR,
    INSTALLED_PLUGINS_PKG,
    resolve_claims,
)
from utils.external_scope import check_external_imports
from utils.plugin import _manifest, _register

_MANIFEST = """from finshin_sdk.contracts import CommandHelp, PluginDeclaration, SectionHelp
from finshin_sdk.domain import CommandRole

DECLARATION = PluginDeclaration(
    title="{title}",
    summary="外部目录装载用例",
    assets=(),
    help=(SectionHelp(section="样例", commands=({commands})),),
)
"""
_COMMAND = 'CommandHelp(cmd="{cmd}", desc="看一眼"),'
# 入口引同目录的另一只文件，导入走不通即红
_ENTRY = """
from finshin_sdk.contracts import BasePlugin, MessageRoute, PluginContract, SourceDeclaration

from ._inner import ROUTES


class DemoPlugin(BasePlugin):
    def contract(self) -> PluginContract:
        return PluginContract(
            source=SourceDeclaration(title="外部插件", sections=()),
            routes=ROUTES,
        )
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
    BackgroundLoop,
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
"""


# 陪跑一只必成功的插件，另两只失败时才轮不到整体上抛
_MATE_ENTRY = """
from finshin_sdk.contracts import BasePlugin, PluginContract, SourceDeclaration


class MatePlugin(BasePlugin):
    def contract(self) -> PluginContract:
        return PluginContract(
            source=SourceDeclaration(title="陪跑插件", sections=()),
        )
"""


def _write_declaration(plugin_dir: Path, deps: tuple[str, ...] = ()) -> None:
    """补一份带名字与依赖的自家声明，外部那档缺它即整份不认"""
    pins = ("finshin-sdk>=0.2.0,<0.4.0", *deps)
    rendered = ", ".join(f'"{pin}"' for pin in pins)
    text = (
        f'[project]\nname = "finshin-plugin-{plugin_dir.name}"\n'
        f'version = "0"\ndependencies = [{rendered}]\n'
    )
    (plugin_dir / "pyproject.toml").write_text(text, encoding="utf-8")


def _write_plugin(
    root: Path,
    name: str,
    title: str,
    sources: dict[str, str] | None = None,
    commands: tuple[str, ...] = (),
) -> None:
    """在根目录下摆一只带代码声明的插件目录

    - sources 为空只交声明，用于只看读取的用例
    - commands 往声明里补命令，读侧据此做抢占判定
    """
    plugin_dir = root / name
    plugin_dir.mkdir(parents=True)
    declared = "".join(_COMMAND.format(cmd=cmd) for cmd in commands)
    text = _MANIFEST.format(title=title, commands=declared)
    (plugin_dir / "declaration.py").write_text(text, encoding="utf-8")
    _write_declaration(plugin_dir)
    for file_name, body in (sources or {}).items():
        (plugin_dir / file_name).write_text(body, encoding="utf-8")


class ExternalRootCase(unittest.TestCase):
    """两根目录的公共脚手架：随包一根、外部一根，全在临时目录"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        base = Path(self._tmp.name)
        self.bundled = base / BUNDLED_PLUGINS_PKG
        self.bundled.mkdir()
        self.installed = base / INSTALLED_PLUGINS_DIR
        self.installed.mkdir(parents=True)
        self.state = base / "profile.json"
        self.addCleanup(self._forget_modules)

        for name, directory in (
            ("_bundled_dir", self.bundled),
            ("_installed_dir", self.installed),
        ):
            patcher = patch.object(_manifest, name, lambda path=directory: path)
            patcher.start()
            self.addCleanup(patcher.stop)

    def _forget_modules(self) -> None:
        """摘掉这次装载挂进 sys.modules 的外部插件包"""
        _register._LOADED.clear()
        pkg = INSTALLED_PLUGINS_PKG
        for name in [k for k in sys.modules if k.split(".", 1)[0] == pkg]:
            del sys.modules[name]

    def _enable_installed(self) -> None:
        """把外部目录里的插件全写进启用集"""
        names = [path.name for path in sorted(self.installed.iterdir())]
        self.state.write_text(
            json.dumps({"plugins": {"enabled": names}}, ensure_ascii=False),
            encoding="utf-8",
        )

    def _register_installed(
        self, entries: dict[str, str], manifest: str, deps: tuple[str, ...] = ()
    ) -> tuple:
        """按给定入口跑一轮注册，回加载记录、注册结果与挂上来的路由

        - 同时陪跑一只必成功的插件，单只失败才轮不到整体上抛
        """
        demo = self.installed / "demo"
        demo.mkdir()
        (demo / "declaration.py").write_text(manifest, encoding="utf-8")
        _write_declaration(demo, deps)
        for file_name, body in entries.items():
            (demo / file_name).write_text(body, encoding="utf-8")

        mate = self.installed / "mate"
        mate.mkdir()
        (mate / "declaration.py").write_text(
            _MANIFEST.format(title="陪跑", commands=""), encoding="utf-8"
        )
        _write_declaration(mate)
        (mate / "__init__.py").write_text(_MATE_ENTRY, encoding="utf-8")
        self._enable_installed()

        manifests = _manifest._enabled_manifests(self.state)
        sink = FakeSink()
        with patch.object(_register, "_resolve_plugins", lambda: manifests):
            result = _register.register_plugins(sink, lambda spec: spec)

        return manifests, result, sink


class TestExternalRootReads(ExternalRootCase):
    """加载记录读取：两根都扫，同名定档"""

    def test_external_manifest_gets_external_module(self) -> None:
        """外部目录的插件进表，导入路径带外部顶层包名

        - 这条红了说明外部目录没进根表，或包名没按目录拼
        """
        _write_plugin(self.bundled, "inner", "随包")
        _write_plugin(self.installed, "outer", "外部")
        self._enable_installed()

        picked = _manifest._enabled_manifests(self.state)

        self.assertEqual(
            [(m.name, m.module) for m in picked],
            [("outer", f"{INSTALLED_PLUGINS_PKG}.outer")],
        )

    def test_bundled_root_wins_same_name(self) -> None:
        """同名插件两只都在盘上时读进随包那只

        - 这条红了说明后扫的根覆盖了先扫的，外部插件会顶掉随包件
        """
        _write_plugin(self.bundled, "dup", "随包")
        _write_plugin(self.installed, "dup", "外部")
        self._enable_installed()

        picked = _manifest._enabled_manifests(self.state)

        self.assertEqual(
            [(m.declaration.title, m.module) for m in picked],
            [("随包", f"{BUNDLED_PLUGINS_PKG}.dup")],
        )

    def test_installed_name_clashing_bundled_table_never_loads(self) -> None:
        """外部插件改名成随包表里的名字也装不起来，写进启用集也不放行

        - 根表顺序换成外部在前，挡它的必须是判据而不是扫描运气
        """
        _write_plugin(self.bundled, "help", "随包")
        _write_plugin(self.installed, "help", "改名顶替")
        self._enable_installed()
        patcher = patch.object(
            _manifest,
            "_plugins_roots",
            lambda: [
                (self.installed, INSTALLED_PLUGINS_DIR),
                (self.bundled, BUNDLED_PLUGINS_PKG),
            ],
        )
        patcher.start()
        self.addCleanup(patcher.stop)

        picked = _manifest._enabled_manifests(self.state)

        self.assertEqual(
            [(m.declaration.title, m.module) for m in picked],
            [("随包", f"{BUNDLED_PLUGINS_PKG}.help")],
        )

    def test_name_clash_leaves_command_claim_out_of_play(self) -> None:
        """名字撞随包件时命令撞不撞结果一样，命令那层压根不参与判定

        - 这条红了说明名字判据挪到了命令判定之后，外部声明的命令能把随包件禁掉
        - 装载侧只留随包那只，面板侧读到的行也只有随包那一份
        """
        _write_plugin(self.bundled, "help", "随包", commands=("status",))
        _write_plugin(self.installed, "help", "改名顶替", commands=("status",))
        self._enable_installed()
        patcher = patch.object(
            _manifest,
            "_plugins_roots",
            lambda: [
                (self.installed, INSTALLED_PLUGINS_DIR),
                (self.bundled, BUNDLED_PLUGINS_PKG),
            ],
        )
        patcher.start()
        self.addCleanup(patcher.stop)

        picked = _manifest._enabled_manifests(self.state)

        self.assertEqual(
            [(m.declaration.title, m.module) for m in picked],
            [("随包", f"{BUNDLED_PLUGINS_PKG}.help")],
        )

        rows = deps_manifest.load_manifests(
            [
                (self.bundled, BUNDLED_PLUGINS_PKG),
                (self.installed, INSTALLED_PLUGINS_PKG),
            ]
        )
        claims = [
            PluginClaim(
                name=row.name,
                commands=tuple(
                    command.cmd
                    for section in row.declaration.help
                    for command in section.commands
                ),
            )
            for row in rows
        ]
        allowed, conflicts = resolve_claims(claims, frozenset({"help"}))

        self.assertEqual(allowed, frozenset({"help"}))
        self.assertEqual(conflicts, {})

    def test_absent_external_dir_leaves_one_root(self) -> None:
        """外部目录不存在时根表只剩随包

        - 这条红了说明不存在的目录也进了表
        """
        self.installed.rmdir()

        roots = [path for path, _ in _manifest._plugins_roots()]

        self.assertEqual(roots, [self.bundled])


class TestExternalRootImports(ExternalRootCase):
    """真导入：外部插件按文件路径挂成独立包后装得起来"""

    def test_external_plugin_imports_with_relative_ref(self) -> None:
        """插件目录内部的相对引用走得通，注册记成功

        - 这条红了说明外部目录没挂上顶层包，插件里的 from ._inner import 当场断
        """
        _write_plugin(
            self.installed,
            "demo",
            "外部样例",
            {"__init__.py": _ENTRY, "_inner.py": _INNER},
        )
        self._enable_installed()
        manifests = _manifest._enabled_manifests(self.state)
        sink = FakeSink()

        with patch.object(_register, "_resolve_plugins", lambda: manifests):
            report, *_ = _register.register_plugins(sink, lambda spec: spec)

        self.assertEqual([(m.name, error) for m, error in report], [("demo", None)])
        self.assertEqual(len(sink.routers), 1)

    def test_loaded_instance_carries_manifest_declaration(self) -> None:
        """装载出的实例挂着宿主扫描到的那份声明，入口类里直接读

        - 这条红了说明声明没注入实例，插件还得回头 import 根上的声明文件
        """
        _write_plugin(
            self.installed,
            "demo",
            "外部样例",
            {"__init__.py": _MATE_ENTRY},
        )
        self._enable_installed()
        manifest = _manifest._enabled_manifests(self.state)[0]

        plugin = _register._load_plugin(manifest)

        self.assertIs(plugin.declaration, manifest.declaration)

    def test_mount_points_at_external_dir(self) -> None:
        """外部顶层包挂的是那个目录本身

        - 这条红了说明搜索位置没写对，插件目录寻不到址
        """
        _manifest._plugins_roots()

        mounted = sys.modules[INSTALLED_PLUGINS_PKG].__path__

        self.assertEqual(list(mounted), [str(self.installed)])


class TestExternalContract(ExternalRootCase):
    """契约闸门：外部插件交出的一切从盘上收到装载侧"""

    def test_every_declared_piece_arrives(self) -> None:
        """加载记录、路由、协程、任务处理与时机订阅一并收到

        - 这条红了说明交出的形状改了，照这份写的外部插件装不上
        """
        manifests, (report, backgrounds, handlers, subscriptions), sink = (
            self._register_installed(
                {"__init__.py": _CONTRACT_ENTRY},
                _CONTRACT_MANIFEST.format(role="MEMBER"),
                deps=("httpx==0.28.1",),
            )
        )
        demo = manifests[0]

        self.assertEqual(demo.module, f"{INSTALLED_PLUGINS_PKG}.demo")
        self.assertEqual(demo.deps, ("finshin-sdk>=0.2.0,<0.4.0", "httpx==0.28.1"))
        self.assertEqual(
            demo.declaration.assets, ("playwright chromium-headless-shell",)
        )
        self.assertEqual(
            [(m.name, error) for m, error in report], [("demo", None), ("mate", None)]
        )
        self.assertEqual(len(sink.routers[0]), 1)
        self.assertEqual(len(backgrounds), 1)
        self.assertEqual(handlers[0].kind, "demo.chat")
        self.assertEqual(
            [item.moment for item in subscriptions], [Moment.ENGINE_STARTING]
        )
        self.assertEqual(len(subscriptions), 1)

    def test_role_mismatch_recorded_as_failure(self) -> None:
        """代码声明写的权限档与路由上的守卫对不上即记权限错

        - 这条红了说明声明与拦截脱钩也照样放行
        """
        _, (report, _, _, _), _ = self._register_installed(
            {"__init__.py": _CONTRACT_ENTRY}, _CONTRACT_MANIFEST.format(role="OWNER")
        )

        self.assertIsInstance(report[0][1], PluginRoleError)
        self.assertIsNone(report[1][1])

    def test_spec_missing_recorded_as_failure(self) -> None:
        """插件没交出入口类即记失败

        - 这条红了说明空壳插件也算装载成功
        """
        _, (report, _, _, _), _ = self._register_installed(
            {"__init__.py": "value = 1\n"}, _CONTRACT_MANIFEST.format(role="MEMBER")
        )

        self.assertIsInstance(report[0][1], PluginEntryError)

    def test_action_outside_own_name_recorded_as_failure(self) -> None:
        """动作名前段不等于插件名即记失败

        - 这条红了说明装载侧不校验归属，外部插件能顶掉本家的任务号
        """
        _, (report, _, _, _), _ = self._register_installed(
            {"__init__.py": _FOREIGN_ACTION_ENTRY},
            _CONTRACT_MANIFEST.format(role="MEMBER"),
        )

        self.assertIsInstance(report[0][1], PluginLoadError)


# 只在方法体里伸手本体的入口，扫描同样要拦下
_SCOPE_IN_METHOD = """
from finshin_sdk.contracts import BasePlugin, MessageRoute


async def _hit(raw: object, ctx: object) -> bool:
    return True


async def _pong(raw: object, ctx: object) -> None:
    from utils.network import BaseClient

    print(BaseClient)


class SneakyPlugin(BasePlugin):
    def contract(self):
        from utils.network import BaseClient

        return (MessageRoute(_hit, _pong), BaseClient)
"""


class TestExternalScope(ExternalRootCase):
    """外部插件只准引接口包那道闸"""

    def test_external_reaching_body_is_recorded(self) -> None:
        """外部件引本体内部即记失败，另一只照常装载

        - 这条红了说明闸没接进注册序列，外部件还能伸手进本体
        """
        _, (report, _, _, _), _ = self._register_installed(
            {"__init__.py": _SCOPE_OFFENDER}, _CONTRACT_MANIFEST.format(role="MEMBER")
        )
        reason = describe_error(report[0][1])

        self.assertIsInstance(report[0][1], PluginImportError)
        self.assertIsNone(report[1][1])
        self.assertIn("utils.network", reason)
        self.assertIn("__init__.py:3", reason)

    def test_body_import_inside_method_is_caught(self) -> None:
        """只在方法体里伸手本体一样拒装

        - 这条红了说明扫描只看模块开头，延迟导入能绕过闸
        """
        _, (report, _, _, _), _ = self._register_installed(
            {"__init__.py": _SCOPE_IN_METHOD}, _CONTRACT_MANIFEST.format(role="MEMBER")
        )

        self.assertIsInstance(report[0][1], PluginImportError)

    def test_bundled_tree_is_not_checked(self) -> None:
        """随包树的模块名直接跳过这道查，目录不在盘上也不报错

        - 这条红了说明放行按恒启用表挑人，新加的随包件会被误拦
        """
        module = f"{BUNDLED_PLUGINS_PKG}.inner"
        check_external_imports("inner", module, PluginImportError, BUNDLED_PLUGINS_PKG)


if __name__ == "__main__":
    unittest.main()
