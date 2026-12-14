"""引导层最后兜底的单元测试

- 引导段炸掉时弹原生弹窗，退出码记 1
- 弹窗正文带类名与消息那一行，调用链不上屏
- 引导段正常返回时不碰弹窗
- 入口脚本那层兜底：主程序导入之前就炸也弹一句再退出
- 身份码未落定时引导段各窗导入不碰实例路径
- 同身份实例在跑时引导段按冲突退出，不迁移也不结算
- 插件配置迁移按启用集跑在当前平台适配器之前，失败按档处理
"""

import os
import subprocess
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SRC_DIR = Path(__file__).resolve().parents[2] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from bootstrap import _slot as slot
from exceptions import AdapterImportError
from finshin_sdk.domain.ids import PlatformCode
from system import PluginMigrationFailure
from system.native_dialog import describe
from system.startup_guard import startup_guard


class BootstrapGuardCase(unittest.TestCase):
    """main() 那层 try 的取舍"""

    def test_guide_crash_pops_native_notice(self) -> None:
        """引导段抛出的异常走原生弹窗，程序按失败退出

        - 这一步日志器还没挂上，屏幕上那一句是唯一出口
        """
        popped: list[tuple[str, str]] = []

        def break_out() -> int:
            raise ImportError("cannot import name 'show_launch_wait' from 'ui'")

        with (
            patch.object(slot, "_guide", break_out),
            patch.object(
                slot, "show_error", lambda title, body: popped.append((title, body))
            ),
        ):
            self.assertEqual(slot.main(), 1)

        self.assertEqual(len(popped), 1)
        self.assertIn("ImportError: cannot import name", popped[0][1])
        self.assertNotIn("Traceback", popped[0][1])

    def test_long_message_is_cut_to_one_line(self) -> None:
        """消息过长即截断，窗上不致撑成一片

        - 截断只动窗上那份，日志里仍是完整消息
        """
        detail = describe(ValueError("x" * 400))
        self.assertTrue(len(detail) <= 122)
        self.assertTrue(detail.endswith("…"))

    def test_normal_guide_returns_code_untouched(self) -> None:
        """引导段正常返回时不弹窗，退出码原样交出

        - 这条红了说明兜底把正常启动也接走了
        """
        popped: list[tuple[str, str]] = []

        with (
            patch.object(slot, "_guide", lambda: 0),
            patch.object(
                slot, "show_error", lambda title, body: popped.append((title, body))
            ),
        ):
            self.assertEqual(slot.main(), 0)

        self.assertEqual(popped, [])


class EntryGuardCase(unittest.TestCase):
    """发布包 main.py 那层 with 的取舍"""

    def test_import_failure_pops_then_exits(self) -> None:
        """主程序导入之前就炸时弹一句并按失败退出

        - 这一步连日志器都没有，屏上那句是唯一出口
        """
        popped: list[tuple[str, str]] = []

        with (
            patch(
                "system.startup_guard.show_error",
                lambda title, body: popped.append((title, body)),
            ),
            self.assertRaises(SystemExit) as ctx,
            startup_guard(),
        ):
            raise ModuleNotFoundError("No module named 'bootstrap'")

        self.assertEqual(ctx.exception.code, 1)
        self.assertIn("程序启动失败，包文件可能不完整", popped[0][1])
        self.assertIn("ModuleNotFoundError", popped[0][1])

    def test_clean_import_passes_through(self) -> None:
        """没炸时这层不拦路，正常走完"""
        popped: list[tuple[str, str]] = []

        with (
            patch(
                "system.startup_guard.show_error",
                lambda title, body: popped.append((title, body)),
            ),
            startup_guard(),
        ):
            marker = 1

        self.assertEqual(marker, 1)
        self.assertEqual(popped, [])


