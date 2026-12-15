"""随包 wheel 补装判定的单元测试

- 未安装接口包时能核随包件，按包内元数据读取生效的全部依赖要求
- 发行件名与版本从文件名读取，下划线还原为连字符
- 接口包同版重装，本机更高时保留，远端指纹有变时只重取接口包
- 随包插件按已装元数据判兼容，兼容版本保留，缺失或冲突时只补对应件
- 待装 wheel 缺版本区间或区间冲突即停，装完再核一次
- 装成记核心依赖与种子指纹，删掉随包目录，二次启动按清单与兼容性免装
"""

import shutil
import subprocess
import sys
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "packaging"))

from launch import runtime as mod
from pack_spec import wheel_name_parts

from system.digest import file_digest

_WHEEL = "finshin_sdk-0.1.0-py3-none-any.whl"
_HELP = "finshin_bundled_help-0.1.0-py3-none-any.whl"
_GRANT = "finshin_bundled_grant-0.1.0-py3-none-any.whl"
_AI = "finshin_bundled_ai-0.1.0-py3-none-any.whl"
_FULL = (_WHEEL, _HELP, _GRANT, _AI)
_COMPATIBLE = "Requires-Dist: finshin-sdk (>=0.1,<0.3)\n"
_CONFLICT = "Requires-Dist: finshin-sdk>=0.3\n"


def _seed(root: Path, *names: str, metadata: str = _COMPATIBLE) -> Path:
    """放置带依赖声明的种子 wheel"""
    seed = root / mod.PackLayout.SEED_WHEEL_DIR
    seed.mkdir(parents=True, exist_ok=True)
    for name in names:
        stem, version = name.split("-")[:2]
        with zipfile.ZipFile(seed / name, "w") as archive:
            archive.writestr(
                f"{stem}-{version}.dist-info/METADATA",
                f"Name: {stem}\nVersion: {version}\n"
                + ("" if name == _WHEEL else metadata),
            )
    return seed


class TestSeedMetadata(unittest.TestCase):
    """首装前的元数据检查"""

    def test_seed_checks_without_installed_sdk(self) -> None:
        """隔离进程里禁用接口包，照常读取指纹与包内的版本区间"""
        with TemporaryDirectory() as raw:
            seed = _seed(Path(raw), _HELP)
            wheel = (seed / _HELP).rename(seed / "renamed.whl")
            code = """
import sys
from pathlib import Path
sys.modules['finshin_sdk'] = None
sys.path[:0] = ['packaging', 'src']
from pack_spec import wheel_supports_sdk
from system.digest import file_digest
wheel = Path(sys.argv[1])
assert file_digest(wheel) and wheel_supports_sdk(wheel, ('0.1.0',))
"""
            subprocess.run(
                [sys.executable, "-I", "-c", code, str(wheel)], cwd=ROOT, check=True
            )

    def test_active_requirements(self) -> None:
        """忽略未生效的约束，所有生效的区间都要满足"""
        inactive = 'Requires-Dist: finshin-sdk>=1; python_version < "2"\n'
        active = 'Requires-Dist: finshin-sdk<0.2; python_version >= "3"\n'
        metadata = (_COMPATIBLE + inactive + active).encode()
        self.assertTrue(mod.metadata_supports_sdk(metadata, ("0.1",)))
        self.assertFalse(mod.metadata_supports_sdk(metadata, ("0.1", "0.2")))
        self.assertFalse(mod.metadata_supports_sdk(inactive.encode(), ("0.1",)))

    def test_empty_versions_or_requirements_rejected(self) -> None:
        """缺待核版本、缺依赖声明或区间为空时拒装"""
        self.assertFalse(mod.metadata_supports_sdk(_COMPATIBLE.encode(), ()))
        for metadata in (b"", b"Requires-Dist: finshin-sdk\n"):
            with self.subTest(metadata=metadata):
                self.assertFalse(mod.metadata_supports_sdk(metadata, ("0.1",)))

    def test_unreadable_metadata_rejected(self) -> None:
        with TemporaryDirectory() as raw:
            path = Path(raw) / _HELP
            path.write_bytes(b"broken")
            self.assertFalse(mod.wheel_supports_sdk(path, ("0.1",)))
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("readme", _COMPATIBLE)
            self.assertFalse(mod.wheel_supports_sdk(path, ("0.1",)))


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


