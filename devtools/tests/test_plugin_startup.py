"""启动结算编排的单元测试

- 判定纯实测：pip 包、资源与下载件逐项查盘，出补装计划
- 计划为空即免结算，进度窗一次都不开
- 补装只喂实测缺失项，只装不删
- 在场范围按启用集与随包表定，没保存过选择的实例也含随包插件
- 失败项命中哪个插件就禁用哪个，命中不了全禁，禁用不动已装库
- 下载件失手同样按工具名禁用所属插件
"""

import sys
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.contracts import (
    PluginDeclaration,
    PluginManifestDTO,
    ToolSpec,
)
from services.env_setup import deps_startup
from ui._guide import _startup


def _manifest(
    name: str,
    deps: tuple[str, ...] = (),
    assets: tuple[str, ...] = (),
    tools: tuple[ToolSpec, ...] = (),
) -> PluginManifestDTO:
    """造一份启动结算要读的加载记录"""
    return PluginManifestDTO(
        name=name,
        deps=deps,
        declaration=PluginDeclaration(
            title=name, summary=name, assets=assets, tools=tools
        ),
    )


_FFMPEG = ToolSpec(
    name="ffmpeg",
    url="https://example.invalid/tools/ffmpeg.zip",
    sha256="0" * 64,
    archive="zip",
    member="bin/ffmpeg",
    exe="ffmpeg",
)
_WEB = _manifest(
    "webshot",
    ("markdown==3.10.2", "playwright==1.62.0"),
    ("playwright chromium-headless-shell",),
    (_FFMPEG,),
)
_AI = _manifest("ai")

_PATCHED = {
    _startup: (
        "is_pin_installed",
        "is_asset_installed",
        "install_deps",
        "install_assets",
        "install_tools",
        "is_tool_installed",
        "dev_mode",
        "run_with_progress",
        "show_popup",
    ),
    deps_startup: (
        "load_manifests",
        "load_instance_enabled",
        "save_state",
        "state_path_of",
        "catalog_digest",
        "settle_disabled",
    ),
}


class _StartupBase(unittest.TestCase):
    """把结算模块的协作方全部换成 mock"""

    def setUp(self) -> None:
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.m: dict[str, MagicMock] = {}
        for module, names in _PATCHED.items():
            for name in names:
                self.m[name] = self.stack.enter_context(patch.object(module, name))
        self.m["load_manifests"].return_value = [_AI, _WEB]
        self.m["load_instance_enabled"].return_value = frozenset({"webshot"})
        self.m["dev_mode"].return_value = False
        self.m["is_pin_installed"].return_value = True
        self.m["is_asset_installed"].return_value = True
        self.m["is_tool_installed"].return_value = True
        self.m["install_tools"].return_value = []


class TestCollectMissing(_StartupBase):
    """补装计划收集"""

    def test_all_present_plan_empty(self) -> None:
        """包与资源实测全齐，计划为空"""
        self.assertEqual(_startup._collect_missing("AAAA"), [])

    def test_missing_pin_planned(self) -> None:
        """只把实测缺失的 pin 列入计划"""
        self.m["is_pin_installed"].side_effect = lambda pin: pin == "markdown==3.10.2"

        plan = _startup._collect_missing("AAAA")

        self.assertEqual(plan, [("webshot", ["playwright==1.62.0"], [], [])])

    def test_missing_asset_planned(self) -> None:
        """资源探活落空即列入计划"""
        self.m["is_asset_installed"].return_value = False

        plan = _startup._collect_missing("AAAA")

        self.assertEqual(
            plan, [("webshot", [], ["playwright chromium-headless-shell"], [])]
        )

    def test_missing_tool_planned(self) -> None:
        """下载件探活落空即列入计划"""
        self.m["is_tool_installed"].side_effect = lambda spec: spec != _FFMPEG

        plan = _startup._collect_missing("AAAA")

        self.assertEqual(plan, [("webshot", [], [], [_FFMPEG])])

    def test_bundled_plugin_always_checked(self) -> None:
        """启用集为空也覆盖随包插件的缺失"""
        self.m["load_instance_enabled"].return_value = frozenset()
        bundled = _manifest("help", ("foo==1.0",))
        self.m["load_manifests"].return_value = [bundled]
        self.m["is_pin_installed"].return_value = False

        plan = _startup._collect_missing("AAAA")

        self.assertEqual(plan, [("help", ["foo==1.0"], [], [])])

    def test_never_saved_state_keeps_bundled(self) -> None:
        """实例从没保存过勾选，随包插件的缺失照样列入计划"""
        self.m["load_instance_enabled"].return_value = None
        bundled = _manifest("help", ("foo==1.0",))
        self.m["load_manifests"].return_value = [bundled, _WEB]
        self.m["is_pin_installed"].return_value = False

        plan = _startup._collect_missing("AAAA")

        self.assertEqual(plan, [("help", ["foo==1.0"], [], [])])


