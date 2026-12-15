"""连接性检查的单元测试

- 校验轮只按适配器交的检查计划跑通道，缺席与去重行由计划直接给结论
- 网络轮只在计划输入变化、上轮连通未过或引擎断线时起，其余只跑本地
- 系统代理地址只计进用得到它的那几档
- 首轮全挂预热后重检一轮，单路档同样重检本路
"""

import sys
import unittest
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from system.profile_env import set_profile

set_profile("tg.000000")

from adapter_presence import adapter_present
from config_plan import (
    TG_SOURCE,
    adapter_sections,
    assemble_for_case,
    fake_adapter_parts,
    token_item,
)

from finshin_sdk.contracts import ConnectionPlanSpec, ProbeResult
from finshin_sdk.domain.config import ConfigPath
from finshin_sdk.domain.ids import SourceCode
from finshin_sdk.exceptions import ProbeTimeoutError
from utils.check import _verify as verify_mod
from utils.config import ProbeRecord, SourceEntry, SourceKind

_ADAPTER_LOADED = adapter_present()


def _errors():
    """取已装适配器的异常族"""
    from finshin_adapter_tg._internal import errors as mod

    return mod


def _plan_mod():
    """取已装适配器的检查计划件"""
    from finshin_adapter_tg import _plan

    return _plan


def _probe_mod():
    """取已装适配器的探测件，未装载即跳过"""
    from finshin_adapter_tg import _probe

    return _probe


def _proxy_item():
    """代理项身份由适配器交出"""
    return _probe_mod().proxy_item(TG_SOURCE)


def _mode_item():
    """代理模式项身份由适配器交出"""
    return _probe_mod().mode_item(TG_SOURCE)


_TYPE_ITEM = ConfigPath(source="plugin.ai", section="api", key="url")
_CFG_DEAD = "http://127.0.0.1:9999"
_CFG_ALIVE = "http://127.0.0.1:7890"


def _manager(get_token=lambda: "tok"):
    """装好一份带连通计划的 Telegram 来源"""
    from bot._managers._settings import SettingsManager

    manager = SettingsManager(get_token)
    manager.sources = (
        SourceEntry(
            SourceKind.ADAPTER,
            "tg",
            "Telegram",
            adapter_sections(),
            plan_specs=(ConnectionPlanSpec(_plan_mod().build_connection_plan, ()),),
        ),
    )
    return manager


@contextmanager
def _patched(
    mod,
    fake_check,
    *,
    mode="auto",
    cfg="",
    types=None,
    link_down=False,
    sys_box=None,
    sys_proxy=None,
):
    """统一打桩

    - 通道探测、结果文案、本地校验、系统代理、链路快照与重检预热
    - fake_check 按 (token, proxy) 返回错误字典，键为代理项或 token
    - sys_box 传入即 {"value": 地址} 盒子，现取现换用于测系统代理变化
    """
    local = ({"id": "local", "status": "ok", "detail": ""}, types or {})
    probe = _probe_mod()
    plan = _plan_mod()

    async def fake_run(
        identity: SourceCode, token: str, proxy: str, budget: float
    ) -> ProbeResult:
        errors = await fake_check(token, proxy)
        texts = {key: probe._describe(value) for key, value in errors.items()}
        accepted = probe.proxy_item(identity) not in errors
        return ProbeResult(
            accepted=accepted,
            field_errors=texts,
            effective=proxy if accepted and not texts else None,
        )

    def detected() -> str | None:
        return sys_box["value"] if sys_box is not None else sys_proxy

    report = SimpleNamespace(snapshot=lambda: SimpleNamespace(down=link_down))
    values = {"adapter.tg.proxy": {"mode": mode, "url": cfg}}
    with (
        patch.object(plan, "run_channel", fake_run),
        patch.object(mod, "local_row", return_value=local),
        patch.object(mod, "detect_system_proxy", detected),
        patch.object(mod, "link_report", report),
        patch.object(mod, "validate_types", return_value=types or {}),
        patch.object(mod.config_manager, "get_all", return_value=values),
        patch.object(verify_mod, "_RETRY_WARMUP", 0.0),
    ):
        yield


