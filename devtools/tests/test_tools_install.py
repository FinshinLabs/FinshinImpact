"""下载件取回落位的单元测试

- 单文件直下与压缩包取一份两种落法，核过指纹才落位
- 镜像按序轮询，指纹不符换下一源
- 全部源失手即记失败，半截件不留盘
- 包内路径只认精确成员，不存在或带上跳段一律拒收
- 已装的先认宿主落位，再认系统搜索路径
"""

import hashlib
import io
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.contracts import ToolSpec
from finshin_sdk.exceptions import NetworkError
from services.env_setup import tools

_OFFICIAL = "https://example.invalid/tools/ffmpeg-release.zip"
_MIRROR = "https://gh-proxy.com/"
_MIRROR2 = "https://ghproxy.net/"
_MIRRORS = (_MIRROR, _MIRROR2)


def _spec(**overrides: str) -> ToolSpec:
    """拼一份下载件声明，未写的取默认值"""
    fields = {
        "name": "ffmpeg",
        "url": _OFFICIAL,
        "sha256": "0" * 64,
        "archive": "",
        "member": "",
        "exe": "ffmpeg",
    }
    fields.update(overrides)
    return ToolSpec(**fields)


def _zip_body(members: dict[str, bytes]) -> bytes:
    """把给定成员压成一个 zip 的字节"""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, body in members.items():
            archive.writestr(name, body)
    return buffer.getvalue()


def _tar_body(members: dict[str, bytes]) -> bytes:
    """把给定成员压成一个 tar.gz 的字节"""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as archive:
        for name, body in members.items():
            info = tarfile.TarInfo(name)
            info.size = len(body)
            archive.addfile(info, io.BytesIO(body))
    return buffer.getvalue()


class _InstallBase(unittest.TestCase):
    """把落位目录换成临时目录"""

    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tools_dir = Path(holder.name) / "tools"
        patcher = patch.object(tools, "TOOLS_DIR", self.tools_dir)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.on_line = []

    def _install(self, fetch: AsyncMock, spec: ToolSpec) -> list[str]:
        """喂取件替跑一遍安装"""
        with patch.object(tools.GitClient, "get_file", fetch):
            return tools.install_tools([spec], self.on_line.append)


class TestInstallSingleFile(_InstallBase):
    """单文件直下"""

    def test_single_file_lands(self) -> None:
        """指纹相符的单文件落位且内容一致"""
        body = b"ffmpeg binary for tests"
        fetch = AsyncMock(return_value=body)
        failed = self._install(fetch, _spec(sha256=hashlib.sha256(body).hexdigest()))

        self.assertEqual(failed, [])
        name = tools._tool_file_name(_spec())
        self.assertEqual((self.tools_dir / name).read_bytes(), body)
        self.assertEqual(sorted(item.name for item in self.tools_dir.iterdir()), [name])

    def test_first_source_prefixed_by_mirror(self) -> None:
        """首个取件地址由首发镜像拼出"""
        body = b"mirror bytes"
        fetch = AsyncMock(return_value=body)
        self._install(fetch, _spec(sha256=hashlib.sha256(body).hexdigest()))

        self.assertEqual(fetch.call_args.args[0], f"{_MIRROR}{_OFFICIAL}")

    def test_second_source_succeeds_after_sha_mismatch(self) -> None:
        """首源指纹不符即换下一源，第二源成功后落位"""
        body = b"good bytes"
        good = hashlib.sha256(body).hexdigest()
        fetch = AsyncMock(side_effect=[b"wrong bytes", body])
        failed = self._install(fetch, _spec(sha256=good))

        self.assertEqual(failed, [])
        self.assertEqual(fetch.await_count, 2)
        self.assertEqual(fetch.await_args.args[0], f"{_MIRROR2}{_OFFICIAL}")
        self.assertEqual(
            (self.tools_dir / tools._tool_file_name(_spec())).read_bytes(), body
        )

    def test_all_sources_failed_no_residue(self) -> None:
        """全源取不回即记失败，半截件不留盘"""
        fetch = AsyncMock(side_effect=NetworkError("取不回"))
        failed = self._install(fetch, _spec(sha256="f" * 64))

        self.assertEqual(failed, ["ffmpeg"])
        remaining = list(self.tools_dir.iterdir()) if self.tools_dir.exists() else []
        self.assertEqual(remaining, [])

    def test_missing_sha_fails_without_network(self) -> None:
        """声明缺指纹即直接记失败，不发网络请求"""
        fetch = AsyncMock(return_value=b"anything")
        failed = self._install(fetch, _spec(sha256=""))

        self.assertEqual(failed, ["ffmpeg"])
        fetch.assert_not_awaited()


