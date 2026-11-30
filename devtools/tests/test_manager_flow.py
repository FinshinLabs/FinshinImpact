"""BotManager 配置应用与关闭流程单元测试

- stdlib unittest，打桩网络层与子管理器，不触网
- 运行：python -m unittest tests.test_manager_flow -v
- 回归点 1：校验失败弹向导，保存重验直至通过并启动服务
- 回归点 2：关闭后保存事件被忽略，不再弹窗
- 回归点 3：并发保存去重，同一时刻只有一个应用任务
- 回归点 4：未预期异常经 catch_all 路由致命信号，不杀进程
- 回归点 5：信号彼此隔离，杜绝历史串扰事故
- 回归点 6：stop_polling 协程必须被 await
- 回归点 7：token 报错一律走致命通知退出，不弹配置向导
- 回归点 8：起轮询撞链路故障退避重试，非链路异常仍外抛
- 回归点 9：人设正文或主人变更后立即清掉会话与落盘记录
- 回归点 10：真重启那一路发一对起收窗信号，跳过重启不发
- 回归点 11：单类校验没过时内存退回盘上的可信值
"""

import asyncio
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, call, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from system.profile_env import set_profile  # noqa: E402

set_profile("tg.000000")

from adapter_presence import adapter_present  # noqa: E402
from aiogram.exceptions import TelegramNetworkError  # noqa: E402
from aiogram.methods import GetMe  # noqa: E402
from config_plan import TG_SOURCE, token_item  # noqa: E402

from bot._managers import BotManager, _apply, _settings  # noqa: E402
from bot._service import AdapterRuntime  # noqa: E402
from exceptions import ConfigOutputError  # noqa: E402
from finshin_sdk.contracts import CapabilityCall  # noqa: E402
from finshin_sdk.domain.config import ConfigPath, ConfigRef  # noqa: E402
from finshin_sdk.domain.ids import PlatformCode  # noqa: E402
from skin.messages import DialogMessage  # noqa: E402
from ui import gui_bridge  # noqa: E402
from utils.config import SourceSaveRequest  # noqa: E402
from utils.config.pending import PendingConfig  # noqa: E402
from utils.config.sources import SourceEntry, SourceKind  # noqa: E402

_ADAPTER_LOADED = adapter_present()

PROXY_ITEM = ConfigPath(source=TG_SOURCE, section="proxy", key="url")
PERSONA_ITEM = ConfigRef("chat", "persona")
RECORD_KEEP_ITEM = ConfigRef("data", "record_keep")


async def _say(principal: object, text: str) -> None:
    """占位的外发出口，测试里说话不碰真端口"""
    await asyncio.sleep(0)


_CAPABILITY = CapabilityCall(say=_say)  # 召唤插件时交出去的那份交代