class TestSettleRuntime(_StartupBase):
    """结算闸门"""

    def test_no_missing_never_opens_window(self) -> None:
        """什么都不缺就绝不弹结算窗"""
        _startup.settle_runtime("AAAA")

        self.m["run_with_progress"].assert_not_called()

    def test_missing_opens_window(self) -> None:
        """有缺失即起进度窗按计划补装"""
        self.m["is_pin_installed"].side_effect = lambda pin: pin == "markdown==3.10.2"
        self.m["run_with_progress"].return_value = []

        _startup.settle_runtime("AAAA")

        self.m["run_with_progress"].assert_called_once()

    def test_dev_mode_skips(self) -> None:
        """开发模式不自动装卸，恒免结算"""
        self.m["dev_mode"].return_value = True
        self.m["is_pin_installed"].return_value = False

        _startup.settle_runtime("AAAA")

        self.m["run_with_progress"].assert_not_called()

    def test_failure_disables_and_popups(self) -> None:
        """补装失败禁用命中插件并弹窗告知"""
        self.m["is_asset_installed"].return_value = False
        self.m["run_with_progress"].return_value = [
            "playwright chromium-headless-shell"
        ]
        self.m["catalog_digest"].return_value = "cat"

        _startup.settle_runtime("AAAA")

        self.m["save_state"].assert_called_once_with(
            self.m["state_path_of"].return_value, [], "cat"
        )
        self.m["show_popup"].assert_called_once()


class TestInstallMissing(_StartupBase):
    """补装执行"""

    def test_installs_only_missing_items(self) -> None:
        """按计划逐插件补装，只喂缺失项"""
        plan = [("webshot", ["playwright==1.62.0"], ["playwright chromium"], [_FFMPEG])]
        self.m["install_deps"].return_value = []
        self.m["install_assets"].return_value = []
        self.m["install_tools"].return_value = []

        failed = _startup._install_missing(plan, None)

        self.assertEqual(failed, [])
        self.m["install_deps"].assert_called_once_with(["playwright==1.62.0"], None)
        self.m["install_assets"].assert_called_once_with(["playwright chromium"], None)
        self.m["install_tools"].assert_called_once_with([_FFMPEG], None)

    def test_tools_installed_after_assets(self) -> None:
        """计划里的下载件交给安装器，排在资源之后"""
        order: list[str] = []
        self.m["install_deps"].return_value = []
        self.m["install_assets"].side_effect = lambda *_: order.append("assets") or []
        self.m["install_tools"].side_effect = lambda *_: order.append("tools") or []
        plan = [("webshot", [], [], [_FFMPEG])]

        failed = _startup._install_missing(plan, None)

        self.assertEqual(failed, [])
        self.assertEqual(order, ["assets", "tools"])
        self.m["install_tools"].assert_called_once_with([_FFMPEG], None)

    def test_collects_failed_items(self) -> None:
        """两路失败项合并回传"""
        plan = [("webshot", ["a==1.0"], ["playwright chromium"], [_FFMPEG])]
        self.m["install_deps"].return_value = ["a==1.0"]
        self.m["install_assets"].return_value = ["playwright chromium"]
        self.m["install_tools"].return_value = ["ffmpeg"]

        failed = _startup._install_missing(plan, None)

        self.assertEqual(failed, ["a==1.0", "playwright chromium", "ffmpeg"])


class TestDisableFailed(_StartupBase):
    """失败禁用编排"""

    def setUp(self) -> None:
        super().setUp()
        self.m["catalog_digest"].return_value = "cat"

    def test_drops_plugin_matched_by_dep(self) -> None:
        """失败项命中某插件的依赖，只禁该插件并落盘剩余启用集"""
        self.m["load_instance_enabled"].return_value = frozenset({"webshot", "other"})
        other = _manifest("other", ("foo==1.0",))
        self.m["load_manifests"].return_value = [_AI, _WEB, other]

        dropped = deps_startup.disable_failed("AAAA", ["playwright==1.62.0"])

        self.assertEqual(dropped, ["webshot"])
        self.m["save_state"].assert_called_once_with(
            self.m["state_path_of"].return_value, ["other"], "cat"
        )
        self.m["settle_disabled"].assert_called_once_with(["webshot"])

    def test_drops_plugin_matched_by_asset(self) -> None:
        """失败项是资源声明串，同样命中所属插件"""
        dropped = deps_startup.disable_failed(
            "AAAA", ["playwright chromium-headless-shell"]
        )

        self.assertEqual(dropped, ["webshot"])

    def test_drops_plugin_matched_by_tool(self) -> None:
        """失败项是下载件的工具名，同样命中所属插件"""
        dropped = deps_startup.disable_failed("AAAA", ["ffmpeg"])

        self.assertEqual(dropped, ["webshot"])

    def test_unmatched_failure_drops_all_enabled(self) -> None:
        """失败项命中不了具体插件（整轮异常），启用集全禁"""
        dropped = deps_startup.disable_failed("AAAA", ["任务异常中止"])

        self.assertEqual(dropped, ["webshot"])
        self.m["save_state"].assert_called_once_with(
            self.m["state_path_of"].return_value, [], "cat"
        )

    def test_no_enabled_no_write(self) -> None:
        """启用集为空无需落盘"""
        self.m["load_instance_enabled"].return_value = frozenset()

        dropped = deps_startup.disable_failed("AAAA", ["playwright==1.62.0"])

        self.assertEqual(dropped, [])
        self.m["save_state"].assert_not_called()

    def test_no_manifests_returns_empty(self) -> None:
        """一份加载记录都读不到时直接空手而归"""
        self.m["load_manifests"].return_value = []

        self.assertEqual(deps_startup.disable_failed("AAAA", ["x==1.0"]), [])
        self.m["save_state"].assert_not_called()


if __name__ == "__main__":
    unittest.main()
