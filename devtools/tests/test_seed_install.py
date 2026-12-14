"""随包 wheel 补装判定的单元测试

- 发行件名与版本从文件名读取，段数低于下限交出空串，下划线还原为连字符
- 本机已装高于待装那版即不进装单，同版本照装，接口件不压新版
- 内置件本机更高也照装，同版本才留在装单外
- 免装指纹里记发行件名、版本与指纹，接口包与内置件各一行
- 断网时 `_finshin` 里随包那份按自身指纹收，只清接口件不动内置件
- 装成即删整份 `_finshin`，装完核三只内置件，缺一只报名字并停启动
"""

import shutil
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "packaging"))

from launch import runtime as mod
from pack_spec import wheel_name_parts

from system.digest import file_digest

_WHEEL = "finshin_sdk-0.1.0-py3-none-any.whl"
_HELP = "finshin_bundled_help-0.1.0-py3-none-any.whl"
_GRANT = "finshin_bundled_grant-0.1.0-py3-none-any.whl"
_AI = "finshin_bundled_ai-0.1.0-py3-none-any.whl"


def _seed(root: Path, *names: str) -> Path:
    """造一棵带 `_finshin` 的包根，按给定文件名放 wheel"""
    seed = root / mod.PackLayout.SEED_WHEEL_DIR
    seed.mkdir(parents=True, exist_ok=True)
    for name in names:
        (seed / name).write_bytes(name.encode())
    return seed


class TestWheelNameParts(unittest.TestCase):
    """发行件名与版本解析"""

    def test_minimum_parts_and_normalization(self) -> None:
        """按段数下限筛选文件名并将发行件名中的下划线还原为连字符"""
        expected = ("finshin-sdk", "0.1.0")
        self.assertEqual(wheel_name_parts("finshin_sdk"), ("", ""))
        self.assertEqual(wheel_name_parts("finshin_sdk-0.1.0"), expected)
        self.assertEqual(
            wheel_name_parts("finshin_sdk-0.1.0-py3-any.whl", min_parts=5), ("", "")
        )
        self.assertEqual(wheel_name_parts(_WHEEL, min_parts=5), expected)


class TestAlreadyEnough(unittest.TestCase):
    """随包那只件还要不要再交给 uv"""

    def setUp(self) -> None:
        self.wheel = Path(_WHEEL)

    def test_newer_installed_is_enough(self) -> None:
        """本机更高即不装，随包件不压新版"""
        self.assertTrue(mod._already_enough(self.wheel, {"finshin-sdk": "0.2.0"}))

    def test_not_enough_cases(self) -> None:
        """同版本、本机更低与版本串读不懂都照装，重打的件不靠版本号分辨"""
        for version in ("0.1.0", "0.0.9", "最新"):
            with self.subTest(version=version):
                self.assertFalse(
                    mod._already_enough(self.wheel, {"finshin-sdk": version})
                )

    def test_absent_needs_install(self) -> None:
        """本机没这只件即照装"""
        self.assertFalse(mod._already_enough(self.wheel, {}))


