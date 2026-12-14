"""插件契约与时机订阅的单元测试

- stdlib unittest，打桩导入与注册序列，不触网
- 运行：python -m unittest tests.test_plugin_background -v
- 回归点 1：注册表把插件声明的常驻协程与时机订阅随报告一起交出
- 回归点 2：路由缺失或声明形态不对的插件不交出协程
- 回归点 3：非 callable 成员丢弃
- 回归点 4：轮询退出即拉起并取消常驻协程
- 回归点 5：协程抛错只记录，不穿透引擎线程
- 回归点 6：AI 插件把清理协程、问答任务处理与时机订阅交进契约
- 回归点 7：注册表只认路由清单，清单交给注入的编译器组装
- 回归点 8：插件声明的任务处理随报告一起交出
- 回归点 9：时机订阅按声明顺序交出，形态非法整条丢
- 回归点 10：引擎开跑前逐个跑订阅了它的件，交出的只有说话那一路，报错不挡轮询
- 回归点 11：空加载记录交空报告
- 回归点 12：有记录但全部失败上抛
- 回归点 13：停机时机在停常驻协程与关连接之前派出
- 回归点 14：同一进程二次注册按本次启用集重建，停用插件移除、启用插件复用实例
- 回归点 15：启动派发抛错仍关连接并派停机
- 回归点 16：轮询启动失败仍执行完整收尾
"""

import asyncio
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from system.profile_env import set_profile

set_profile("tg.000000")

from catalog_bind import bind_test_catalog
from plugin_sink import FakeSink

bind_test_catalog()

from bot import _service as service_module
from bot._service import AdapterRuntime
from exceptions import (
    PluginDependencyError,
    PluginEntryError,
    PluginLoadError,
    PluginMissingError,
    PluginsMissingError,
)
from finshin_sdk.contracts import (
    BasePlugin,
    CapabilityCall,
    EventSubscription,
    FieldSpec,
    MessageRoute,
    Moment,
    PluginContract,
    QueuedAction,
    SectionSpec,
    SourceDeclaration,
)
from finshin_sdk.domain.config import ConfigRef
from finshin_sdk.domain.ids import PlatformCode
from finshin_sdk.exceptions import ConnectivityError, NetworkError
from utils.plugin import _register


async def _noop() -> None:
    """占位常驻协程"""
    await asyncio.sleep(0)


async def _never(ctx: object) -> bool:
    """占位谓词，什么都不接管"""
    return False


async def _handle(raw: object, ctx: object) -> None:
    """占位处理函数"""
    await asyncio.sleep(0)


def _register_modules(modules: dict[str, object], names: list[str]):
    """按假插件表跑一轮注册

    - 返回 (报告, 协程, 任务处理, 时机订阅) 与收到的路由
    """

    def fake_import(full: str) -> object:
        found = modules[full.split(".", 1)[0]]
        if isinstance(found, Exception):
            raise found
        return found

    _register._LOADED.clear()
    dispatcher = FakeSink()
    manifests = [
        SimpleNamespace(
            name=name,
            module=name,
            entry=name,
            bundled=False,
            declaration=SimpleNamespace(help=()),
        )
        for name in names
    ]

    with (
        patch.object(_register, "_resolve_plugins", lambda: manifests),
        patch.object(_register.importlib, "import_module", fake_import),
    ):
        result = _register.register_plugins(dispatcher, _compile)  # type: ignore[arg-type]

    return result, dispatcher.routers


def _compile(routes: object) -> SimpleNamespace:
    """假编译器：把路由清单原样裹进一只待挂对象"""
    return SimpleNamespace(compiled=routes)


