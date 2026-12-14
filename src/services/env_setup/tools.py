"""下载件取回落位

- 从 GitHub Release 下载单文件或提取指定压缩包成员
- 用下载索引核验已落位文件和再次取回的内容
- 下载只走配置镜像，失败项交给启动结算
"""

import asyncio
import os
import re
import shutil
import tarfile
import zipfile
from collections.abc import Sequence
from io import BytesIO
from pathlib import PurePosixPath, PureWindowsPath
from typing import Literal

from finshin_sdk.contracts import ToolSpec
from finshin_sdk.exceptions import NetworkError
from skin.messages import PluginMessage
from system.digest import bytes_digest, file_digest
from system.links import mirror_sources
from utils.network import GitClient

from ._digest_index import record_digest as _record_digest
from ._digest_index import recorded_digests as _recorded_digests
from .subprocess_ops import ProgressCallback, emit
from .toolchain import GITHUB_BASE, GITHUB_MIRRORS, TOOLS_DIR

# 落位、解包与结算结果
_PART_SUFFIX = ".part"
_TIMEOUT_DOWNLOAD = 120.0

_ARCHIVE_ZIP = "zip"
_ARCHIVE_TAR = "tar"

_OUT_OK = "ok"
_OUT_BAD = "bad"
_OUT_FAIL = "fail"

_IS_WINDOWS = os.name == "nt"
_EXE_SUFFIX = ".exe"
_EXEC_MODE = 0o755

_PATH_PATTERN = re.compile(
    r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/releases/download/"
    r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
)
_NAME_PATTERN = re.compile(r"[A-Za-z0-9_.-]+")
_SHA256_PATTERN = re.compile(r"[0-9a-fA-F]{64}")


def is_tool_installed(spec: ToolSpec) -> bool:
    """判断下载件是否已可用

    - 先认宿主落位，不在场再沿系统搜索路径找同名可执行文件
    - 落位件存在时，单文件按下载索引里的摘要核对，索引没有记录也算已装
    - 压缩包只认落位件在场，因为索引记的是包体摘要而非解出的那一份
    """
    name = _tool_file_name(spec)
    if not name:
        return False
    target = TOOLS_DIR / name
    if target.is_file():
        if _archive_type(spec.path):
            return True
        recorded = _recorded_digests(TOOLS_DIR).get(spec.name)
        return recorded is None or file_digest(target) == recorded
    return shutil.which(name) is not None


def install_tools(
    specs: Sequence[ToolSpec], on_line: ProgressCallback | None = None
) -> list[str]:
    """逐件取回下载件并落位，交失手的工具名

    - 已装的跳过，声明非法的直接点名
    - 全部源都取不回落位也点名，失败项并入启动结算禁用
    """
    return asyncio.run(_install_tools(list(specs), on_line))


async def _install_tools(
    specs: list[ToolSpec], on_line: ProgressCallback | None
) -> list[str]:
    """逐件下载落位的主流程"""
    failed: list[str] = []
    for spec in specs:
        if _declaration_bad(spec):
            emit(on_line, PluginMessage.TOOL_BAD.format(name=spec.name))
            failed.append(spec.name)
            continue
        if is_tool_installed(spec):
            continue
        emit(on_line, PluginMessage.TOOL_FETCH.format(name=spec.name))
        outcome = await _fetch_tool(spec, on_line)
        if outcome == _OUT_OK:
            continue
        if outcome == _OUT_BAD:
            emit(on_line, PluginMessage.TOOL_BAD.format(name=spec.name))
        else:
            emit(on_line, PluginMessage.TOOL_FAIL.format(name=spec.name))
        failed.append(spec.name)
    return failed


async def _fetch_tool(spec: ToolSpec, on_line: ProgressCallback | None) -> str:
    """按镜像序列逐源取件并落位

    - 本机索引有记录就先按记录核对，没有才查 GitHub 资产摘要
    - 期望摘要与实际不符时换下一源
    - 期望摘要不可用时不拦，按下载内容计算并记入本机索引
    """
    target = TOOLS_DIR / _tool_file_name(spec)
    part = target.with_name(target.name + _PART_SUFFIX)
    recorded = _recorded_digests(TOOLS_DIR).get(spec.name)
    api_digest = None if recorded else await _api_asset_digest(spec)
    expected_asset = recorded or api_digest
    official = f"{GITHUB_BASE.rstrip('/')}/{spec.path}"
    for source in mirror_sources(official, GITHUB_MIRRORS):
        try:
            body = await GitClient.get_file(source, _TIMEOUT_DOWNLOAD)
        except NetworkError:
            continue
        if expected_asset and bytes_digest(body) != expected_asset:
            emit(on_line, PluginMessage.TOOL_SHA.format(name=spec.name))
            continue
        payload = _member_bytes(spec, body)
        if payload is None:
            return _OUT_BAD
        body_digest = bytes_digest(body)
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            part.write_bytes(payload)
            part.replace(target)
        except OSError:
            part.unlink(missing_ok=True)
            return _OUT_FAIL
        if not _IS_WINDOWS:
            os.chmod(target, _EXEC_MODE)
        if not _record_digest(TOOLS_DIR, spec.name, body_digest):
            return _OUT_FAIL
        return _OUT_OK
    return _OUT_FAIL