@unittest.skipUnless(_ADAPTER_LOADED, "适配层未装载，连接校验用例跳过")
class TestVerifyConnectivityAggregation(unittest.IsolatedAsyncioTestCase):
    """回归点

    - 自动档按配置→系统→直连解析与错误聚合
    - 免测判据由连通结论、引擎断线与计划输入共同把关
    """

    def setUp(self) -> None:
        """装配一次段表，通道计划按装配后的段名取输入"""
        assemble_for_case(self)

    async def test_source_save_reruns_same_record(self) -> None:
        """单类保存不拿启动指纹跳过本类检测"""
        calls = 0

        async def good(_token: str, _proxy: str) -> dict:
            nonlocal calls
            calls += 1
            return {}

        manager = _manager()
        record = ProbeRecord((("auto", "", ""),), "http://proxy")
        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, good):
            passed = await manager.verify_connectivity(
                selected_source="adapter.tg", probes={"adapter.tg": record}
            )
        self.assertTrue(passed)
        self.assertEqual(calls, 1)
        self.assertEqual(manager.resolved_proxy, "")
        self.assertIsNotNone(manager.last_probe)

    async def test_startup_reuses_record_without_network(self) -> None:
        """向导完成交来的同指纹记录只恢复通道，不发探测"""
        calls = 0

        async def dead(_token: str, _proxy: str) -> dict:
            nonlocal calls
            calls += 1
            return {
                _proxy_item(): _errors().ProxyConnectionRefusedError(proxy=_CFG_DEAD)
            }

        manager = _manager()
        record = ProbeRecord((("auto", "", ""),), "http://proxy")
        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, dead):
            passed = await manager.verify_connectivity(probes={"adapter.tg": record})
        self.assertTrue(passed)
        self.assertEqual(calls, 0)
        self.assertEqual(manager.resolved_proxy, "http://proxy")
        self.assertIsNone(manager.last_probe)

    async def test_startup_checks_all_local_fields(self) -> None:
        """普通启动的本地校验覆盖全部来源"""

        async def good(_token: str, _proxy: str) -> dict:
            return {}

        manager = _manager()
        mod = sys.modules["bot._managers._settings"]
        errors = {_TYPE_ITEM: "类型错误"}
        with _patched(mod, good, types=errors):
            passed = await manager.verify_connectivity()
            source = mod.local_row.call_args.kwargs["source"]
        self.assertFalse(passed)
        self.assertEqual(manager.last_errors, errors)
        self.assertEqual(source, "adapter.tg")

    async def test_all_channels_fail_aggregates(self) -> None:
        """自动档三路全不通

        - 聚合为一句跨路汇总
        - 尾句指向代理软件自查
        """
        mgr = _manager()

        async def dead(token: str, proxy: str) -> dict:
            return {
                _proxy_item(): _errors().ProxyConnectionRefusedError(proxy=_CFG_DEAD)
            }

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, dead, cfg=_CFG_DEAD):
            ok = await mgr.verify_connectivity()

        self.assertFalse(ok)
        self.assertIsNone(mgr.resolved_proxy)
        self.assertEqual(list(mgr.last_errors), [_proxy_item()])
        self.assertIn("均无法连通", mgr.last_errors[_proxy_item()])
        self.assertIn("代理软件", mgr.last_errors[_proxy_item()])

    async def test_fallback_direct_when_config_dead(self) -> None:
        """配置代理死、直连通

        - 生效通道=直连，net 残留清零
        """
        mgr = _manager()

        async def only_direct(token: str, proxy: str) -> dict:
            return (
                {}
                if not proxy
                else {
                    _proxy_item(): _errors().ProxyConnectionRefusedError(
                        proxy=_CFG_DEAD
                    )
                }
            )

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, only_direct, cfg=_CFG_DEAD):
            ok = await mgr.verify_connectivity()

        self.assertTrue(ok)
        self.assertEqual(mgr.resolved_proxy, "")
        self.assertEqual(mgr.last_errors, {})

    async def test_token_error_stops_channel_switch(self) -> None:
        """通道已通仅 token 无效

        - 不换道不聚合，原样上报
        """
        mgr = _manager()

        async def token_bad(token: str, proxy: str) -> dict:
            return {token_item(): _errors().TokenError()}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, token_bad, cfg="prox"):
            ok = await mgr.verify_connectivity()

        self.assertFalse(ok)
        self.assertIsNone(mgr.resolved_proxy)
        self.assertEqual(mgr.last_errors, {token_item(): "Token 无效"})

    async def test_single_candidate_keeps_original_error(self) -> None:
        """仅直连单候选不通

        - 代理留空且无系统代理
        - 保留原始网络错误文案，不跨路聚合
        """
        mgr = _manager()

        async def dead_direct(token: str, proxy: str) -> dict:
            return {_proxy_item(): _errors().DirectTimeoutError()}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, dead_direct):
            ok = await mgr.verify_connectivity()

        self.assertFalse(ok)
        self.assertIsNone(mgr.resolved_proxy)
        self.assertIn("直连超时", mgr.last_errors[_proxy_item()])
        self.assertNotIn("均无法连通", mgr.last_errors[_proxy_item()])
        self.assertIn("代理软件", mgr.last_errors[_proxy_item()])

    async def test_network_and_type_errors_merged(self) -> None:
        """连通性与类型错误合并上报

        - 网络项在前、类型项在后
        """
        mgr = _manager()

        async def net_fail(token: str, proxy: str) -> dict:
            return {_proxy_item(): _errors().ProxySchemeError(scheme="https")}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, net_fail, cfg="prox", types={_TYPE_ITEM: "类型应为 float"}):
            ok = await mgr.verify_connectivity()

        self.assertFalse(ok)
        self.assertEqual(
            list(mgr.last_errors),
            [_proxy_item(), _TYPE_ITEM],
            "错误顺序应为网络在前、类型在后",
        )

    async def test_unchanged_params_run_local_only(self) -> None:
        """计划输入未变的二次校验只跑本地

        - 免测轮不联网，也不发整表帧
        """
        from unittest.mock import MagicMock

        from utils.network import FrameKey

        mgr = _manager()
        probes: list[str] = []

        async def alive(token: str, proxy: str) -> dict:
            probes.append(proxy)
            return {}

        frames: list[dict] = []
        bridge = MagicMock()
        bridge.verify_progress.emit.side_effect = frames.append

        mod = sys.modules["bot._managers._settings"]
        with (
            _patched(mod, alive, cfg=_CFG_ALIVE),
            patch.object(mod, "gui_bridge", bridge),
        ):
            self.assertTrue(await mgr.verify_connectivity())
            self.assertTrue(probes, "首轮应联网探测")
            probes.clear()
            frames.clear()
            self.assertTrue(await mgr.verify_connectivity())

        self.assertEqual(probes, [], "计划输入没变不该再联网")
        self.assertEqual(
            [f for f in frames if FrameKey.ROWS in f],
            [],
            "免测轮不发整表帧",
        )
        self.assertEqual(len(frames), 1, "免测轮只发结论帧")

    async def test_token_change_not_a_network_round(self) -> None:
        """只换 token 不单点复查通道

        - token 不进计划输入，未变即免测
        """
        getter = {"token": "tok1"}
        mgr = _manager(lambda: getter["token"])
        probes: list[str] = []

        async def alive(token: str, proxy: str) -> dict:
            probes.append(token)
            return {}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, alive, cfg=_CFG_ALIVE):
            self.assertTrue(await mgr.verify_connectivity())
            getter["token"] = "tok2"
            probes.clear()
            self.assertTrue(await mgr.verify_connectivity())

        self.assertEqual(probes, [], "token 变动不该起联网轮")

    async def test_type_error_alone_keeps_local_only(self) -> None:
        """上轮只报本地类型错时保持免测

        - 计划输入没变且连通已过，类型错走免测轮复查
        """
        mgr = _manager()
        probes: list[str] = []

        async def alive(token: str, proxy: str) -> dict:
            probes.append(proxy)
            return {}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, alive, types={_TYPE_ITEM: "类型应为 float"}):
            self.assertFalse(await mgr.verify_connectivity())
            self.assertTrue(probes, "首轮应联网探测")
            self.assertIsNotNone(mgr.resolved_proxy, "直连通了应记下生效通道")
            self.assertTrue(mgr.link_verified, "通道探通即连通已过，本地类型错不牵连")
            probes.clear()
            self.assertFalse(await mgr.verify_connectivity())

        self.assertEqual(probes, [], "只有类型错时不该重联网")

    async def test_proxy_error_forces_network_retest(self) -> None:
        """上轮代理不通作废免测

        - 连通判据没立起，计划输入没变也要重探
        """
        mgr = _manager()
        probes: list[str] = []
        reach = {"ok": False}

        async def dead_then_alive(token: str, proxy: str) -> dict:
            probes.append(proxy)
            return (
                {}
                if reach["ok"]
                else {
                    _proxy_item(): _errors().ProxyConnectionRefusedError(
                        proxy=_CFG_DEAD
                    )
                }
            )

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, dead_then_alive, cfg=_CFG_DEAD):
            self.assertFalse(await mgr.verify_connectivity())
            self.assertIsNone(mgr.resolved_proxy, "全挂时不该记下生效通道")
            self.assertFalse(mgr.link_verified, "全挂即连通未过")
            probes.clear()
            reach["ok"] = True
            self.assertTrue(await mgr.verify_connectivity())
            self.assertTrue(mgr.link_verified, "重探通后连通判据立起")

        self.assertTrue(probes, "上轮不通不该免测")

    async def test_link_down_vetoes_local_only(self) -> None:
        """引擎正断线时作废免测

        - 计划输入一字未改、上轮连通也过了，仍要重探一轮
        """
        mgr = _manager()
        probes: list[str] = []

        async def alive(token: str, proxy: str) -> dict:
            probes.append(proxy)
            return {}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, alive, cfg=_CFG_ALIVE):
            self.assertTrue(await mgr.verify_connectivity())
            probes.clear()

        with _patched(mod, alive, cfg=_CFG_ALIVE, link_down=True):
            self.assertTrue(await mgr.verify_connectivity())

        self.assertTrue(probes, "断连周期在途时不该只跑本地")

    async def test_sys_proxy_change_forces_network_retest(self) -> None:
        """系统代理地址一变作废免测

        - 自动档用得到注册表那一项，开关一拨旧结论就不作数
        """
        mgr = _manager()
        sys_box = {"value": _CFG_ALIVE}
        probes: list[str] = []

        async def alive(token: str, proxy: str) -> dict:
            probes.append(proxy)
            return {}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, alive, sys_box=sys_box):
            self.assertTrue(await mgr.verify_connectivity())
            self.assertTrue(mgr.link_verified, "首轮探通即连通已过")
            probes.clear()
            sys_box["value"] = None
            self.assertTrue(await mgr.verify_connectivity())

        self.assertTrue(probes, "系统代理消失属计划输入变了")