def _plugin(name: str = "Fake", **fields: object) -> SimpleNamespace:
    """拼一只假插件模块，入口类按交出的字段回话

    - 关键字参数按 PluginContract 字段名交：loops、actions、subscriptions
    - 来源声明带一段 sample/value 字段，订阅 covers 必须逐项落在声明字段里才过校验
    - 路由清单默认交一条，标注可换自定义谓词与处理函数
    - 入口类的所属模块名对齐假模块，装载侧据此认出它定义在本模块
    """
    routes = fields.get("routes", (MessageRoute(_never, _handle),))
    entry = type(
        "FakePlugin",
        (BasePlugin,),
        {
            "contract": lambda self: PluginContract(
                source=SourceDeclaration(
                    title=name,
                    sections=(
                        SectionSpec(
                            section="sample",
                            title="样例",
                            fields=(
                                FieldSpec(
                                    section="sample",
                                    key="value",
                                    value_type=str,
                                    default="",
                                    label="值",
                                    desc="",
                                ),
                            ),
                        ),
                    ),
                ),
                routes=routes,
                loops=fields.get("loops", ()),
                actions=fields.get("actions", ()),
                subscriptions=fields.get("subscriptions", ()),
            ),
        },
    )
    entry.__module__ = name
    return SimpleNamespace(__name__=name, Plugin=entry)


def _bare_module(name: str = "Bare", **extra: object) -> SimpleNamespace:
    """拼一只没有入口类的假插件模块"""
    return SimpleNamespace(__name__=name, **extra)


async def _say(principal: object, text: str) -> None:
    """占位的外发出口，测试里说话不碰真端口"""
    await asyncio.sleep(0)


_CAPABILITY = CapabilityCall(say=_say)  # 召唤插件时交出去的那份交代


def _sub(run: object, moment: Moment = Moment.ENGINE_STARTING) -> EventSubscription:
    """一条指定时机的订阅

    - 只有应用时机带覆盖项，启动与停机交空元组
    """
    covers = (ConfigRef("sample", "value"),) if moment == Moment.CONFIG_APPLIED else ()
    return EventSubscription(moment, covers, run)  # type: ignore[arg-type]


def _names(subscriptions: tuple[EventSubscription, ...]) -> dict[Moment, list[str]]:
    """把交出的协程换成名字看，装载侧包过一层，比对原对象没意义"""
    names: dict[Moment, list[str]] = {}
    for item in subscriptions:
        names.setdefault(item.moment, []).append(item.run.__name__)
    return names


