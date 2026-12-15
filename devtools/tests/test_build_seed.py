"""发布组装与打包规格读取的单元测试

- 内置件从干净子仓构建后落进随包 wheel 目录，树不净或产出对不上即中止
- 接口包核过指纹后落同一处，内置件缺接口包版本要求或与指定版本冲突即中止
- 打包规格的 TOML 读取走共用读法，文件读不出即报错
- 启动器隐藏导入参数变化时重编译
"""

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

import build
import pack_spec


class TestPackSpecRead(unittest.TestCase):
    """打包规格读项目声明"""

    def test_missing_manifest_raises(self) -> None:
        """声明文件不在场即报缺件，不拿空表冒充"""
        with TemporaryDirectory() as raw, self.assertRaises(FileNotFoundError):
            pack_spec.local_version(Path(raw))

    def test_reads_project_name_and_version(self) -> None:
        """项目名与版本取自同一份声明"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            (root / "pyproject.toml").write_text(
                '[project]\nname = "finshin-bundled-x"\nversion = "1.2.3"\n',
                encoding="utf-8",
            )
            self.assertEqual(pack_spec.project_name(root), "finshin-bundled-x")
            self.assertEqual(pack_spec.local_version(root), "1.2.3")


class TestLauncherCache(unittest.TestCase):
    """启动器编译缓存"""

    def test_hidden_import_change_rebuilds_launcher(self) -> None:
        """只改隐藏导入就触发编译，相同参数命中缓存"""
        with TemporaryDirectory() as raw, patch.object(build, "DIST", Path(raw)):
            out = build.DIST / "_launcher" / build.APP_NAME
            out.mkdir(parents=True)
            (out / build.EXE_NAME).touch()
            with (
                patch.object(build, "_require_icon", return_value=b"icon"),
                patch.object(build.subprocess, "run") as compile_launcher,
            ):
                build._build_launcher()
                build._build_launcher()
                compile_launcher.assert_called_once()
                args = ("--hidden-import", "packaging.markers")
                with patch.object(build, "_LAUNCHER_IMPORT_ARGS", args):
                    build._build_launcher()
                self.assertEqual(compile_launcher.call_count, 2)
                self.assertIn(args[1], compile_launcher.call_args.args[0])


class TestPlaceSdkWheel(unittest.TestCase):
    """接口件落进随包 wheel 目录"""

    def test_verified_wheel_lands_in_seed_dir(self) -> None:
        """核过指纹的接口件落盘到 `_finshin`"""
        name = "finshin_sdk-0.1.0-py3-none-any.whl"

        def fake_download(_urls: object, target: Path, _sha256: str = "") -> None:
            target.write_bytes(b"sdk")

        with TemporaryDirectory() as raw:
            seed = Path(raw)
            with (
                patch.object(build, "sdk_version", lambda _root: "0.1.0"),
                patch.object(build, "remote_sdk_digest", lambda _version: "abc"),
                patch.object(build, "release_mirrors", lambda: ("m/",)),
                patch.object(build.net_channel, "download_verified", fake_download),
            ):
                out = build._place_sdk_wheel(seed)

            self.assertEqual(out, seed / name)
            self.assertEqual((seed / name).read_bytes(), b"sdk")


class TestBundledWheels(unittest.TestCase):
    """内置件按干净树构建"""

    def _repo(self, root: Path, dirname: str, name: str, version: str) -> Path:
        """造一只带项目声明的子仓"""
        repo = root / dirname
        repo.mkdir()
        (repo / "pyproject.toml").write_text(
            f'[project]\nname = "{name}"\nversion = "{version}"\n',
            encoding="utf-8",
        )
        return repo

    def _wheel_path(self, out: Path, name: str, version: str) -> Path:
        """按项目名与版本拼出 wheel 文件位置"""
        return out / f"{name.replace('-', '_')}-{version}-py3-none-any.whl"

    def setUp(self) -> None:
        self.enterContext(patch.object(build, "sdk_version", return_value="0.4.0"))

    def _fake_run(
        self, dirty: str = "", *, payload: bool = True, requires: str = ">=0.4,<0.5"
    ):
        """git 状态按给定输出回，uv 构建写出一只 wheel"""

        def run(args: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
            if args[0] == "git":
                return subprocess.CompletedProcess(args, 0, dirty, "")
            out = Path(args[args.index("--out-dir") + 1])
            repo = Path(args[-1])
            name = pack_spec.project_name(repo)
            version = pack_spec.local_version(repo)
            wheel = self._wheel_path(out, name, version)
            package = name.replace("-", "_")
            entries = (
                (f"{package}/entry.py", f"{package}/declaration.py")
                if payload
                else (f"{package}/entry.py",)
            )
            with zipfile.ZipFile(wheel, "w") as archive:
                for entry in entries:
                    archive.writestr(entry, "")
                archive.writestr(
                    f"{package}-{version}.dist-info/METADATA",
                    f"Requires-Dist: finshin-sdk{requires}\n",
                )
            (out / ".gitignore").write_text("*", encoding="utf-8")
            return subprocess.CompletedProcess(args, 0, "", "")

        return run

    def test_builds_each_clean_repo(self) -> None:
        """干净子仓逐只构建，产出文件名与声明对上"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            repo_root = root / "bundled"
            repo_root.mkdir()
            self._repo(repo_root, "help", "finshin-bundled-help", "0.1.0")
            self._repo(repo_root, "grant", "finshin-bundled-grant", "0.2.0")
            seed = root / "seed"
            seed.mkdir()
            with (
                patch.object(build, "ROOT", root),
                patch.object(build, "_BUNDLED_ROOT", repo_root),
                patch.object(build.subprocess, "run", self._fake_run()),
            ):
                built = build._build_bundled_wheels(seed)

            self.assertFalse((seed / ".gitignore").exists())

        self.assertEqual(
            [wheel.name for wheel in built],
            [
                "finshin_bundled_grant-0.2.0-py3-none-any.whl",
                "finshin_bundled_help-0.1.0-py3-none-any.whl",
            ],
        )

    def test_missing_or_conflicting_sdk_requirement_stops(self) -> None:
        """缺版本区间或指定 SDK 不满足时点名拒绝打包"""
        for requires in ("", ">=0.5", "<0.4"):
            with self.subTest(requires=requires), TemporaryDirectory() as raw:
                root = Path(raw)
                repos = root / "bundled"
                repos.mkdir()
                self._repo(repos, "help", "finshin-bundled-help", "1.0.0")
                seed = root / "seed"
                seed.mkdir()
                with (
                    patch.object(build, "_BUNDLED_ROOT", repos),
                    patch.object(
                        build.subprocess, "run", self._fake_run(requires=requires)
                    ),
                    self.assertRaisesRegex(
                        SystemExit, "finshin_bundled_help.*SDK 0.4.0"
                    ),
                ):
                    build._build_bundled_wheels(seed)

    def test_dirty_repo_stops(self) -> None:
        """子仓树不净即中止，点名那只仓"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            repo_root = root / "bundled"
            repo_root.mkdir()
            self._repo(repo_root, "help", "finshin-bundled-help", "0.1.0")
            seed = root / "seed"
            seed.mkdir()
            with (
                patch.object(build, "ROOT", root),
                patch.object(build, "_BUNDLED_ROOT", repo_root),
                patch.object(build.subprocess, "run", self._fake_run(" M src/x.py\n")),
                self.assertRaises(SystemExit) as caught,
            ):
                build._build_bundled_wheels(seed)

        self.assertIn("help", str(caught.exception))

    def test_missing_output_stops(self) -> None:
        """构建跑完却没有对应 wheel 即中止，点名项目名"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            repo_root = root / "bundled"
            repo_root.mkdir()
            self._repo(repo_root, "help", "finshin-bundled-help", "0.1.0")
            seed = root / "seed"
            seed.mkdir()

            def fake_run(
                args: list[str], **_kwargs: object
            ) -> subprocess.CompletedProcess[str]:
                return subprocess.CompletedProcess(args, 0, "", "")

            with (
                patch.object(build, "ROOT", root),
                patch.object(build, "_BUNDLED_ROOT", repo_root),
                patch.object(build.subprocess, "run", fake_run),
                self.assertRaises(SystemExit) as caught,
            ):
                build._build_bundled_wheels(seed)

        self.assertIn("finshin-bundled-help", str(caught.exception))

    def test_wheel_missing_payload_stops(self) -> None:
        """wheel 内缺包内声明即中止，点名 wheel 与缺件"""
        with TemporaryDirectory() as raw:
            root = Path(raw)
            repo_root = root / "bundled"
            repo_root.mkdir()
            self._repo(repo_root, "help", "finshin-bundled-help", "0.1.0")
            seed = root / "seed"
            seed.mkdir()
            with (
                patch.object(build, "ROOT", root),
                patch.object(build, "_BUNDLED_ROOT", repo_root),
                patch.object(build.subprocess, "run", self._fake_run(payload=False)),
                self.assertRaises(SystemExit) as caught,
            ):
                build._build_bundled_wheels(seed)

        message = str(caught.exception)
        self.assertIn("finshin_bundled_help-0.1.0-py3-none-any.whl", message)
        self.assertIn("finshin_bundled_help/declaration.py", message)


if __name__ == "__main__":
    unittest.main()