@unittest.skipUnless(_ADAPTER_LOADED, "适配层未装载，代理档位用例跳过")
class TestProxyModeFlow(unittest.IsolatedAsyncioTestCase):
    """回归点

    - 单路档只探选定通道，失败不跨路聚合
    - 每种档位首轮全挂都等待预热后重检一轮
    - 重检轮开场重发整表，待测行刷回检测中并带头部重测提示
    - 代理行被隐藏的档位，网络错标在看得见的代理模式行上
    - 用不到系统代理的档位，其地址变化不作废免测
    """

    def setUp(self) -> None:
        """装配一次段表，配置读写走装配后的段名"""
        assemble_for_case(self)

    async def test_single_cfg_probes_only_config(self) -> None:
        """仅配置代理档不探直连"""
        mgr = _manager()
        seen: list[str] = []

        async def probe(token: str, proxy: str) -> dict:
            seen.append(proxy)
            return {}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, probe, mode="cfg", cfg=_CFG_DEAD):
            ok = await mgr.verify_connectivity()

        self.assertTrue(ok)
        self.assertEqual(seen, [_CFG_DEAD], "单路配置档不得探测直连")
        self.assertEqual(mgr.resolved_proxy, _CFG_DEAD)

    async def test_single_cfg_fail_reports_own_error(self) -> None:
        """单路失败只回本路错，不跨路聚合"""
        mgr = _manager()
        calls = {"n": 0}

        async def dead(token: str, proxy: str) -> dict:
            calls["n"] += 1
            return {
                _proxy_item(): _errors().ProxyConnectionRefusedError(proxy=_CFG_DEAD)
            }

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, dead, mode="cfg", cfg=_CFG_DEAD):
            ok = await mgr.verify_connectivity()

        self.assertFalse(ok)
        self.assertEqual(calls["n"], 2, "单路配置档也重检一轮")
        self.assertIn("无法连接到代理服务器", mgr.last_errors[_proxy_item()])
        self.assertNotIn("均无法连通", mgr.last_errors[_proxy_item()])

    async def test_single_direct_fail_retries(self) -> None:
        """仅直连档首轮失败同样重检

        - TUN 内核冷启动可能只卡住首探
        """
        mgr = _manager()
        calls = {"n": 0}

        async def cold_start(token: str, proxy: str) -> dict:
            calls["n"] += 1
            if calls["n"] == 1:
                return {_proxy_item(): _errors().DirectTimeoutError()}
            return {}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, cold_start, mode="direct", cfg=_CFG_DEAD):
            ok = await mgr.verify_connectivity()

        self.assertTrue(ok, "重检轮通过即算数")
        self.assertEqual(calls["n"], 2, "直连档应重检一轮")
        self.assertEqual(mgr.resolved_proxy, "")

    async def test_sys_mode_absent_no_probe(self) -> None:
        """选系统代理但注册表无地址，缺席不发探测"""
        mgr = _manager()
        calls = {"n": 0}

        async def probe(token: str, proxy: str) -> dict:
            calls["n"] += 1
            return {}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, probe, mode="sys", cfg=""):
            ok = await mgr.verify_connectivity()

        self.assertFalse(ok)
        self.assertEqual(calls["n"], 0, "缺席单路不应发探测")
        self.assertIn("系统代理未开启", mgr.last_errors[_mode_item()])

    async def test_auto_fail_then_retry_passes(self) -> None:
        """自动档首轮全挂，重检轮通过即算数"""
        mgr = _manager()
        cfg_calls = {"n": 0}

        async def flaky(token: str, proxy: str) -> dict:
            if not proxy:
                return {_proxy_item(): _errors().DirectTimeoutError()}
            cfg_calls["n"] += 1
            return {_proxy_item(): ProbeTimeoutError()} if cfg_calls["n"] <= 1 else {}

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, flaky, cfg=_CFG_DEAD):
            ok = await mgr.verify_connectivity()

        self.assertTrue(ok, "重检轮应通过")
        self.assertEqual(cfg_calls["n"], 2, "配置通道恰在两轮的第二次通过")

    async def test_auto_retry_both_fail(self) -> None:
        """自动档两轮皆败才定性失败"""
        mgr = _manager()
        calls = {"n": 0}

        async def dead(token: str, proxy: str) -> dict:
            calls["n"] += 1
            return {
                _proxy_item(): _errors().ProxyConnectionRefusedError(proxy=_CFG_DEAD)
            }

        mod = sys.modules["bot._managers._settings"]
        with _patched(mod, dead, cfg=_CFG_DEAD):
            ok = await mgr.verify_connectivity()

        self.assertFalse(ok)
        self.assertEqual(calls["n"], 4, "两轮各两通道")
        self.assertIn("均无法连通", mgr.last_errors[_proxy_item()])


class TestEnumFieldValidation(unittest.TestCase):
    """回归点

    - 枚举字段非法值检出，合法值放行
    """

    def test_bad_mode_flagged(self) -> None:
        """模式值不在选项表即报错"""
        from dataclasses import replace

        from bot._managers._config_sources import config_sources
        from utils.config import _assemble
        from utils.config._schema import build_schema
        from utils.config._validator import validate_types

        with fake_adapter_parts():
            table = _assemble(config_sources())
        proxy_tab = build_schema(table)[0]
        mode_field = next(f for f in proxy_tab.fields if f.key == "mode")
        schema = [replace(proxy_tab, fields=[mode_field])]
        values = {"adapter.tg.proxy": {"mode": "tun"}}
        self.assertIn(proxy_tab.path_of(mode_field), validate_types(schema, values))
        self.assertEqual(
            validate_types(schema, {"adapter.tg.proxy": {"mode": "sys"}}), {}
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