class TestCollectBackgrounds(unittest.TestCase):
    """回归点 1/2/3/7"""

    def test_declared_hooks_returned_with_report(self) -> None:
        """声明了常驻协程与时机订阅的插件一并交出，并进成功报告"""
        modules = {
            "ai": _plugin(
                loops=(_noop,),
                subscriptions=(
                    EventSubscription(
                        Moment.CONFIG_APPLIED,
                        (ConfigRef("sample", "value"),),
                        _noop,
                    ),
                ),
            )
        }

        (report, hooks, _, subscriptions), routers = _register_modules(modules, ["ai"])

        self.assertEqual([hook.__wrapped__ for hook in hooks], [_noop])
        self.assertEqual(_names(subscriptions), {Moment.CONFIG_APPLIED: ["_noop"]})
        self.assertEqual([(m.name, e) for m, e in report], [("ai", None)])
        self.assertEqual(len(routers), 1)
        self.assertEqual(len(routers[0].compiled), 1)

    def test_entry_class_missing_skips_hooks(self) -> None:
        """没交入口类的插件记失败且不交出协程"""
        modules = {"bad": _bare_module(loops=(_noop,)), "good": _plugin()}

        (report, hooks, _, subscriptions), routers = _register_modules(
            modules, ["bad", "good"]
        )

        self.assertEqual(hooks, ())
        self.assertEqual(subscriptions, (), "没交入口类的插件不该交出时机订阅")
        self.assertEqual(len(routers), 1)
        self.assertIsInstance(report[0][1], PluginEntryError)
        self.assertIsNone(report[1][1])

    def test_legacy_router_not_mounted(self) -> None:
        """模块里只有 router 而没有入口类即记失败"""
        modules = {"bad": _bare_module(router=object()), "good": _plugin()}

        (report, hooks, _, subscriptions), routers = _register_modules(
            modules, ["bad", "good"]
        )

        self.assertIsInstance(report[0][1], PluginEntryError)
        self.assertIsNone(report[1][1])
        self.assertEqual(hooks, ())
        self.assertEqual(subscriptions, ())
        self.assertEqual(len(routers), 1)

    def test_module_missing_kinds(self) -> None:
        """插件本身缺席与内部缺依赖记成两种异常"""
        modules = {
            "gone": ModuleNotFoundError("No module named 'gone'"),
            "deps": ModuleNotFoundError("No module named 'numpy'"),
            "good": _plugin(),
        }

        (report, _, _, _), _ = _register_modules(modules, ["gone", "deps", "good"])

        self.assertIsInstance(report[0][1], PluginMissingError)
        self.assertIsInstance(report[1][1], PluginDependencyError)
        self.assertIsNone(report[2][1])

    def test_non_callable_member_dropped(self) -> None:
        """声明里混进非 callable 只丢该成员"""
        modules = {"ai": _plugin(loops=(_noop, "拼错了"))}

        (_, hooks, _, subscriptions), _ = _register_modules(modules, ["ai"])

        self.assertEqual([hook.__wrapped__ for hook in hooks], [_noop])
        self.assertEqual(subscriptions, ())

    def test_bad_shape_reported_and_excluded(self) -> None:
        """backgrounds 不是列表或元组即记失败，协程不收"""
        modules = {
            "bad": _plugin(loops=_noop),
            "good": _plugin(loops=(_noop,)),
        }

        (report, hooks, _, subscriptions), routers = _register_modules(
            modules, ["bad", "good"]
        )

        self.assertEqual([hook.__wrapped__ for hook in hooks], [_noop])
        self.assertEqual(subscriptions, ())
        self.assertEqual(len(routers), 1)
        self.assertEqual([m.name for m, _ in report], ["bad", "good"])
        self.assertIsInstance(report[0][1], PluginLoadError)
        self.assertIsNone(report[1][1])

    def test_undeclared_plugin_yields_empty(self) -> None:
        """未声明常驻协程的插件照常注册，协程为空"""
        modules = {"help": _plugin()}

        (report, hooks, handlers, subscriptions), _ = _register_modules(
            modules, ["help"]
        )

        self.assertEqual(hooks, ())
        self.assertEqual(subscriptions, ())
        self.assertEqual(handlers, ())
        self.assertEqual([(m.name, e) for m, e in report], [("help", None)])

    def test_declared_queued_actions_returned(self) -> None:
        """回归点 8：声明了任务处理的插件交出处理清单"""
        declared = QueuedAction(kind="ai.chat", run=_handle)
        modules = {"ai": _plugin(actions=(declared,)), "help": _plugin()}

        (_, _, handlers, _), _ = _register_modules(modules, ["ai", "help"])

        self.assertEqual(handlers, (declared,))

    def test_subscriptions_keep_declaration_order(self) -> None:
        """回归点 9：时机订阅按声明顺序交出，同组不重排

        - 形态非法的整条插件记失败，一条订阅不收
        """
        second = _plugin(
            subscriptions=(
                EventSubscription(Moment.ENGINE_STARTING, (), _handle),
                EventSubscription(Moment.ENGINE_STARTING, (), _noop),
            )
        )
        modules = {
            "bad": _plugin(subscriptions=_noop),
            "ai": _plugin(
                subscriptions=(
                    EventSubscription(
                        Moment.CONFIG_APPLIED, (ConfigRef("sample", "value"),), _noop
                    ),
                )
            ),
            "other": second,
        }

        (report, _, _, subscriptions), _ = _register_modules(
            modules, ["ai", "other", "bad"]
        )

        self.assertEqual(_names(subscriptions)[Moment.CONFIG_APPLIED], ["_noop"])
        self.assertEqual(
            _names(subscriptions)[Moment.ENGINE_STARTING],
            ["_handle", "_noop"],
        )
        self.assertIsInstance(report[2][1], PluginLoadError)

    def test_stop_subscription_collected(self) -> None:
        """停机时机的订阅照常收起，覆盖项为空元组"""
        modules = {"ai": _plugin(subscriptions=(_sub(_noop, Moment.ENGINE_STOPPING),))}

        (_, _, _, subscriptions), _ = _register_modules(modules, ["ai"])

        self.assertEqual(_names(subscriptions), {Moment.ENGINE_STOPPING: ["_noop"]})

    def test_non_moment_entry_rejected(self) -> None:
        """时机清单里混进非订阅条目即整条插件记失败"""
        modules = {"alpha": _plugin(subscriptions=(_noop,)), "beta": _plugin()}

        (report, _, _, subscriptions), _ = _register_modules(modules, ["alpha", "beta"])

        self.assertEqual(subscriptions, ())
        self.assertIsInstance(report[0][1], PluginLoadError)
        self.assertIsNone(report[1][1])