class TestInstallArchive(_InstallBase):
    """压缩包只取声明的成员"""

    def test_zip_only_member_lands(self) -> None:
        """zip 只取声明的那一份，其余成员不落盘"""
        payload = b"packed ffmpeg"
        body = _zip_body(
            {"bin/ffmpeg": payload, "bin/ffprobe": b"other tool", "README": b"notes"}
        )
        fetch = AsyncMock(return_value=body)
        failed = self._install(
            fetch,
            _spec(
                url="https://example.invalid/tools/ffmpeg.zip",
                sha256=hashlib.sha256(body).hexdigest(),
                archive="zip",
                member="bin/ffmpeg",
            ),
        )

        self.assertEqual(failed, [])
        name = tools._tool_file_name(_spec())
        self.assertEqual((self.tools_dir / name).read_bytes(), payload)
        self.assertEqual(sorted(item.name for item in self.tools_dir.iterdir()), [name])

    def test_tar_member_lands(self) -> None:
        """tar.gz 同样只取声明的那一份"""
        payload = b"tarred ffmpeg"
        body = _tar_body({"release/ffmpeg": payload, "release/LICENSE": b"text"})
        fetch = AsyncMock(return_value=body)
        failed = self._install(
            fetch,
            _spec(
                url="https://example.invalid/tools/ffmpeg.tar.gz",
                sha256=hashlib.sha256(body).hexdigest(),
                archive="tar.gz",
                member="release/ffmpeg",
            ),
        )

        self.assertEqual(failed, [])
        self.assertEqual(
            (self.tools_dir / tools._tool_file_name(_spec())).read_bytes(), payload
        )

    def test_member_missing_rejected(self) -> None:
        """包内没有声明的成员即拒收，不落盘"""
        body = _zip_body({"bin/ffmpeg": b"packed"})
        fetch = AsyncMock(return_value=body)
        failed = self._install(
            fetch,
            _spec(
                url="https://example.invalid/tools/ffmpeg.zip",
                sha256=hashlib.sha256(body).hexdigest(),
                archive="zip",
                member="bin/absent",
            ),
        )

        self.assertEqual(failed, ["ffmpeg"])
        self.assertFalse((self.tools_dir / tools._tool_file_name(_spec())).exists())

    def test_member_with_parent_rejected(self) -> None:
        """成员路径含上跳段即按非法声明拒收，不取件"""
        fetch = AsyncMock(return_value=b"anything")
        failed = self._install(
            fetch,
            _spec(
                url="https://example.invalid/tools/ffmpeg.zip",
                sha256="0" * 64,
                archive="zip",
                member="../escape",
            ),
        )

        self.assertEqual(failed, ["ffmpeg"])
        fetch.assert_not_awaited()


class TestIsToolInstalled(unittest.TestCase):
    """已装判定"""

    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tools_dir = Path(holder.name) / "tools"
        patcher = patch.object(tools, "TOOLS_DIR", self.tools_dir)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_host_location_hit(self) -> None:
        """宿主落位在场即判已装，不查系统路径"""
        self.tools_dir.mkdir(parents=True)
        (self.tools_dir / tools._tool_file_name(_spec())).write_bytes(b"bin")
        which = patch.object(tools.shutil, "which", return_value=None)
        with which as spy:
            self.assertTrue(tools.is_tool_installed(_spec()))
        spy.assert_not_called()

    def test_path_fallback(self) -> None:
        """宿主落位不在场时沿系统搜索路径兜底"""
        with patch.object(tools.shutil, "which", return_value="/usr/bin/ffmpeg"):
            self.assertTrue(tools.is_tool_installed(_spec()))

    def test_nowhere_absent(self) -> None:
        """两路都无即判未装"""
        with patch.object(tools.shutil, "which", return_value=None):
            self.assertFalse(tools.is_tool_installed(_spec()))


if __name__ == "__main__":
    unittest.main()