class ManagerFlowTestBase(unittest.IsolatedAsyncioTestCase):
    """公共夹具

    - 隔离标志、信号接收者、子管理器
    """

    async def asyncSetUp(self) -> None:  # noqa: D102
        self.loop = asyncio.get_running_loop()
        self.manager = BotManager(self.loop)

        # 向导信号捕获
        self.force_events: list[dict] = []
        self._sig_force = gui_bridge.request_force_setup

        def _capture(errors: dict | None = None) -> None:
            self.force_events.append(errors or {})

        self._capture = _capture
        self._sig_force.connect(_capture, f"test-force-{self.id()}")
        self.addCleanup(lambda: self._sig_force._instance.disconnect(_capture))

        # 隔离跨用例残留标志
        self._old_pending = gui_bridge._is_shutdown_pending
        gui_bridge._is_shutdown_pending = False
        self.addCleanup(setattr, gui_bridge, "_is_shutdown_pending", self._old_pending)
        gui_bridge.shutdown_completed_event.clear()

        # 实例级打桩子管理器（不绑定 self）
        sm = self.manager._settings_manager
        vm = self.manager._service_manager

        patches = [
            patch.object(type(self.manager._initializer), "execute", new=AsyncMock()),
            patch.object(sm, "execute", new=AsyncMock()),
            patch.object(vm, "stop_service"),
            patch.object(_apply, "read_pending", return_value=None),
            patch.object(_apply, "write_pending"),
            patch.object(_apply, "clear_pending"),
            patch.object(
                _apply,
                "enabled_manifests",
                return_value=(SimpleNamespace(name="ai"),),
            ),
            patch.object(_apply, "bind_plugin_config"),
        ]
        sm.sources = (SourceEntry(SourceKind.PLUGIN, "ai", "AI", ()),)
        self.dispatch = AsyncMock(return_value=True)

        # 可控验证桩：按队列返回，失败时同步填 last_errors
        self.verify_results: list[bool] = []
        self.verify_calls = 0
        self.service_starts = {"n": 0}

        async def _fake_verify(**_kwargs) -> bool:
            self.verify_calls += 1
            ok = self.verify_results.pop(0) if self.verify_results else True
            if not ok:
                sm.last_errors = {PROXY_ITEM: "代理不通"}
            return ok

        async def _count_start() -> None:
            self.service_starts["n"] += 1

        patches += [
            patch.object(sm, "verify_connectivity", new=_fake_verify),
            patch.object(vm, "execute", new=_count_start),
            patch.object(vm, "dispatch", self.dispatch),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    async def _drain(self, times: int = 80) -> None:
        """给 loop 若干次调度机会"""
        for _ in range(times):
            await asyncio.sleep(0)


class TestSettingsLoad(unittest.IsolatedAsyncioTestCase):
    """配置加载与文件补齐的顺序"""

    async def test_loads_disk_before_seeding_source_files(self) -> None:
        """先装入盘上配置，再按声明模板补齐文件型正文"""
        seen: list[str] = []
        manager = _settings.SettingsManager(lambda: "")
        with (
            patch.object(_settings, "config_sources", return_value=()),
            patch.object(
                _settings, "ensure_config", side_effect=lambda _s: seen.append("schema")
            ),
            patch.object(
                _settings, "load_config", side_effect=lambda: seen.append("disk") or {}
            ),
            patch.object(
                _settings.config_manager,
                "load",
                side_effect=lambda _data: seen.append("memory"),
            ),
            patch.object(
                _settings,
                "ensure_source_files",
                side_effect=lambda _s: seen.append("files"),
            ),
        ):
            await manager.execute()

        self.assertEqual(seen, ["schema", "disk", "memory", "files"])


class TestApplyConfig(ManagerFlowTestBase):
    """回归点 1/3/11

    - 应用-弹窗-重验闭环
    """

    async def test_pending_dispatch_clears_after_success(self) -> None:
        """启动补派发成功后清待办，避免下次启动再跑一次"""
        pending = PendingConfig("dispatch", (PERSONA_ITEM,))
        with patch.object(_apply, "read_pending", return_value=pending):
            await self.manager._applier.apply_config()

        self.dispatch.assert_awaited_once_with(
            _apply.Moment.CONFIG_APPLIED, frozenset((PERSONA_ITEM,))
        )
        _apply.clear_pending.assert_called_once_with()

    async def test_failed_pending_dispatch_stays_for_retry(self) -> None:
        """启动补派发失败时保留待办"""
        pending = PendingConfig("dispatch", (PERSONA_ITEM,))
        self.dispatch.return_value = False
        with (
            patch.object(_apply, "read_pending", return_value=pending),
            patch.object(_apply.gui_bridge, "request_notice") as notice,
        ):
            await self.manager._applier.apply_config()

        _apply.clear_pending.assert_not_called()
        notice.emit.assert_called_once_with(
            _apply.CheckMessage.CONFIG_APPLY_FAILED, False
        )

    async def test_fail_then_source_then_verified_starts_service(self) -> None:
        """失败弹向导 → 单类保存 → 完成时启动服务"""
        self.verify_results = [False, True, True]

        await self.manager._applier.apply_config()

        self.assertEqual(len(self.force_events), 1, "失败应弹出一次向导")
        self.assertIn(PROXY_ITEM, self.force_events[0], "向导应携带字段错误")
        self.assertEqual(self.service_starts["n"], 0, "失败时不得启动服务")

        self.manager.on_config_source(SourceSaveRequest("plugin.ai", {}, write=False))
        await self._drain()

        self.assertEqual(self.verify_calls, 2, "保存后必须重新校验")
        self.assertEqual(self.service_starts["n"], 0, "单类保存不得启动服务")
        self.assertEqual(len(self.force_events), 1, "通过后不得再弹窗")

        self.manager.on_config_sources_verified({})
        await self._drain()
        self.assertEqual(self.verify_calls, 3, "完成时必须再校验")
        self.assertEqual(self.service_starts["n"], 1, "完成通过应启动服务")

    async def test_failed_source_round_reverts_memory(self) -> None:
        """单类没过要把内存退回盘上的可信值"""
        reloads = AsyncMock()
        with patch.object(self.manager._settings_manager, "execute", new=reloads):
            self.verify_results = [False]
            await self.manager._applier.apply_source(
                SourceSaveRequest("plugin.ai", {}, write=False)
            )
            self.assertEqual(reloads.await_count, 1, "没过要重载磁盘值")

    async def test_source_write_does_not_restart(self) -> None:
        """单类写盘成功只交回执，不启动服务"""
        candidate = {"plugin.ai.api": {"url": "http://b"}}
        with (
            patch.object(_apply, "load_config", return_value={}),
            patch.object(_apply, "merge_source_config", return_value=candidate),
            patch.object(_apply, "save_config") as save,
        ):
            await self.manager._applier.apply_source(
                SourceSaveRequest("plugin.ai", candidate, write=True)
            )
        save.assert_called_once_with(candidate)
        self.assertEqual(self.service_starts["n"], 0, "单类保存不得重启服务")

    async def test_verified_finish_forces_restart_with_same_fingerprint(self) -> None:
        """完成信号强制重启，普通全量校验仍按指纹跳过"""
        with patch.object(
            _apply.ConfigApplier, "get_config_func", return_value=("t", "p")
        ):
            await self.manager._applier.apply_config()
            self.assertEqual(self.service_starts["n"], 1, "首次校验应启动服务")

            self.manager.on_config_sources_verified({})
            await self._drain()
            self.assertEqual(self.service_starts["n"], 2, "完成必须强制重启一次")

            await self.manager._applier.apply_config()
            self.assertEqual(self.service_starts["n"], 2, "普通校验按指纹跳过重启")

    async def test_source_write_failure_reports_and_requests_setup(self) -> None:
        """写盘失败要回报单类结果并回向导"""
        done: list[tuple] = []
        signal = gui_bridge.config_source_done

        def capture(*args) -> None:
            done.append(args)

        signal.connect(capture, f"test-write-{self.id()}")
        self.addCleanup(signal._instance.disconnect, capture)
        candidate = {"plugin.ai.api": {"url": "http://b"}}
        with (
            patch.object(_apply, "load_config", return_value={}),
            patch.object(_apply, "merge_source_config", return_value=candidate),
            patch.object(
                _apply,
                "save_config",
                side_effect=ConfigOutputError(),
            ),
        ):
            await self.manager._applier.apply_source(
                SourceSaveRequest("plugin.ai", candidate, write=True)
            )
        self.assertEqual(done, [("plugin.ai", False, {}, None)])
        self.assertEqual(len(self.force_events), 1)
        self.assertEqual(self.service_starts["n"], 0)

    async def test_pending_write_failure_does_not_save_config(self) -> None:
        """待办戳没写成就不动配置，避免关窗后漏掉重启或派发"""
        done: list[tuple] = []
        signal = gui_bridge.config_source_done

        def capture(*args) -> None:
            done.append(args)

        signal.connect(capture, f"test-pending-write-{self.id()}")
        self.addCleanup(signal._instance.disconnect, capture)
        candidate = {"plugin.ai.api": {"url": "http://b"}}
        with (
            patch.object(_apply, "load_config", return_value={}),
            patch.object(_apply, "merge_source_config", return_value=candidate),
            patch.object(_apply, "write_pending", side_effect=OSError("disk")),
            patch.object(_apply, "save_config") as save,
        ):
            await self.manager._applier.apply_source(
                SourceSaveRequest("plugin.ai", candidate, write=True)
            )

        save.assert_not_called()
        self.assertEqual(done, [("plugin.ai", False, {}, None)])

    async def test_plugin_save_keeps_previous_restart_pending(self) -> None:
        """插件当场派发自己的改动，不吞掉适配器来源的重启待办"""
        previous = PendingConfig("restart", (PROXY_ITEM,))
        candidate = {"plugin.ai.data": {"record_keep": 31.0}}
        with (
            patch.object(_apply, "read_pending", return_value=previous),
            patch.object(_apply, "load_config", return_value={}),
            patch.object(_apply, "merge_source_config", return_value=candidate),
            patch.object(_apply, "save_config"),
            patch.object(_apply, "write_pending") as write,
        ):
            await self.manager._applier.apply_source(
                SourceSaveRequest(
                    "plugin.ai",
                    candidate,
                    write=True,
                    changed=frozenset((RECORD_KEEP_ITEM,)),
                )
            )

        self.dispatch.assert_awaited_once_with(
            _apply.Moment.CONFIG_APPLIED, frozenset((RECORD_KEEP_ITEM,))
        )
        combined = write.call_args_list[0].args[0]
        self.assertEqual(combined.action, "restart")
        self.assertEqual(set(combined.changed), {PROXY_ITEM, RECORD_KEEP_ITEM})
        self.assertEqual(write.call_args_list[1], call(previous))
        _apply.clear_pending.assert_not_called()

    async def test_finish_stamps_dispatch_before_restart(self) -> None:
        """重启前先落待派发戳，重启途中退出也能由下次启动补派发"""
        previous = PendingConfig("restart", (PROXY_ITEM,))
        self.manager._applier._pending_restart = True

        async def restart(**_kwargs) -> None:
            _apply.write_pending.assert_called_once()
            stamped = _apply.write_pending.call_args.args[0]
            self.assertEqual(stamped.action, "dispatch")
            self.assertEqual(stamped.changed, previous.changed)

        with (
            patch.object(_apply, "read_pending", return_value=previous),
            patch.object(
                self.manager._applier,
                "_restart_verified",
                new=AsyncMock(side_effect=restart),
            ),
            patch.object(_apply.gui_bridge, "config_finished") as finished,
        ):
            await self.manager._applier.finish_config()

        self.dispatch.assert_awaited_once_with(
            _apply.Moment.CONFIG_APPLIED, frozenset(previous.changed)
        )
        finished.emit.assert_called_once_with(True)

    async def test_finish_restart_failure_reports_and_keeps_pending(self) -> None:
        """重启失败不关面板，待办保留供下次重试"""
        previous = PendingConfig("restart", (PROXY_ITEM,))
        self.manager._applier._pending_restart = True
        with (
            patch.object(_apply, "read_pending", return_value=previous),
            patch.object(
                self.manager._applier,
                "_restart_verified",
                new=AsyncMock(side_effect=RuntimeError("重启失败")),
            ),
            patch.object(_apply.gui_bridge, "config_finished") as finished,
        ):
            await self.manager._applier.finish_config()

        self.assertTrue(self.manager._applier._pending_restart)
        self.dispatch.assert_not_awaited()
        finished.emit.assert_called_once_with(False)

    async def test_restart_wait_opens_once_and_closes_only_on_fault(self) -> None:
        """等待窗的开与关都由这一路信号说

        - 首次起服务不发这一路，指纹一致跳过重启也不发
        - 重启成功只起窗，收场交给就绪那条写进同一只窗
        - 半路报错才当场收窗，异常照原样交护栏
        """
        restarts: list[bool] = []
        signal = gui_bridge.service_restarting
        signal.connect(restarts.append, f"test-restart-{self.id()}")
        self.addCleanup(signal._instance.disconnect, restarts.append)

        with patch.object(
            _apply.ConfigApplier, "get_config_func", return_value=("t", "p")
        ):
            self.verify_results = [True]
            await self.manager._applier.apply_config()
            self.assertEqual(restarts, [], "首次起服务不起重启窗")
            self.assertEqual(self.service_starts["n"], 1)

            restarts.clear()
            self.verify_results = [True]
            await self.manager._applier.apply_config()
            self.assertEqual(restarts, [], "跳过重启不该起窗")
            self.assertEqual(self.service_starts["n"], 1)

        with patch.object(
            _apply.ConfigApplier, "get_config_func", return_value=("t2", "p")
        ):
            self.verify_results = [True]
            await self.manager._applier.apply_config()
            self.assertEqual(restarts, [True], "重启成功只起窗，不收窗")
            self.assertEqual(self.service_starts["n"], 2)

            restarts.clear()
            self.verify_results = [True]
            with (
                patch.object(
                    _apply.ConfigApplier, "get_config_func", return_value=("t3", "p")
                ),
                patch.object(
                    self.manager, "stop_service", side_effect=ConnectionError("停不掉")
                ),
                self.assertRaises(ConnectionError),
            ):
                await self.manager._applier.apply_config()
            self.assertEqual(restarts, [True, False], "半路报错当场收窗")
            self.assertEqual(self.service_starts["n"], 2, "报错那趟没起成新服务")

    async def test_ready_broadcast_follows_restart_wait(self) -> None:
        """重启起窗之后才广播就绪

        - 首次起服务那一路只报就绪，不报重启
        - 重启成功那一路报完就绪仍未收窗
        """
        seen: list[tuple[str, bool]] = []
        restarting = gui_bridge.service_restarting
        ready = gui_bridge.config_ready_changed

        def _mark_restarting(value: bool) -> None:
            seen.append(("重启窗", value))

        def _mark_ready(value: bool) -> None:
            seen.append(("就绪", value))

        restarting.connect(_mark_restarting, f"test-order-a-{self.id()}")
        ready.connect(_mark_ready, f"test-order-b-{self.id()}")
        self.addCleanup(restarting._instance.disconnect, _mark_restarting)
        self.addCleanup(ready._instance.disconnect, _mark_ready)

        with patch.object(
            _apply.ConfigApplier, "get_config_func", return_value=("t", "p")
        ):
            self.verify_results = [True]
            await self.manager._applier.apply_config()
            self.assertEqual(seen, [("就绪", False), ("就绪", True)], "首次不发重启窗")

        with patch.object(
            _apply.ConfigApplier, "get_config_func", return_value=("t2", "p")
        ):
            seen.clear()
            self.verify_results = [True]
            await self.manager._applier.apply_config()

        self.assertEqual(
            seen,
            [("就绪", False), ("重启窗", True), ("就绪", True)],
            "起窗之后才广播就绪，中间不收窗",
        )

    async def test_concurrent_saves_deduplicated(self) -> None:
        """校验挂起期间连续保存

        - 只跑一个应用任务
        """
        gate = asyncio.Event()

        async def _slow_verify(**_kwargs) -> bool:
            await gate.wait()
            return True

        with patch.object(
            self.manager._settings_manager, "verify_connectivity", new=_slow_verify
        ):
            self.manager.on_config_source(
                SourceSaveRequest("plugin.ai", {}, write=False)
            )
            await self._drain(5)
            self.manager.on_config_source(
                SourceSaveRequest("plugin.ai", {}, write=False)
            )
            self.manager.on_config_source(
                SourceSaveRequest("plugin.ai", {}, write=False)
            )
            await self._drain(5)

            gate.set()
            await self._drain()

        self.assertEqual(self.service_starts["n"], 0, "逐类保存去重后不得启动服务")


class TestProxyFaultVoidsLinkCycle(ManagerFlowTestBase):
    """回归点 10

    - 代理不通作废断连周期，配置问题只由向导说话
    - 连通已过的失败不碰链路账，引擎自身断线照旧播报
    """

    async def _resets_with(self, link_verified: bool) -> list[str]:
        """按连通判据跑一轮失败校验，返回链路账的作废原因"""
        sm = self.manager._settings_manager
        reasons: list[str] = []

        def _reset(reason: str) -> None:
            reasons.append(reason)

        async def _fail_verify(**_kwargs) -> bool:
            sm.last_errors = {PROXY_ITEM: "代理不通"}
            sm.link_verified = link_verified
            return False

        with (
            patch.object(sm, "verify_connectivity", new=_fail_verify),
            patch.object(_apply.link_report, "reset", _reset),
        ):
            await self.manager._applier.apply_config()

        self.assertEqual(len(self.force_events), 1, "失败应弹向导")
        return reasons

    async def test_proxy_not_verified_voids_the_cycle(self) -> None:
        self.assertEqual(await self._resets_with(link_verified=False), ["配置校验没过"])

    async def test_verified_link_keeps_the_cycle(self) -> None:
        self.assertEqual(await self._resets_with(link_verified=True), [])


class TestShutdownAfterDialog(ManagerFlowTestBase):
    """回归点 2

    - 关闭后不再弹窗
    """

    async def test_saved_ignored_after_shutdown(self) -> None:
        """向导已弹、用户点关闭 → 后续保存被忽略

        - 事件放行退出
        """
        self.verify_results = [False]
        await self.manager._applier.apply_config()
        self.assertEqual(len(self.force_events), 1)

        self.manager.on_shutdown_request()
        await self._drain()

        self.assertTrue(
            gui_bridge.shutdown_completed_event.is_set(), "关闭处理必须放行 GUI 退出"
        )

        self.manager.on_config_source(SourceSaveRequest("plugin.ai", {}, write=False))
        await self._drain()

        self.assertEqual(len(self.force_events), 1, "关闭后不得再弹向导")
        self.assertEqual(self.service_starts["n"], 0, "关闭后不得启动服务")


class TestShutdownCancel(ManagerFlowTestBase):
    """回归点 3

    - 取消关闭后必须恢复响应配置事件
    """

    async def test_cancel_restores_config_handling(self) -> None:
        """取消关闭后再保存配置应重新校验

        - 而非被永久忽略
        """
        self.verify_results = [False, False, True]

        # 进入关闭再取消
        self.manager.on_shutdown_request()
        await self._drain()
        self.manager.on_shutdown_cancelled()
        await self._drain()

        # 取消后保存配置：应正常重入校验
        self.manager.on_config_source(SourceSaveRequest("plugin.ai", {}, write=False))
        await self._drain()
        self.manager.on_config_source(SourceSaveRequest("plugin.ai", {}, write=False))
        await self._drain()
        self.manager.on_config_source(SourceSaveRequest("plugin.ai", {}, write=False))
        await self._drain()

        self.assertGreaterEqual(
            self.verify_calls, 1, "取消关闭后配置保存必须重新触发校验"
        )
        self.assertEqual(self.service_starts["n"], 0, "逐类保存不得启动服务")

        self.manager.on_config_sources_verified({})
        await self._drain()
        self.assertEqual(self.service_starts["n"], 1, "完成校验通过才启动服务")


class TestTokenFatal(ManagerFlowTestBase):
    """回归点 7

    - token 致命错弹窗退出，proxy 连带待复查不得误退
    """

    async def _capture_notices(self):
        """挂致命通知捕获，返回 (容器, 解除函数)"""
        notices: list[tuple[str, bool]] = []
        sig = gui_bridge.request_notice

        def _cap(msg: str = "", critical: bool = False) -> None:
            notices.append((msg, critical))

        sig.connect(_cap, f"test-token-fatal-{self.id()}")
        return notices, lambda: sig._instance.disconnect(_cap)

    @unittest.skipUnless(_ADAPTER_LOADED, "适配层未装载，凭证项用例跳过")
    async def test_token_error_emits_fatal_not_setup(self) -> None:
        """proxy 通而 token 错 → 致命通知，不弹向导不启服务"""
        notices, disconnect = await self._capture_notices()
        try:
            sm = self.manager._settings_manager

            async def _token_fail(**_kwargs) -> bool:
                sm.last_errors = {token_item(): "Token 无效"}
                return False

            with patch.object(sm, "verify_connectivity", new=_token_fail):
                await self.manager._applier.apply_config()

            self.assertEqual(len(notices), 1, "token 错应弹一次致命通知")
            self.assertTrue(notices[0][1], "致命通知应标记 critical")
            self.assertEqual(len(self.force_events), 0, "token 错不得弹向导")
            self.assertEqual(self.service_starts["n"], 0, "token 错不得启动服务")
        finally:
            disconnect()

    @unittest.skipUnless(_ADAPTER_LOADED, "适配层未装载，凭证项用例跳过")
    async def test_token_error_is_fatal_whatever_it_carries(self) -> None:
        """token 报错即致命，连带代理错也不走向导

        - 代理不通时那行待复查标注由聚合侧抹掉，进到这里即真测到过
        """
        notices, disconnect = await self._capture_notices()
        try:
            sm = self.manager._settings_manager

            async def _proxy_fail(**_kwargs) -> bool:
                sm.last_errors = {
                    PROXY_ITEM: "代理不通",
                    token_item(): "暂未检测",
                }
                return False

            with patch.object(sm, "verify_connectivity", new=_proxy_fail):
                await self.manager._applier.apply_config()

            self.assertEqual(len(notices), 1, "token 错一律走致命退出")
            self.assertEqual(len(self.force_events), 0, "致命退出不再弹向导")
        finally:
            disconnect()


class TestCommitFileConfig(ManagerFlowTestBase):
    """文件正文一次独立落盘

    - 正文与生效存档都写成才报成功
    - 正文变了才派发订阅，提示只写所选栏名
    - 派发失败留下待办，下次关面板继续重试
    """

    def _stage(
        self, applied: dict, *, write_ok: bool = True
    ) -> tuple[dict, object, object]:
        """把配置视图、两种提示窗与落盘状态换成可控值"""
        saved = {"v": applied["v"]}

        def _write(_item: ConfigRef, text: str) -> bool:
            if write_ok:
                saved["v"] = text
            return write_ok

        view = SimpleNamespace(
            read_applied=lambda _item: saved["v"],
            write_text=_write,
            template_text=lambda _item: "模板正文",
            stamp_template=lambda _item: None,
            field_label=lambda _item: "对话",
        )
        self.enterContext(patch.object(_apply, "config_view", return_value=view))
        notice = self.enterContext(patch.object(_apply.gui_bridge, "request_notice"))
        applied_notice = self.enterContext(
            patch.object(_apply.gui_bridge, "request_file_applied")
        )
        return saved, applied_notice, notice

    async def test_changed_body_dispatches_and_reports_source(self) -> None:
        """正文换版即派发，提示窗写所选栏名"""
        saved, applied_notice, _ = self._stage({"v": "旧正文"})
        root = Path("templates")

        await self.manager._applier.commit_file_config(
            "新正文", "面板内容", "plugin.ai", PERSONA_ITEM, root
        )

        self.assertEqual(saved["v"], "新正文")
        self.dispatch.assert_awaited_once_with(
            _apply.Moment.CONFIG_APPLIED, frozenset((PERSONA_ITEM,))
        )
        applied_notice.emit.assert_called_once_with(
            DialogMessage.FILE_APPLIED.format(label="面板内容")
        )

    async def test_same_body_does_not_dispatch(self) -> None:
        """正文与现在用的一样即只结清文件，不派发订阅"""
        saved, applied_notice, _ = self._stage({"v": "同一正文"})

        await self.manager._applier.commit_file_config(
            "同一正文", "文件内容", "plugin.ai", PERSONA_ITEM, None
        )

        self.assertEqual(saved["v"], "同一正文")
        self.dispatch.assert_not_awaited()
        applied_notice.emit.assert_called_once_with(
            DialogMessage.FILE_APPLIED.format(label="文件内容")
        )

    async def test_startup_commit_defers_dispatch_and_notice(self) -> None:
        """服务未起时静默落盘，待办留给启动后的应用流程"""
        saved, applied_notice, _ = self._stage({"v": "旧正文"})

        await self.manager._applier.commit_file_config(
            "新正文",
            "内置模板",
            "plugin.ai",
            PERSONA_ITEM,
            None,
            dispatch=False,
            notify=False,
        )

        self.assertEqual(saved["v"], "新正文")
        self.dispatch.assert_not_awaited()
        _apply.write_pending.assert_called_once()
        applied_notice.emit.assert_not_called()

    async def test_startup_commit_summarizes_one_notice(self) -> None:
        """复核期间记账不逐条弹，取走时合成一条汇总并清空"""
        saved, applied_notice, _ = self._stage({"v": "旧正文"})

        await self.manager._applier.commit_file_config(
            "新正文",
            "面板内容",
            "plugin.ai",
            PERSONA_ITEM,
            None,
            dispatch=False,
            notify=False,
            summarize=True,
        )
        await self.manager._applier.commit_file_config(
            "又一份",
            "文件内容",
            "plugin.ai",
            PERSONA_ITEM,
            None,
            dispatch=False,
            notify=False,
            summarize=True,
        )

        applied_notice.emit.assert_not_called()
        summary = self.manager._applier.take_startup_applied()
        self.assertEqual(
            summary,
            DialogMessage.FILES_APPLIED.format(lines="对话：面板内容\n对话：文件内容"),
        )
        self.assertIsNone(
            self.manager._applier.take_startup_applied(), "取走后不得重复上报"
        )

    async def test_write_failure_leaves_body(self) -> None:
        """主文件与生效存档没都写成即通知失败，正文不动"""
        saved, applied_notice, notice = self._stage({"v": "旧正文"}, write_ok=False)

        await self.manager._applier.commit_file_config(
            "新正文", "面板内容", "plugin.ai", PERSONA_ITEM, None
        )

        self.assertEqual(saved["v"], "旧正文")
        self.dispatch.assert_not_awaited()
        notice.emit.assert_called_once_with(
            DialogMessage.SETUP_FILE_CREATE_FAIL.format(label="对话"), False
        )
        applied_notice.emit.assert_not_called()

    async def test_failed_dispatch_keeps_pending_for_retry(self) -> None:
        """订阅派发失败即留下待办，不在本轮假报成功"""
        saved, applied_notice, notice = self._stage({"v": "旧正文"})
        self.dispatch.return_value = False

        await self.manager._applier.commit_file_config(
            "新正文", "面板内容", "plugin.ai", PERSONA_ITEM, None
        )

        self.assertEqual(saved["v"], "新正文")
        _apply.write_pending.assert_called_once()
        _apply.clear_pending.assert_not_called()
        notice.emit.assert_called_once_with(
            _apply.CheckMessage.CONFIG_APPLY_FAILED, False
        )
        applied_notice.emit.assert_not_called()


class TestFatalRouting(ManagerFlowTestBase):
    """回归点 4

    - 未预期异常经 catch_all 路由到致命通知，不上抛杀进程
    """

    async def test_start_guard_catches_unexpected(self) -> None:
        """初始化抛未知异常 → 致命通知发出

        - 协程正常返回
        """
        fatal_texts: list[tuple[str, bool]] = []
        sig = gui_bridge.request_notice

        def _cap(msg: str = "", critical: bool = False) -> None:
            fatal_texts.append((msg, critical))

        sig.connect(_cap, f"test-fatal-{self.id()}")
        try:
            with patch.object(
                self.manager._initializer,
                "execute",
                new=_raise_value_error,
            ):
                await self.manager.start()  # 不应抛出
            self.assertEqual(len(fatal_texts), 1, "未知异常应路由致命通知")
            self.assertTrue(fatal_texts[0][1], "未知异常应标记 critical")
        finally:
            sig._instance.disconnect(_cap)


async def _raise_value_error() -> None:
    """打桩

    - 模拟未知异常穿透初始化
    """
    raise ValueError("boom")


class TestSignalIsolation(unittest.TestCase):
    """回归点 5

    - emit 一个信号不得触发其他信号的槽（历史串扰）
    """

    def test_emit_does_not_cross_fire_other_signals(self) -> None:
        """Emit 单个信号只触达本信号的槽"""
        hits: list[str] = []
        sigs = {}

        def _probe(name: str):
            def _slot(*_a) -> None:
                hits.append(name)

            return _slot

        for sig_name in (
            "config_source",
            "request_shutdown",
            "request_force_setup",
            "request_exit",
            "request_notice",
        ):
            wrapper = getattr(gui_bridge, sig_name)
            sigs[sig_name] = wrapper
            wrapper.connect(_probe(sig_name), f"isolation-{sig_name}")

        try:
            sigs["config_source"].emit(None)
            self.assertEqual(hits, ["config_source"], "信号串扰（未隔离）")
        finally:
            for wrapper in sigs.values():
                try:
                    wrapper._instance.disconnect()
                except RuntimeError:
                    pass


class TestStopPollingIsAwaited(unittest.IsolatedAsyncioTestCase):
    """回归点 6

    - 适配器 stop 是协程，必须被 await
    - 停服只等引擎收尾，放行退出的旗不在这里挂
    """

    async def test_stop_awaits_stop_polling(self) -> None:
        """Stop 必须 await 适配器 stop 协程"""

        class FakeAdapter:
            def __init__(self) -> None:
                self.stop_called = asyncio.Event()

            async def stop(self) -> None:
                self.stop_called.set()

        adapter = FakeAdapter()
        service = AdapterRuntime(adapter, _CAPABILITY)  # type: ignore[arg-type]
        service._loop = asyncio.get_running_loop()

        class _FakeThread:
            @staticmethod
            def is_alive() -> bool:
                return True

        service._thread = _FakeThread()  # type: ignore[assignment]
        service._idle_event.set()  # 引擎线程已收尾
        gui_bridge.shutdown_completed_event.clear()

        service.stop()
        for _ in range(100):
            await asyncio.sleep(0)

        self.assertTrue(
            adapter.stop_called.is_set(),
            "适配器 stop 协程必须被真正 await",
        )
        self.assertFalse(
            gui_bridge.shutdown_completed_event.is_set(),
            "停服不等收尾就放行退出",
        )

    async def test_polling_exit_sets_idle_flag(self) -> None:
        """轮询协程退出即挂上收尾完成旗"""

        class _FakeAdapter:
            platform = PlatformCode("tg")

            async def start(self) -> None:
                raise RuntimeError("非链路故障")

            async def stop(self) -> None:
                pass

            async def close(self) -> None:
                pass

            def is_link_failure(self, exc: BaseException) -> bool:
                return False

        service = AdapterRuntime(_FakeAdapter(), _CAPABILITY)  # type: ignore[arg-type]

        with self.assertRaises(RuntimeError):
            await service._polling_task()

        self.assertTrue(service._idle_event.is_set(), "收尾没挂上完成旗")


class _FlakyAdapter:
    """按脚本抛错的假适配器

    - 只喂 _start_polling 需要的 start 协程与链路判定
    """

    def __init__(self, errors: list[Exception]) -> None:
        self._errors = errors
        self.calls = 0

    async def start(self) -> None:
        self.calls += 1
        if self._errors:
            raise self._errors.pop(0)

    def is_link_failure(self, exc: BaseException) -> bool:
        """假适配器自报链路判定：连不上才算，配置错不算"""
        return isinstance(exc, (OSError, TelegramNetworkError))


class TestHandshakeRetry(unittest.IsolatedAsyncioTestCase):
    """回归点 8

    - 起轮询的链路故障退避重试，不穿透成引擎线程异常
    """

    def _network_error(self) -> TelegramNetworkError:
        """构造一条链路族异常"""
        return TelegramNetworkError(method=GetMe(), message="offline")

    async def test_link_failure_retries_until_up(self) -> None:
        """断两次后起上：三次握手，协程正常返回"""
        adapter = _FlakyAdapter([self._network_error()] * 2)
        service = AdapterRuntime(adapter, _CAPABILITY)  # type: ignore[arg-type]
        with patch("bot._service._POLL_RETRY_DELAY", 0.0):
            await service._start_polling()
        self.assertEqual(adapter.calls, 3)

    async def test_non_link_error_propagates(self) -> None:
        """配置类异常不退避，照旧外抛给线程兜底"""
        adapter = _FlakyAdapter([ValueError("bad config")])
        service = AdapterRuntime(adapter, _CAPABILITY)  # type: ignore[arg-type]
        with patch("bot._service._POLL_RETRY_DELAY", 0.0):
            with self.assertRaises(ValueError):
                await service._start_polling()
        self.assertEqual(adapter.calls, 1)

    async def test_stop_event_ends_retry(self) -> None:
        """退避期间收到停服：立即收尾，不再握手"""
        adapter = _FlakyAdapter([self._network_error()])
        service = AdapterRuntime(adapter, _CAPABILITY)  # type: ignore[arg-type]
        task = asyncio.create_task(service._start_polling())
        await asyncio.sleep(0.2)
        service._stop_event.set()
        await asyncio.wait_for(task, timeout=2.0)
        self.assertEqual(adapter.calls, 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