class GuideChainWithoutProfile(unittest.TestCase):
    """引导段各窗在身份码落定之前的可导入性"""

    def test_guide_windows_import_with_empty_profile(self) -> None:
        """空身份码下导入选窗、表单、插件面板与平台组件面板

        - 面板从新建实例的下拉里就能开，这一步还没有身份码
        - 这条红了说明有模块在导入期就取实例路径
        """
        script = (
            f"import sys; sys.path.insert(0, {str(SRC_DIR)!r}); "
            "import ui._guide._form, ui._guide._panel, ui._guide._picker, "
            "ui._guide._platform"
        )
        env = {
            **os.environ,
            "FINSHINIMPACT_PROFILE": "",
            "QT_QPA_PLATFORM": "offscreen",
        }

        done = subprocess.run(
            [sys.executable, "-c", script],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(done.returncode, 0, done.stderr[-400:])


class SlotLockConflict(unittest.TestCase):
    """抢实例锁失败时引导段直接退出，不碰运行中的配置"""

    def test_preset_profile_conflict_skips_migrate_and_settle(self) -> None:
        """预设身份抢锁失败：返回冲突，迁移与结算都不执行"""
        migrated: list[str] = []
        settled: list[str] = []

        with (
            patch.object(slot, "get_profile", lambda: "tg.000001"),
            patch.object(slot, "acquire_instance_lock", lambda: False),
            patch.object(slot, "_migrate_config", migrated.append),
            patch("ui.settle_runtime", settled.append),
        ):
            result = slot._acquire_slot()

        self.assertEqual(result, slot._SlotResult.CONFLICT)
        self.assertEqual(migrated, [])
        self.assertEqual(settled, [])

    def test_picked_profile_conflict_skips_migrate(self) -> None:
        """选完身份抢锁失败：返回冲突，迁移、面板与结算都不执行"""
        migrated: list[str] = []
        settled: list[str] = []
        opened: list[str] = []

        with (
            patch.object(slot, "get_profile", lambda: ""),
            patch.object(slot, "acquire_bootstrap_lock", lambda: True),
            patch.object(slot, "release_bootstrap_lock", lambda: None),
            patch("ui.pick_profile", lambda: "tg.000002"),
            patch.object(slot, "set_profile", lambda code: code),
            patch.object(slot, "acquire_instance_lock", lambda: False),
            patch.object(slot, "_migrate_config", migrated.append),
            patch("ui.settle_runtime", settled.append),
            patch(
                "ui.open_panel",
                lambda code, mode: opened.append(f"{mode}:{code}") or False,
            ),
        ):
            result = slot._acquire_slot()

        self.assertEqual(result, slot._SlotResult.CONFLICT)
        self.assertEqual(migrated, [])
        self.assertEqual(settled, [])
        self.assertEqual(opened, [])

    def test_picked_profile_acquires_before_migrate_panel_and_settle(self) -> None:
        """选完身份抢锁成功：先锁，再迁移，再开面板，最后结算"""
        calls: list[tuple[str, str]] = []

        def record(kind: str, code: str) -> None:
            calls.append((kind, code))

        with (
            patch.object(slot, "get_profile", lambda: ""),
            patch.object(slot, "acquire_bootstrap_lock", lambda: True),
            patch.object(slot, "release_bootstrap_lock", lambda: None),
            patch("ui.pick_profile", lambda: "tg.000002"),
            patch.object(slot, "set_profile", lambda code: code),
            patch.object(
                slot,
                "acquire_instance_lock",
                lambda: record("lock", "") or True,
            ),
            patch.object(
                slot,
                "_migrate_config",
                lambda code: record("migrate", code),
            ),
            patch("services.env_setup.deps_manifest.panel_needed", lambda code: True),
            patch(
                "ui.open_panel",
                lambda code, mode: record("panel", code) or True,
            ),
            patch("ui.settle_runtime", lambda code: record("settle", code)),
        ):
            result = slot._acquire_slot()

        self.assertEqual(result, slot._SlotResult.RUN)
        self.assertEqual(
            calls,
            [
                ("lock", ""),
                ("migrate", "tg.000002"),
                ("panel", "tg.000002"),
                ("settle", "tg.000002"),
            ],
        )

    def test_preset_profile_acquires_before_migrate_and_settle(self) -> None:
        """预设身份抢锁成功：先锁，再迁移，最后结算"""
        calls: list[tuple[str, str]] = []

        def migrate(code: str) -> None:
            calls.append(("migrate", code))

        def settle(code: str) -> None:
            calls.append(("settle", code))

        with (
            patch.object(slot, "get_profile", lambda: "tg.000001"),
            patch.object(
                slot,
                "acquire_instance_lock",
                lambda: calls.append(("lock", "")) or True,
            ),
            patch.object(slot, "_migrate_config", migrate),
            patch("ui.settle_runtime", settle),
        ):
            result = slot._acquire_slot()

        self.assertEqual(result, slot._SlotResult.RUN)
        self.assertEqual(
            calls,
            [("lock", ""), ("migrate", "tg.000001"), ("settle", "tg.000001")],
        )


class PluginConfigMigrationEntry(unittest.TestCase):
    """引导层插件配置迁移的调用顺序与失败档位"""

    def test_calls_and_failure_tiers(self) -> None:
        """配置迁移先按启用集跑插件，再跑当前平台适配器"""
        instance = Path("inst")

        def manifest(name: str, *, bundled: bool = False) -> SimpleNamespace:
            return SimpleNamespace(
                name=name, entry=f"finshin_bundled_{name}", bundled=bundled
            )

        def adapter() -> SimpleNamespace:
            return SimpleNamespace(platform="tg", entry="finshin_adapter_tg")

        def run(
            manifests: list[SimpleNamespace],
            with_adapter: bool,
            failing: str,
        ) -> tuple[list[tuple[str, Path, Path]], bool]:
            calls: list[tuple[str, Path, Path]] = []

            def fake_run(
                short: str,
                root: Path,
                instance_root: Path,
                resolve_conflict: object = None,
            ) -> None:
                calls.append((short, root, instance_root))
                if failing == short:
                    raise PluginMigrationFailure()

            adapters = {"tg": adapter()} if with_adapter else {}
            with (
                patch.object(slot, "profile_dir", lambda code: instance),
                patch(
                    "services.env_setup.deps_startup.target_manifests",
                    lambda code: manifests,
                ),
                patch(
                    "services.adapter_manifest.load_adapter_manifests",
                    lambda: adapters,
                ),
                patch("finshin_sdk.domain.platform_of_key", lambda key: "tg"),
                patch.object(
                    slot,
                    "_package_dir",
                    lambda entry: Path("pkg") / entry,
                ),
                patch("system.run_plugin_config", side_effect=fake_run),
            ):
                try:
                    slot._migrate_plugin_configs("tg.000001", None)
                except PluginMigrationFailure:
                    return calls, True
            return calls, False

        with self.subTest(tier="order"):
            calls, raised = run([manifest("probe")], True, "")
            self.assertFalse(raised)
            self.assertEqual(
                calls,
                [
                    ("probe", Path("pkg/finshin_bundled_probe/migration"), instance),
                    ("adapter.tg", Path("pkg/finshin_adapter_tg/migration"), instance),
                ],
            )

        with self.subTest(tier="bundled"):
            calls, raised = run([manifest("bundle", bundled=True)], False, "bundle")
            self.assertTrue(raised)
            self.assertEqual([call[0] for call in calls], ["bundle"])

        with self.subTest(tier="external"):
            calls, raised = run([manifest("probe")], True, "probe")
            self.assertFalse(raised)
            self.assertEqual([call[0] for call in calls], ["probe", "adapter.tg"])

        with self.subTest(tier="adapter"):
            calls, raised = run([], True, "adapter.tg")
            self.assertTrue(raised)
            self.assertEqual([call[0] for call in calls], ["adapter.tg"])


class EnginePreloadScope(unittest.TestCase):
    """适配器预热入口的引用范围拒载"""

    def test_disallowed_adapter_is_recorded_without_importing_entry(self) -> None:
        """适配器越界时记清原因且不导入入口"""
        slot._WARM_FAULTS.clear()
        manifest = SimpleNamespace(
            platform=PlatformCode("tg"), entry="fake_adapter.entry"
        )
        with (
            patch(
                "services.adapter_manifest.load_adapter_manifests",
                return_value={PlatformCode("tg"): manifest},
            ),
            patch(
                "services.adapter_manifest.check_entry_scope",
                side_effect=AdapterImportError("tg", "system", "fake.py:1"),
            ) as check_entry_scope,
            patch.object(slot.importlib, "import_module") as import_module,
        ):
            slot._preload_engine_worker()

        expected = "平台 tg 的适配器预热未成：不许引 system（fake.py:1）"
        self.assertEqual(slot._WARM_FAULTS, [expected])
        self.assertNotIn("tg 平台", slot._WARM_FAULTS[0])
        check_entry_scope.assert_called_once_with(
            PlatformCode("tg"), "fake_adapter.entry"
        )
        import_module.assert_called_once_with("utils")
        slot._WARM_FAULTS.clear()


class LaunchCardCleanup(unittest.TestCase):
    """提示卡的收口盖到哪一段"""

    def test_import_failure_still_closes_card(self) -> None:
        """导入段炸掉，卡片先收掉再往上抛

        - 留一张计时卡在报错窗后面继续走表，就是要修的形态
        """
        closed: list[int] = []

        class _Card:
            def close(self) -> None:
                closed.append(1)

        def break_imports() -> None:
            raise ImportError("no module named 'bot'")

        with (
            patch.object(slot, "_acquire_slot", lambda: None),
            patch.object(slot, "_handle", lambda _result: None),
            patch.object(slot, "get_profile", lambda: "tg.000000"),
            patch("ui.show_launch_wait", lambda _profile: _Card()),
            patch.object(slot, "_pump_imports", break_imports),
        ):
            with self.assertRaises(ImportError):
                slot._guide()

        self.assertEqual(closed, [1])


if __name__ == "__main__":
    unittest.main()