class TestInstallPlan(unittest.TestCase):
    """装单"""

    def _root(self, stage: Path, installed: str = "") -> Path:
        """造一棵带接口件的包根，需要时补一个已装标记"""
        _seed(stage, _WHEEL)
        if installed:
            site = stage / mod.PackLayout.RUNTIME_DIR / "Lib" / "site-packages"
            site.mkdir(parents=True)
            (site / f"finshin_sdk-{installed}.dist-info").mkdir()
        return stage

    def _wheels(self, deps: list[str]) -> list[str]:
        """装单里的 wheel 文件名"""
        return [Path(item).name for item in deps if item.endswith(".whl")]

    def test_newer_installed_keeps_the_wheel_out(self) -> None:
        """本机已装更高版本，装单里不留接口件"""
        with TemporaryDirectory() as raw:
            root = self._root(Path(raw), installed="0.2.0")
            with patch.object(mod, "dependencies", lambda _root: []):
                deps = mod._install_plan(root)
            self.assertEqual(self._wheels(deps), [])

    def test_same_version_installed_puts_the_wheel_in(self) -> None:
        """本机同版本，装单里照样带接口件"""
        with TemporaryDirectory() as raw:
            root = self._root(Path(raw), installed="0.1.0")
            with patch.object(mod, "dependencies", lambda _root: []):
                deps = mod._install_plan(root)
            self.assertEqual(self._wheels(deps), [_WHEEL])

    def test_absent_installed_puts_the_wheel_in(self) -> None:
        """本机没装，装单里按路径带上接口件"""
        with TemporaryDirectory() as raw:
            root = self._root(Path(raw))
            with patch.object(mod, "dependencies", lambda _root: []):
                deps = mod._install_plan(root)
            self.assertEqual(self._wheels(deps), [_WHEEL])

    def test_no_seed_means_core_only(self) -> None:
        """接口件已被删掉，装单里只剩核心依赖"""
        with TemporaryDirectory() as raw:
            root = Path(raw) / "pack"
            root.mkdir()
            with patch.object(mod, "dependencies", lambda _root: ["pillow==12.1.1"]):
                deps = mod._install_plan(root)
            self.assertEqual(deps, ["pillow==12.1.1"])

    def test_bundled_wheels_join_the_plan(self) -> None:
        """接口包与内置件都按路径喂给 uv"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            _seed(root, _WHEEL, _HELP, _GRANT, _AI)
            with patch.object(mod, "dependencies", lambda _root: []):
                deps = mod._install_plan(root)
            self.assertEqual(self._wheels(deps), sorted([_WHEEL, _HELP, _GRANT, _AI]))

    def test_bundled_same_version_kept_out(self) -> None:
        """内置件本机同版本即不再进装单"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            _seed(root, _HELP, _GRANT, _AI)
            site = root / mod.PackLayout.RUNTIME_DIR / "Lib" / "site-packages"
            site.mkdir(parents=True)
            (site / "finshin_bundled_help-0.1.0.dist-info").mkdir()
            with patch.object(mod, "dependencies", lambda _root: []):
                deps = mod._install_plan(root)
            self.assertEqual(self._wheels(deps), sorted([_GRANT, _AI]))

    def test_bundled_newer_installed_still_installed(self) -> None:
        """内置件本机更高也照装，版本不符即换回随包那版"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            _seed(root, _HELP)
            site = root / mod.PackLayout.RUNTIME_DIR / "Lib" / "site-packages"
            site.mkdir(parents=True)
            (site / "finshin_bundled_help-0.2.0.dist-info").mkdir()
            with patch.object(mod, "dependencies", lambda _root: []):
                deps = mod._install_plan(root)
            self.assertEqual(self._wheels(deps), [_HELP])


class TestSdkStamp(unittest.TestCase):
    """免装指纹里的行"""

    def test_line_carries_name_version_and_digest(self) -> None:
        """发行件名、版本与指纹都在同一行"""
        self.assertEqual(mod._sdk_line("0.2.0", "abc"), "finshin-sdk==0.2.0#abc")

    def test_bundled_line_same_shape(self) -> None:
        """内置件行与接口包行同形"""
        self.assertEqual(
            mod._dist_line("finshin-bundled-help", "0.1.0", "def"),
            "finshin-bundled-help==0.1.0#def",
        )

    def test_digest_read_back(self) -> None:
        """同版本那一行的指纹读得回来"""
        lines = ["pillow==12.1.1", "finshin-sdk==0.2.0#abc"]
        self.assertEqual(mod._installed_sdk_digest(lines, "0.2.0"), "abc")

    def test_other_version_not_adopted(self) -> None:
        """别的版本那一行不算已装"""
        lines = ["finshin-sdk==0.1.0#abc"]
        self.assertEqual(mod._installed_sdk_digest(lines, "0.2.0"), "")

    def test_missing_line_is_empty(self) -> None:
        """没有接口包那一行即交出空串"""
        self.assertEqual(mod._installed_sdk_digest([], "0.2.0"), "")


class TestBundledPlan(unittest.TestCase):
    """内置件的待装计划与装后核对"""

    def test_plan_hashes_the_local_wheels(self) -> None:
        """`_finshin` 里有 wheel 时以它们为准，指纹现算"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            seed = _seed(root, _HELP, _GRANT, _AI)
            plan = mod._bundled_plan(root, [])
            self.assertEqual(
                [name for name, _version, _digest in plan],
                sorted(mod._BUNDLED_DISTS),
            )
            for name, _version, digest in plan:
                stem = name.replace("-", "_")
                self.assertEqual(
                    digest, file_digest(seed / f"{stem}-0.1.0-py3-none-any.whl")
                )

    def test_plan_falls_back_to_the_stamp(self) -> None:
        """随包目录删掉后沿用上次装成的标记行"""
        lines = [
            "finshin-sdk==0.1.0#abc",
            "finshin-bundled-help==0.1.0#d1",
            "finshin-bundled-grant==0.1.0#d2",
            "finshin-bundled-ai==0.1.0#d3",
        ]
        with TemporaryDirectory() as raw:
            plan = mod._bundled_plan(Path(raw), lines)
        self.assertEqual(
            plan,
            [
                ("finshin-bundled-ai", "0.1.0", "d3"),
                ("finshin-bundled-grant", "0.1.0", "d2"),
                ("finshin-bundled-help", "0.1.0", "d1"),
            ],
        )

    def test_missing_reports_the_name(self) -> None:
        """三只里少一只或版本不符都点名"""
        plan = [
            ("finshin-bundled-help", "0.1.0", "d1"),
            ("finshin-bundled-grant", "0.1.0", "d2"),
            ("finshin-bundled-ai", "0.1.0", "d3"),
        ]
        installed = {
            "finshin-bundled-help": "0.1.0",
            "finshin-bundled-grant": "0.2.0",
        }
        self.assertEqual(
            mod._missing_bundled(installed, plan),
            ["finshin-bundled-grant", "finshin-bundled-ai"],
        )

    def test_empty_plan_missing_all(self) -> None:
        """一只都没有时三只全点名，不算已装"""
        self.assertEqual(mod._missing_bundled({}, []), list(mod._BUNDLED_DISTS))