class TestCapabilityGuards(unittest.IsolatedAsyncioTestCase):
    """注册点给路由与循环统一兜底"""

    def setUp(self) -> None:
        self.reported: list[tuple[Exception, str]] = []
        patcher = patch.object(
            _register._logger,
            "send_error",
            side_effect=lambda stage, exc: self.reported.append((exc, stage)),
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def _route(self, predicate, handler) -> MessageRoute:
        modules = {"ai": _plugin(routes=(MessageRoute(predicate, handler),))}
        (_, _, _, _), routers = _register_modules(modules, ["ai"])
        return routers[0].compiled[0]

    async def test_predicate_logic_error_left_unmatched(self) -> None:
        """谓词逻辑错记日志后回 False，这条消息不接管"""

        async def predicate(ctx: object) -> bool:
            raise ValueError("logic")

        route = self._route(predicate, _handle)

        self.assertFalse(await route.predicate(object()))
        self.assertEqual(len(self.reported), 1)

    async def test_predicate_network_error_reraised(self) -> None:
        """谓词遇连接错记日志后继续上抛"""

        async def predicate(ctx: object) -> bool:
            raise ConnectivityError()

        route = self._route(predicate, _handle)

        with self.assertRaises(ConnectivityError):
            await route.predicate(object())
        self.assertEqual(len(self.reported), 1)

    async def test_handler_logic_error_swallowed(self) -> None:
        """处理函数逻辑错记日志后吞掉，不给用户回话"""

        async def handler(raw: object, ctx: object) -> None:
            raise ValueError("logic")

        route = self._route(_never, handler)

        self.assertIsNone(await route.handler(object(), object()))
        self.assertEqual(len(self.reported), 1)

    async def test_handler_network_error_reraised(self) -> None:
        """处理函数遇网络错记日志后继续上抛"""

        async def handler(raw: object, ctx: object) -> None:
            raise NetworkError()

        route = self._route(_never, handler)

        with self.assertRaises(NetworkError):
            await route.handler(object(), object())

    async def test_loop_error_logged_and_ends(self) -> None:
        """常驻循环出错记日志后结束该协程，不重抛"""

        async def loop() -> None:
            raise NetworkError()

        modules = {"ai": _plugin(loops=(loop,))}
        (_, hooks, _, _), _ = _register_modules(modules, ["ai"])

        self.assertIsNone(await hooks[0]())
        self.assertEqual(len(self.reported), 1)


class TestEmptyAndAllFailed(unittest.TestCase):
    """回归点 11/12"""

    def test_no_records_returns_empty(self) -> None:
        """一条加载记录都没有时交回空四元组，不抛"""
        (report, hooks, handlers, subscriptions), routers = _register_modules({}, [])

        self.assertEqual((report, hooks, handlers, subscriptions), ([], (), (), ()))
        self.assertEqual(routers, [])

    def test_all_records_failed_raises(self) -> None:
        """有记录但全部失败时整体上抛"""
        with self.assertRaises(PluginsMissingError):
            _register_modules({"broken": _bare_module()}, ["broken"])


class _FakeAdapter:
    """只喂 _polling_task 需要的 start 协程、释放连接与外发端口"""

    def __init__(self) -> None:
        self.closed = 0
        self.interaction = SimpleNamespace(name="外发端口")
        self.platform = PlatformCode("tg")

    async def start(self) -> None:
        """让出一轮调度后结束本轮轮询"""
        await asyncio.sleep(0)

    async def close(self) -> None:
        """释放连接，记一笔次数"""
        self.closed += 1

    def is_link_failure(self, exc: BaseException) -> bool:
        """假适配器不判链路，异常一律不退避"""
        return False


class TestServiceRunsHooks(unittest.IsolatedAsyncioTestCase):
    """回归点 4/5"""

    async def test_hooks_start_and_cancel_with_polling(self) -> None:
        """轮询收尾即取消常驻协程，协程自己收到取消"""
        seen = {"ran": 0, "cancelled": False}

        async def hook() -> None:
            seen["ran"] += 1
            try:
                await asyncio.sleep(3600)
            except asyncio.CancelledError:
                seen["cancelled"] = True
                raise

        service = AdapterRuntime(
            _FakeAdapter(), _CAPABILITY, (hook,), dispatch_start=None
        )
        await service._polling_task()

        self.assertEqual(seen["ran"], 1, "常驻协程未随轮询启动")
        self.assertTrue(seen["cancelled"], "轮询退出未取消常驻协程")

    async def test_hook_crash_is_logged_not_raised(self) -> None:
        """协程抛错只落日志，不穿透到线程兜底"""
        sent: list[tuple[str, BaseException]] = []

        def _send_error(desc: str, exc: BaseException) -> None:
            sent.append((desc, exc))

        async def boom() -> None:
            raise ValueError("boom")

        service = AdapterRuntime(
            _FakeAdapter(), _CAPABILITY, (boom,), dispatch_start=None
        )
        with patch.object(service_module._logger, "send_error", new=_send_error):
            await service._polling_task()

        self.assertEqual(len(sent), 1, "协程异常应记录一次")
        self.assertIsInstance(sent[0][1], ValueError)

    async def test_no_hooks_still_releases_connection(self) -> None:
        """未声明协程时收尾路径照常释放连接"""
        adapter = _FakeAdapter()
        service = AdapterRuntime(adapter, _CAPABILITY)  # type: ignore[arg-type]
        await service._polling_task()

        self.assertEqual(adapter.closed, 1)


class TestServiceDispatchesStart(unittest.IsolatedAsyncioTestCase):
    """回归点 10"""

    async def test_start_dispatch_runs_before_polling(self) -> None:
        """引擎开跑前逐个跑订阅了它的件，交出的只有那份交代"""
        seen: list[object] = []

        class _OrderedAdapter(_FakeAdapter):
            async def start(self) -> None:
                seen.append("轮询开跑")

        async def dispatch_start(capability: CapabilityCall) -> bool:
            seen.append(capability)
            return True

        adapter = _OrderedAdapter()
        service = AdapterRuntime(
            adapter, _CAPABILITY, (), dispatch_start=dispatch_start
        )
        await service._polling_task()

        self.assertEqual(seen, [_CAPABILITY, "轮询开跑"])

    async def test_start_dispatch_failure_does_not_stop_polling(self) -> None:
        """启动派发回报失败时轮询照常开跑、收尾照常释放连接"""
        adapter = _FakeAdapter()

        async def dispatch_start(capability: CapabilityCall) -> bool:
            return False

        service = AdapterRuntime(adapter, _CAPABILITY, (), dispatch_start)
        await service._polling_task()

        self.assertEqual(adapter.closed, 1)


class TestServiceDispatchStartException(unittest.IsolatedAsyncioTestCase):
    """回归点 15：启动派发抛错仍关连接并派停机"""

    async def test_start_dispatch_exception_still_closes_adapter(self) -> None:
        adapter = _FakeAdapter()
        stopped: list[bool] = []

        async def dispatch_start(capability: CapabilityCall) -> bool:
            raise RuntimeError("start dispatch failed")

        async def dispatch_stop(capability: CapabilityCall) -> bool:
            stopped.append(True)
            return True

        service = AdapterRuntime(
            adapter,
            _CAPABILITY,
            dispatch_start=dispatch_start,
            dispatch_stop=dispatch_stop,
        )  # type: ignore[arg-type]

        with self.assertRaisesRegex(RuntimeError, "start dispatch failed"):
            await service._polling_task()

        self.assertEqual(adapter.closed, 1)
        self.assertTrue(service._idle_event.is_set())
        self.assertEqual(stopped, [True])

    async def test_polling_failure_still_runs_full_shutdown(self) -> None:
        class _BrokenAdapter(_FakeAdapter):
            async def start(self) -> None:
                raise RuntimeError("polling boom")

        adapter = _BrokenAdapter()
        stopped: list[bool] = []

        async def dispatch_start(capability: CapabilityCall) -> bool:
            return True

        async def dispatch_stop(capability: CapabilityCall) -> bool:
            stopped.append(True)
            return True

        service = AdapterRuntime(
            adapter,
            _CAPABILITY,
            dispatch_start=dispatch_start,
            dispatch_stop=dispatch_stop,
        )  # type: ignore[arg-type]

        with self.assertRaisesRegex(RuntimeError, "polling boom"):
            await service._polling_task()

        self.assertEqual(adapter.closed, 1)
        self.assertTrue(service._idle_event.is_set())
        self.assertEqual(stopped, [True])


class TestServiceDispatchesStop(unittest.IsolatedAsyncioTestCase):
    """回归点 13：停机时机在停常驻协程与关连接之前派出"""

    async def test_stop_dispatch_runs_before_loops_and_close(self) -> None:
        """收尾顺序为派停机 → 停常驻协程 → 关平台连接"""
        seen: list[str] = []

        class _OrderedAdapter(_FakeAdapter):
            async def close(self) -> None:
                seen.append("关连接")
                await super().close()

        async def hook() -> None:
            try:
                await asyncio.sleep(3600)
            finally:
                seen.append("停常驻")

        async def dispatch_start(capability: CapabilityCall) -> bool:
            return True

        async def dispatch_stop(capability: CapabilityCall) -> bool:
            seen.append("派停机")
            return True

        service = AdapterRuntime(
            _OrderedAdapter(),
            _CAPABILITY,
            (hook,),
            dispatch_start=dispatch_start,
            dispatch_stop=dispatch_stop,
        )
        await service._polling_task()

        self.assertEqual(seen, ["派停机", "停常驻", "关连接"])


class TestReloadRebuildsLoaded(unittest.TestCase):
    """回归点 14：注册入口按本次启用集重建已装实例表"""

    def test_disabled_plugin_dropped_and_enabled_reused(self) -> None:
        """二次注册后只剩本次启用集，既有实例复用"""
        modules = {"a": _plugin("a"), "b": _plugin("b")}
        manifests = [
            SimpleNamespace(
                name=name,
                module=name,
                entry=name,
                bundled=False,
                declaration=SimpleNamespace(help=()),
            )
            for name in ("a", "b")
        ]

        def fake_import(full: str) -> object:
            return modules[full.split(".", 1)[0]]

        _register._LOADED.clear()
        self.addCleanup(_register._LOADED.clear)
        with (
            patch.object(_register.importlib, "import_module", fake_import),
            patch.object(_register, "_resolve_plugins", lambda: list(manifests)),
        ):
            _register.register_plugins(FakeSink(), _compile)  # type: ignore[arg-type]
            first = _register._LOADED["a"]
            with patch.object(_register, "_resolve_plugins", lambda: manifests[:1]):
                _register.register_plugins(FakeSink(), _compile)  # type: ignore[arg-type]

        self.assertEqual(set(_register._LOADED), {"a"})
        self.assertIs(_register._LOADED["a"], first)


if __name__ == "__main__":
    unittest.main(verbosity=2)