class TestSdkStamp(unittest.TestCase):
    """免装指纹里的行"""

    def test_line_carries_name_version_and_digest(self) -> None:
        """发行件名、版本与指纹都在同一行"""
        self.assertEqual(mod._sdk_line("0.2.0", "abc"), "finshin-sdk==0.2.0#abc")

    def test_digest_read_back(self) -> None:
        """只采纳同版本那一行的指纹"""
        lines = ["pillow==12.1.1", "finshin-sdk==0.2.0#abc"]
        self.assertEqual(mod._installed_sdk_digest(lines, "0.2.0"), "abc")
        self.assertEqual(mod._installed_sdk_digest(lines, "0.1.0"), "")
        self.assertEqual(mod._installed_sdk_digest([], "0.2.0"), "")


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


class TestEnsureRuntime(unittest.TestCase):
    """整轮启动与升级"""

    def setUp(self) -> None:
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.runtime = self.root / mod.PackLayout.RUNTIME_DIR
        self.site = self.runtime / mod.PackLayout.SITE_PACKAGES
        self.site.mkdir(parents=True)
        self.stamp = self.runtime / mod.PackLayout.INSTALL_STAMP
        self.seed = _seed(self.root, *_FULL)
        (self.runtime / mod.PackLayout.PYTHON_EXE).touch()
        (self.runtime / "python311._pth").write_text("#import site")
        (self.runtime / mod.PackLayout.UV_EXE).touch()
        self.calls: list[list[str]] = []
        self.enterContext(patch.object(mod, "dependencies", return_value=["core==1"]))
        self.enterContext(patch.object(mod, "sdk_version", return_value="0.1.0"))
        self.enterContext(patch.object(mod, "remote_sdk_digest", return_value=""))
        self.enterContext(patch.object(mod, "require_setting", return_value="uv-cache"))
        self.enterContext(patch.object(mod, "_uv_with_index_retry", self._install))
        self.enterContext(patch.object(mod.console, "open_console"))
        self.enterContext(patch.object(mod.console, "hold_console"))
        self.enterContext(patch.object(mod.dialogs, "fail_exit", sys.exit))

    def _put(self, wheel: str, version: str, metadata: str = _COMPATIBLE) -> Path:
        """换掉运行环境里的指定件"""
        stem = wheel.split("-")[0]
        for old in self.site.glob(f"{stem}-*.dist-info"):
            shutil.rmtree(old)
        info = self.site / f"{stem}-{version}.dist-info"
        info.mkdir()
        (info / "METADATA").write_text(metadata, encoding="utf-8")
        return info

    def _install(
        self, _root: Path, _uv: Path, _python: Path, deps: list[str], _cache: Path
    ) -> None:
        """模拟 uv 把装单中各只 wheel 的元数据落进运行环境"""
        self.calls.append(deps)
        for item in deps:
            path = Path(item)
            if path.suffix != ".whl":
                continue
            stem, version = path.name.split("-")[:2]
            with zipfile.ZipFile(path) as archive:
                metadata = archive.read(f"{stem}-{version}.dist-info/METADATA")
            self._put(path.name, version, metadata.decode())

    def _wheels(self) -> list[str]:
        return sorted(
            Path(item).name for item in self.calls[-1] if item.endswith(".whl")
        )

    def test_full_seed_installs_and_drops(self) -> None:
        """四个种子逐只记录真实指纹，安装成功才删除目录"""
        expected = []
        for filename in _FULL:
            name, version = wheel_name_parts(filename)
            expected.append(f"{name}=={version}#{file_digest(self.seed / filename)}")
        mod.ensure_runtime(self.root)
        self.assertEqual(self._wheels(), sorted(_FULL))
        self.assertEqual(
            self.stamp.read_text().splitlines(),
            ["core==1", expected[0], *sorted(expected[1:])],
        )
        self.assertFalse(self.seed.exists())

    def test_missing_wheel_stops_then_resumes(self) -> None:
        """缺件时不调 uv，补回对应件才装"""
        (self.seed / _AI).unlink()
        with self.assertRaisesRegex(SystemExit, "finshin-bundled-ai"):
            mod.ensure_runtime(self.root)
        self.assertFalse(self.stamp.exists())
        self.assertTrue(self.seed.exists())
        self.assertFalse(self.calls)
        _seed(self.root, _AI)
        mod.ensure_runtime(self.root)
        self.assertEqual(len(self.calls), 1)
        self.assertTrue(self.stamp.exists())

    def test_rejects_bad_requirement_before_install(self) -> None:
        """缺区间、区间不合法、多个要求中有冲突或正文冒充声明都拒装"""
        for metadata in (
            "",
            "Requires-Dist: finshin-sdk\n",
            "Requires-Dist: finshin-sdk>=bad\n",
            _CONFLICT,
            _COMPATIBLE + _CONFLICT,
            "\n" + _COMPATIBLE,
        ):
            with self.subTest(metadata=metadata):
                _seed(self.root, _GRANT, metadata=metadata)
                with self.assertRaisesRegex(SystemExit, "finshin-bundled-grant.*SDK"):
                    mod.ensure_runtime(self.root)
                self.assertFalse(self.calls)
                self.assertFalse(self.stamp.exists())
                self.assertTrue(self.seed.exists())

    def test_missing_or_incompatible_after_install_stops(self) -> None:
        """装完缺一只或仍冲突时停启动，保留种子"""
        for state in (None, _CONFLICT):
            with self.subTest(state=state):
                self._put(_HELP, "1.0")
                self._put(_GRANT, "1.0")
                if state:
                    self._put(_AI, "1.0", state)
                with (
                    patch.object(mod, "_uv_with_index_retry") as install,
                    self.assertRaisesRegex(SystemExit, "finshin-bundled-ai"),
                ):
                    mod.ensure_runtime(self.root)
                install.assert_called_once()
                self.assertFalse(self.stamp.exists())
                self.assertTrue(self.seed.exists())

    def test_second_boot_keeps_compatible_versions_without_seed(self) -> None:
        """兼容的高版、低版、同版都免装，插件标记缺行也免装"""
        mod.ensure_runtime(self.root)
        mod.ensure_runtime(self.root)
        for version in ("0.2.0", "0.0.9", "0.1.0"):
            with self.subTest(version=version):
                self._put(_HELP, version, "Requires-Dist: Finshin_SDK>=0.1\n")
                mod.ensure_runtime(self.root)
        self.stamp.write_text("\n".join(self.stamp.read_text().splitlines()[:2]))
        mod.ensure_runtime(self.root)
        self.assertEqual(len(self.calls), 1)

    def test_second_boot_requires_core_and_sdk_stamp(self) -> None:
        """清单缩短也重装，缺接口包指纹且断网时停启动"""
        mod.ensure_runtime(self.root)
        with patch.object(mod, "dependencies", return_value=[]):
            mod.ensure_runtime(self.root)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self._wheels(), [])
        self.stamp.write_text("core==1\n")
        with self.assertRaisesRegex(SystemExit, "指纹"):
            mod.ensure_runtime(self.root)
        self.assertEqual(len(self.calls), 2)

    def test_sdk_stamp_alone_cannot_replace_installed_sdk(self) -> None:
        """接口包被删或降级后，断网又没有种子时不放行"""
        mod.ensure_runtime(self.root)
        for version in ("0.0.9", None):
            with self.subTest(version=version):
                info = self._put(_WHEEL, version or "0.1.0")
                if version is None:
                    shutil.rmtree(info)
                with self.assertRaisesRegex(SystemExit, "接口包"):
                    mod.ensure_runtime(self.root)
                self.assertEqual(len(self.calls), 1)

    def test_no_seed_cannot_repair_missing_or_conflicting_plugin(self) -> None:
        """已装件缺声明、冲突或缺失时，标记相同也不能免装"""
        mod.ensure_runtime(self.root)
        for metadata in ("", _CONFLICT, None):
            with self.subTest(metadata=metadata):
                info = self._put(_AI, "0.1.0", metadata or "")
                if metadata is None:
                    shutil.rmtree(info)
                with self.assertRaisesRegex(SystemExit, "finshin-bundled-ai"):
                    mod.ensure_runtime(self.root)
                self.assertEqual(len(self.calls), 1)

    def test_upgrade_preserves_compatible_plugins_and_reinstalls_sdk(self) -> None:
        """升级时只装同版接口包，保留已装的高版、低版、同版插件"""
        mod.ensure_runtime(self.root)
        high = self._put(_HELP, "0.2.0")
        low = self._put(_GRANT, "0.0.9")
        _seed(self.root, *_FULL)
        with (self.seed / _WHEEL).open("ab") as stream:
            stream.write(b"rebuilt")
        digest = file_digest(self.seed / _WHEEL)
        mod.ensure_runtime(self.root)
        self.assertEqual(self._wheels(), [_WHEEL])
        self.assertIn("--reinstall-package=finshin-sdk", self.calls[-1])
        self.assertIn(f"finshin-sdk==0.1.0#{digest}", self.stamp.read_text())
        self.assertTrue(high.exists() and low.exists())
        self.assertFalse(self.seed.exists())

    def test_upgrade_repairs_only_conflicting_or_missing_plugins(self) -> None:
        """同版冲突也重装，缺件补齐，兼容件不动"""
        mod.ensure_runtime(self.root)
        self._put(_HELP, "0.1.0", _CONFLICT)
        shutil.rmtree(self._put(_AI, "0.1.0"))
        _seed(self.root, *_FULL)
        mod.ensure_runtime(self.root)
        self.assertEqual(self._wheels(), sorted([_WHEEL, _HELP, _AI]))
        self.assertIn("--reinstall-package=finshin-bundled-help", self.calls[-1])
        mod.ensure_runtime(self.root)
        self.assertEqual(len(self.calls), 2)

    def test_upgrade_stops_if_replacement_also_conflicts(self) -> None:
        """已装与待装两份都不兼容时不安装"""
        mod.ensure_runtime(self.root)
        stamp = self.stamp.read_bytes()
        self._put(_HELP, "0.2.0", _CONFLICT)
        _seed(self.root, *_FULL, metadata=_CONFLICT)
        with self.assertRaisesRegex(SystemExit, "finshin-bundled-help.*SDK"):
            mod.ensure_runtime(self.root)
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.stamp.read_bytes(), stamp)
        self.assertTrue(self.seed.exists())

    def test_newer_sdk_kept_and_checked(self) -> None:
        """本机更高的接口包保留，插件要同时兼容指定版本与保留版本"""
        local = self._put(_WHEEL, "0.2.0")
        for spec in ("<0.2", ">=0.2"):
            with self.subTest(spec=spec):
                _seed(self.root, _HELP, metadata=f"Requires-Dist: finshin-sdk{spec}\n")
                with self.assertRaisesRegex(SystemExit, "finshin-bundled-help"):
                    mod.ensure_runtime(self.root)
                self.assertFalse(self.calls)
        _seed(self.root, _HELP)
        mod.ensure_runtime(self.root)
        self.assertNotIn(_WHEEL, self._wheels())
        self.assertIn("finshin-sdk==0.2.0", self.calls[-1])
        self.assertTrue(local.exists())

    def test_lower_or_invalid_sdk_replaced(self) -> None:
        """本机更低或版本不可读时安装指定版本"""
        for version in ("0.0.9", "invalid"):
            with self.subTest(version=version):
                self._put(_WHEEL, version)
                _seed(self.root, *_FULL)
                mod.ensure_runtime(self.root)
                self.assertIn(_WHEEL, self._wheels())


if __name__ == "__main__":
    unittest.main()