class TestFetchSdk(unittest.TestCase):
    """接口件取件只动 SDK 那一份"""

    def test_local_wheel_reused_offline(self) -> None:
        """断网时随包那份按自身指纹收，内置件不动"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            seed = _seed(root, _WHEEL, _HELP)
            digest = mod._fetch_sdk(root, "0.1.0", "")
            self.assertEqual(digest, file_digest(seed / _WHEEL))
            self.assertTrue((seed / _WHEEL).is_file())
            self.assertTrue((seed / _HELP).is_file())

    def test_replaced_wheel_clears_only_sdk(self) -> None:
        """远端指纹对不上时重取接口件，内置件原样留着"""
        fresh = b"fresh-sdk"

        def fake_download(_urls: object, target: Path, _sha256: str = "") -> None:
            target.write_bytes(fresh)

        with TemporaryDirectory() as raw:
            root = Path(raw)
            seed = _seed(root, _WHEEL, _HELP)
            with (
                patch.object(mod, "release_mirrors", lambda _root: ("m/",)),
                patch.object(mod.net_channel, "download_verified", fake_download),
            ):
                out = mod._fetch_sdk(root, "0.1.0", "0" * 64)

            self.assertEqual(out, "0" * 64)
            self.assertEqual((seed / _WHEEL).read_bytes(), fresh)
            self.assertTrue((seed / _HELP).is_file())


class TestDropSeeds(unittest.TestCase):
    """装成功后从包根删掉随包目录"""

    def test_seed_dir_is_gone(self) -> None:
        """随包目录整份删掉"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            _seed(root, _WHEEL, _HELP)
            mod._drop_seeds(root)
            self.assertFalse((root / mod.PackLayout.SEED_WHEEL_DIR).exists())

    def test_missing_seed_dir_is_quiet(self) -> None:
        """目录不在场即什么都不做，不报错"""
        with TemporaryDirectory() as raw:
            mod._drop_seeds(Path(raw))