async def _api_asset_digest(spec: ToolSpec) -> str | None:
    """查 GitHub Release 资产自报的 sha256 摘要

    - 直连发布接口，不经下载镜像
    - 摘要覆盖整个资产文件，压缩包也是包体而非成员
    - 查不到、格式不合或请求失败都交出 None
    """
    owner, repo, _, _, tag, filename = spec.path.split("/")
    try:
        release = await GitClient.get_api(
            f"repos/{owner}/{repo}/releases/tags/{tag}", _TIMEOUT_DOWNLOAD
        )
    except NetworkError:
        return None
    if not isinstance(release, dict):
        return None
    assets = release.get("assets", ())
    if not isinstance(assets, list):
        return None
    for asset in assets:
        if not isinstance(asset, dict) or asset.get("name") != filename:
            continue
        digest = asset.get("digest", "")
        if isinstance(digest, str) and digest.startswith("sha256:"):
            value = digest.removeprefix("sha256:")
            if _SHA256_PATTERN.fullmatch(value):
                return value.lower()
    return None


def _tool_file_name(spec: ToolSpec) -> str:
    """按声明名落位，Windows 侧补 `.exe`"""
    name = spec.name
    if _IS_WINDOWS and name and not name.lower().endswith(_EXE_SUFFIX):
        name += _EXE_SUFFIX
    return name


def _archive_type(path: str) -> str:
    filename = path.rsplit("/", 1)[-1].lower()
    if filename.endswith(".tar.gz"):
        return "tar.gz"
    if filename.endswith(".tgz"):
        return "tgz"
    if filename.endswith(".tar"):
        return _ARCHIVE_TAR
    if filename.endswith(".zip"):
        return _ARCHIVE_ZIP
    return ""


def _declaration_bad(spec: ToolSpec) -> bool:
    """校验工具名、GitHub 仓内路径与压缩包成员"""
    if (
        not _NAME_PATTERN.fullmatch(spec.name)
        or spec.name in {".", ".."}
        or not _PATH_PATTERN.fullmatch(spec.path)
        or any(part in {".", ".."} for part in spec.path.split("/"))
    ):
        return True
    archive = _archive_type(spec.path)
    if archive:
        return _member_bad(spec.member)
    return bool(spec.member)


def _member_bad(member: str) -> bool:
    """包内路径是否为空、带反斜杠、绝对路径、盘符相对、含上跳段或 NUL"""
    path = PurePosixPath(member)
    windows_path = PureWindowsPath(member)
    return (
        not member
        or "\\" in member
        or path.is_absolute()
        or windows_path.is_absolute()
        or bool(windows_path.drive)
        or ".." in path.parts
        or "\x00" in member
    )


def _member_bytes(spec: ToolSpec, body: bytes) -> bytes | None:
    """从取回字节里取出声明的那一份

    - 单文件原样交出，压缩包按路径后缀走 zip 或 tar
    - 找不到、读不出或指向目录交出 None
    """
    archive = _archive_type(spec.path)
    if not archive:
        return body
    try:
        if archive == _ARCHIVE_ZIP:
            return _zip_member(body, spec.member)
        return _tar_member(body, spec.member, archive)
    except (
        OSError,
        KeyError,
        EOFError,
        ValueError,
        zipfile.BadZipFile,
        tarfile.TarError,
    ):
        return None


def _zip_member(body: bytes, member: str) -> bytes | None:
    """zip 内按精确路径取一份"""
    with zipfile.ZipFile(BytesIO(body)) as archive:
        info = archive.getinfo(member)
        if info.is_dir():
            return None
        return archive.read(info)


def _tar_member(body: bytes, member: str, archive: str) -> bytes | None:
    """tar 家族内按精确路径取一份"""
    mode: Literal["r", "r:gz"] = "r" if archive == _ARCHIVE_TAR else "r:gz"
    with tarfile.open(fileobj=BytesIO(body), mode=mode) as handle:
        info = handle.getmember(member)
        if not info.isfile():
            return None
        data = handle.extractfile(info)
        return data.read() if data is not None else None
