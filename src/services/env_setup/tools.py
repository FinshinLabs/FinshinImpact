"""下载件取回落位

- 单文件直下与压缩包取一份两种落法，落位到 runtime 的 tools 目录
- 先认宿主落位再认系统搜索路径，已装不重下
- 镜像按序轮询，核指纹不符换下一源，全部源失手即记失败
- 先收在内存里核指纹，再落 .part 改名，半截件不留盘
"""

import asyncio
import os
import shutil
import tarfile
import zipfile
from collections.abc import Sequence
from io import BytesIO
from pathlib import PurePosixPath
from typing import Literal
from urllib.parse import urlsplit

from finshin_sdk.contracts import ToolSpec
from finshin_sdk.exceptions import NetworkError
from skin.messages import PluginMessage
from system.digest import bytes_digest
from system.links import mirror_sources
from utils.network import GitClient

from .subprocess_ops import ProgressCallback, emit
from .toolchain import GITHUB_MIRRORS, TOOLS_DIR

# 半截件后缀，与 wheel 取件同值
_PART_SUFFIX = ".part"

_TIMEOUT_DOWNLOAD = 120.0  # 单件下载超时 2 分钟

# 支持的压缩包扩展名
_ARCHIVE_ZIP = "zip"
_ARCHIVE_TAR = "tar"
_TAR_ARCHIVES = frozenset({"tar.gz", "tgz", _ARCHIVE_TAR})
_ARCHIVES = frozenset({_ARCHIVE_ZIP, *_TAR_ARCHIVES})

# 逐件下载的结果档
_OUT_OK = "ok"
_OUT_BAD = "bad"
_OUT_FAIL = "fail"

_IS_WINDOWS = os.name == "nt"
_EXE_SUFFIX = ".exe"
_EXEC_MODE = 0o755


def is_tool_installed(spec: ToolSpec) -> bool:
    """判断下载件是否已可用

    - 先认宿主落位，不在场再沿系统搜索路径找同名可执行文件
    """
    name = _tool_file_name(spec)
    if not name:
        return False
    if (TOOLS_DIR / name).is_file():
        return True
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
        if is_tool_installed(spec):
            continue
        if _declaration_bad(spec):
            emit(on_line, PluginMessage.TOOL_BAD.format(name=spec.name))
            failed.append(spec.name)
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

    - 指纹不符换下一源，全源失手交失败
    - 取回字节里取不出声明的那一份按非法声明交出
    """
    target = TOOLS_DIR / _tool_file_name(spec)
    part = target.with_name(target.name + _PART_SUFFIX)
    for source in mirror_sources(spec.url, GITHUB_MIRRORS):
        try:
            body = await GitClient.get_file(source, _TIMEOUT_DOWNLOAD)
        except NetworkError:
            continue
        if bytes_digest(body) != spec.sha256:
            emit(on_line, PluginMessage.TOOL_SHA.format(name=spec.name))
            continue
        payload = _member_bytes(spec, body)
        if payload is None:
            return _OUT_BAD
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            part.write_bytes(payload)
            part.replace(target)
        except OSError:
            part.unlink(missing_ok=True)
            return _OUT_FAIL
        if not _IS_WINDOWS:
            os.chmod(target, _EXEC_MODE)
        return _OUT_OK
    return _OUT_FAIL


def _tool_file_name(spec: ToolSpec) -> str:
    """落位文件名，声明没写 exe 时取包内成员或直链末段

    - Windows 侧补 .exe，其余平台原样
    """
    name = (
        spec.exe
        or PurePosixPath(spec.member).name
        or PurePosixPath(urlsplit(spec.url).path).name
    )
    if _IS_WINDOWS and name and not name.lower().endswith(_EXE_SUFFIX):
        name += _EXE_SUFFIX
    return name


def _declaration_bad(spec: ToolSpec) -> bool:
    """整份声明是否缺件或取值不合支持集"""
    if not spec.url or not spec.sha256:
        return True
    if not spec.archive:
        return False
    if spec.archive not in _ARCHIVES:
        return True
    return _member_bad(spec.member)


def _member_bad(member: str) -> bool:
    """包内路径是否为空、带反斜杠、绝对路径或含上跳段"""
    path = PurePosixPath(member)
    return not member or "\\" in member or path.is_absolute() or ".." in path.parts


def _member_bytes(spec: ToolSpec, body: bytes) -> bytes | None:
    """从取回字节里取出声明的那一份

    - 单文件原样交出，压缩包按扩展名走 zip 或 tar
    - 找不到、读不出或指向目录交出 None
    """
    if not spec.archive:
        return body
    try:
        if spec.archive == _ARCHIVE_ZIP:
            return _zip_member(body, spec.member)
        return _tar_member(body, spec.member, spec.archive)
    except (OSError, KeyError, zipfile.BadZipFile, tarfile.TarError):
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