class TestEnsureRuntime(unittest.TestCase):
    """整轮启动：缺件停、装成续、二次免装"""

    def _root(self, *wheels: str) -> Path:
        """造一棵带随包件与已解压运行目录的包根"""
        raw = Path(self._enter())
        _seed(raw, *wheels)
        runtime = raw / mod.PackLayout.RUNTIME_DIR
        runtime.mkdir(parents=True)
        (runtime / mod.PackLayout.PYTHON_EXE).write_bytes(b"")
        (runtime / "python311._pth").write_text("#import site")
        (runtime / mod.PackLayout.UV_EXE).write_bytes(b"")
        return raw

    def _enter(self) -> str:
        """开一个临时目录并在用例结束时清掉"""
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return tmp.name

    def _patches(self, calls: list[list[str]]) -> tuple:
        """把安装器与外部读数换成替身，按装单伪造已装件"""

        def fake_install(
            _root: Path, _uv: Path, python: Path, deps: list[str], _cache: Path
        ) -> None:
            calls.append(list(deps))
            site = python.parent / "Lib" / "site-packages"
            site.mkdir(parents=True, exist_ok=True)
            for item in deps:
                path = Path(item)
                if path.suffix != ".whl":
                    continue
                stem, version = path.name.split("-")[:2]
                for old in site.glob(f"{stem}-*.dist-info"):
                    shutil.rmtree(old)
                (site / f"{stem}-{version}.dist-info").mkdir()

        def fake_fail(text: str) -> None:
            raise SystemExit(text)

        return (
            patch.object(mod, "dependencies", lambda _root: ["core==1"]),
            patch.object(mod, "sdk_version", lambda _root: "0.1.0"),
            patch.object(mod, "remote_sdk_digest", lambda _version: ""),
            patch.object(mod, "require_setting", lambda _root, _key: "uv-cache"),
            patch.object(mod, "_uv_with_index_retry", fake_install),
            patch.object(mod.console, "open_console", Mock()),
            patch.object(mod.console, "hold_console", Mock()),
            patch.object(mod.dialogs, "fail_exit", fake_fail),
        )

    def test_missing_bundled_wheel_stops_with_its_name(self) -> None:
        """缺一只内置 wheel 即报名字并停，标记不写、随包件留着"""
        root = self._root(_WHEEL, _HELP, _GRANT)
        calls: list[list[str]] = []
        patches = self._patches(calls)
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

        with self.assertRaises(SystemExit) as caught:
            mod.ensure_runtime(root)

        self.assertIn("finshin-bundled-ai", str(caught.exception))
        stamp = root / mod.PackLayout.RUNTIME_DIR / mod.PackLayout.INSTALL_STAMP
        self.assertFalse(stamp.exists())
        self.assertTrue((root / mod.PackLayout.SEED_WHEEL_DIR).exists())

    def test_full_seed_installs_and_drops(self) -> None:
        """三只齐了即装成，标记含四行，随包目录删掉"""
        root = self._root(_WHEEL, _HELP, _GRANT, _AI)
        calls: list[list[str]] = []
        patches = self._patches(calls)
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

        mod.ensure_runtime(root)

        stamp = root / mod.PackLayout.RUNTIME_DIR / mod.PackLayout.INSTALL_STAMP
        lines = stamp.read_text().splitlines()
        self.assertEqual(len(lines), 5)
        self.assertEqual(lines[0], "core==1")
        self.assertTrue(lines[1].startswith("finshin-sdk==0.1.0#"))
        self.assertEqual(
            [line.split("==")[0] for line in lines[2:]], sorted(mod._BUNDLED_DISTS)
        )
        self.assertFalse((root / mod.PackLayout.SEED_WHEEL_DIR).exists())

    def test_resumes_after_wheel_restored(self) -> None:
        """缺件停下后补回同一只，下一次启动照装并落标记"""
        root = self._root(_WHEEL, _HELP, _GRANT)
        calls: list[list[str]] = []
        patches = self._patches(calls)
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

        with self.assertRaises(SystemExit):
            mod.ensure_runtime(root)
        _seed(root, _WHEEL, _HELP, _GRANT, _AI)
        mod.ensure_runtime(root)

        self.assertEqual(len(calls), 2)
        stamp = root / mod.PackLayout.RUNTIME_DIR / mod.PackLayout.INSTALL_STAMP
        self.assertTrue(stamp.exists())
        self.assertFalse((root / mod.PackLayout.SEED_WHEEL_DIR).exists())

    def test_second_boot_skips_install(self) -> None:
        """装成后第二次启动不再喂 uv"""
        root = self._root(_WHEEL, _HELP, _GRANT, _AI)
        calls: list[list[str]] = []
        patches = self._patches(calls)
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

        mod.ensure_runtime(root)
        mod.ensure_runtime(root)

        self.assertEqual(len(calls), 1)

    def test_version_mismatch_reinstalls_when_round(self) -> None:
        """已装版本与标记不符即重装，随包件补回后照装"""
        root = self._root(_WHEEL, _HELP, _GRANT, _AI)
        calls: list[list[str]] = []
        patches = self._patches(calls)
        for item in patches:
            item.start()
            self.addCleanup(item.stop)

        mod.ensure_runtime(root)
        site = root / mod.PackLayout.RUNTIME_DIR / "Lib" / "site-packages"
        (site / "finshin_bundled_help-0.1.0.dist-info").rename(
            site / "finshin_bundled_help-0.2.0.dist-info"
        )
        _seed(root, _WHEEL, _HELP, _GRANT, _AI)
        mod.ensure_runtime(root)

        self.assertEqual(len(calls), 2)
        self.assertTrue(
            any(Path(item).name == _HELP for item in calls[1]),
        )


if __name__ == "__main__":
    unittest.main()
