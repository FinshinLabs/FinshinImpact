"""下载件取回落位的单元测试

- 单文件直下与压缩包取一份两种落法，有指纹先核对，没有就按内容记账
- 镜像按序轮询，指纹不符换下一源
- 全部源失手即记失败，半截件不留盘
- 包内路径只认精确成员，不存在或带上跳段一律拒收
- 声明非法即点名，不查已装也不联网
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

_PATH = "owner/repo/releases/download/v1/ffmpeg"
_OFFICIAL = f"https://github.com/{_PATH}"
_MIRROR = "https://gh-proxy.com/"
_MIRROR2 = "https://ghproxy.net/"
_MIRRORS = (_MIRROR, _MIRROR2)


def _spec(**overrides: str) -> ToolSpec:
    """拼一份下载件声明，未写的取默认值"""
    fields = {
        "name": "ffmpeg",
        "path": _PATH,
        "member": "",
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

    def _install(
        self, fetch: AsyncMock, spec: ToolSpec, api: AsyncMock | None = None
    ) -> list[str]:
        """喂 API 与取件替跑一遍安装"""
        api = api or AsyncMock(return_value={})
        with (
            patch.object(tools.GitClient, "get_file", fetch),
            patch.object(tools.GitClient, "get_api", api),
        ):
            return tools.install_tools([spec], self.on_line.append)


class TestInstallSingleFile(_InstallBase):
    """单文件直下"""

    def test_single_file_lands(self) -> None:
        """无 API 指纹的单文件直接落位并写入索引"""
        body = b"ffmpeg binary for tests"
        fetch = AsyncMock(return_value=body)
        failed = self._install(fetch, _spec())

        self.assertEqual(failed, [])
        name = tools._tool_file_name(_spec())
        self.assertEqual((self.tools_dir / name).read_bytes(), body)
        self.assertEqual(
            sorted(item.name for item in self.tools_dir.iterdir()),
            ["downloaded.json", name],
        )

    def test_first_source_prefixed_by_mirror(self) -> None:
        """首个取件地址由首发镜像拼出"""
        body = b"mirror bytes"
        fetch = AsyncMock(return_value=body)
        self._install(fetch, _spec())

        self.assertEqual(fetch.call_args.args[0], f"{_MIRROR}{_OFFICIAL}")

    def test_second_source_succeeds_after_sha_mismatch(self) -> None:
        """首源指纹不符即换下一源，第二源成功后落位"""
        body = b"good bytes"
        good = hashlib.sha256(body).hexdigest()
        fetch = AsyncMock(side_effect=[b"wrong bytes", body])
        api = AsyncMock(
            return_value={"assets": [{"name": "ffmpeg", "digest": f"sha256:{good}"}]}
        )
        failed = self._install(fetch, _spec(), api)

        self.assertEqual(failed, [])
        self.assertEqual(fetch.await_count, 2)
        self.assertEqual(fetch.await_args.args[0], f"{_MIRROR2}{_OFFICIAL}")
        self.assertEqual(
            (self.tools_dir / tools._tool_file_name(_spec())).read_bytes(), body
        )

    def test_all_sources_failed_no_residue(self) -> None:
        """全源取不回即记失败，半截件不留盘"""
        fetch = AsyncMock(side_effect=NetworkError("取不回"))
        failed = self._install(fetch, _spec())

        self.assertEqual(failed, ["ffmpeg"])
        remaining = list(self.tools_dir.iterdir()) if self.tools_dir.exists() else []
        self.assertEqual(remaining, [])

    def test_api_digest_fallback_is_recorded_and_reused(self) -> None:
        """API 无指纹时记下本地计算值，复装按记录核验"""
        body = b"calculated locally"
        fetch = AsyncMock(return_value=body)
        api = AsyncMock(return_value={"assets": [{"name": "ffmpeg"}]})

        self.assertEqual(self._install(fetch, _spec(), api), [])
        recorded = tools._recorded_digests(self.tools_dir)["ffmpeg"]
        self.assertEqual(recorded, hashlib.sha256(body).hexdigest())
        target = self.tools_dir / tools._tool_file_name(_spec())
        target.unlink()

        fetch = AsyncMock(side_effect=[b"wrong bytes", body])
        api = AsyncMock(side_effect=AssertionError("recorded digest should be reused"))
        self.assertEqual(self._install(fetch, _spec(), api), [])
        self.assertEqual(fetch.await_count, 2)
        self.assertEqual(target.read_bytes(), body)
        api.assert_not_awaited()


class TestInstallDeclarations(_InstallBase):
    """声明非法即点名，不联网"""

    def _assert_bad(self, spec: ToolSpec) -> None:
        """断言点名失败且取件与查摘要都没发起"""
        fetch = AsyncMock(return_value=b"anything")
        api = AsyncMock(return_value={})
        self.assertEqual(self._install(fetch, spec, api), [spec.name])
        fetch.assert_not_awaited()
        api.assert_not_awaited()

    def test_name_with_separator_rejected(self) -> None:
        """工具名带分隔符即非法"""
        self._assert_bad(_spec(name="bin/ffmpeg"))

    def test_path_with_host_rejected(self) -> None:
        """path 带主机名即非法"""
        self._assert_bad(_spec(path="https://example.com/ffmpeg"))

    def test_path_with_parent_segment_rejected(self) -> None:
        """path 含上跳段即非法"""
        self._assert_bad(_spec(path="owner/repo/releases/download/../ffmpeg"))

    def test_single_file_with_member_rejected(self) -> None:
        """单文件写了 member 即非法"""
        self._assert_bad(_spec(member="bin/ffmpeg"))

    def test_archive_without_member_rejected(self) -> None:
        """压缩包缺 member 即非法"""
        self._assert_bad(_spec(path="owner/repo/releases/download/v1/ffmpeg.zip"))

    def test_member_with_drive_rejected(self) -> None:
        """成员带盘符即非法"""
        self._assert_bad(
            _spec(
                path="owner/repo/releases/download/v1/ffmpeg.zip",
                member="C:ffmpeg",
            )
        )

    def test_member_with_nul_rejected(self) -> None:
        """成员含 NUL 即非法"""
        self._assert_bad(
            _spec(
                path="owner/repo/releases/download/v1/ffmpeg.zip",
                member="bin/ff\x00mpeg",
            )
        )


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
                path="owner/repo/releases/download/v1/ffmpeg.zip",
                member="bin/ffmpeg",
            ),
        )

        self.assertEqual(failed, [])
        name = tools._tool_file_name(_spec())
        self.assertEqual((self.tools_dir / name).read_bytes(), payload)
        self.assertEqual(
            sorted(item.name for item in self.tools_dir.iterdir()),
            ["downloaded.json", name],
        )

    def test_tar_member_lands(self) -> None:
        """tar.gz 同样只取声明的那一份"""
        payload = b"tarred ffmpeg"
        body = _tar_body({"release/ffmpeg": payload, "release/LICENSE": b"text"})
        fetch = AsyncMock(return_value=body)
        failed = self._install(
            fetch,
            _spec(
                path="owner/repo/releases/download/v1/ffmpeg.tar.gz",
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
                path="owner/repo/releases/download/v1/ffmpeg.zip",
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
                path="owner/repo/releases/download/v1/ffmpeg.zip",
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
