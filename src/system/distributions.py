"""发行件的已装版本与依赖要求

- 已装版本取包元数据，不在场交出空串
- 从 wheel、元数据或依赖声明里取指定发行件的版本要求
"""

import importlib.metadata
import zipfile
from collections.abc import Sequence
from email.parser import BytesHeaderParser
from pathlib import Path

from packaging.requirements import InvalidRequirement, Requirement
from packaging.utils import canonicalize_name

_MARKER_SEP = ";"

# 多条约束的排布次序，下限在前、上限在后
_CLAUSE_OPS = (">=", ">", "==", "~=", "!=", "<=", "<")


def installed_version(distribution: str) -> str:
    """取已装包的版本

    - 不在场交出空串
    """
    try:
        return importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        return ""


def wheel_metadata(path: Path) -> bytes:
    """读取 wheel 内的发行件元数据，缺失或读不出时返回空字节串"""
    try:
        with zipfile.ZipFile(path) as archive:
            names = [
                item
                for item in archive.namelist()
                if item.endswith(".dist-info/METADATA")
            ]
            return archive.read(names[0]) if len(names) == 1 else b""
    except (OSError, KeyError, zipfile.BadZipFile):
        return b""


def metadata_requires(metadata: bytes, distribution: str) -> str | None:
    """读取元数据中的依赖要求，缺声明时返回空串，无效时返回 None"""
    headers = BytesHeaderParser().parsebytes(metadata)
    pins = [str(value) for value in headers.get_all("Requires-Dist", [])]
    return _active_requires(pins, distribution)


def requires_of(pins: Sequence[str], distribution: str) -> str:
    """读取首条以指定分发名开头的依赖声明

    - 去掉附加功能名和环境条件，保留约束原文与顺序
    - 发布环境只装接口包，发布工具副本见 `gen_release._sdk_requires`，两处改动须同步
    """
    for pin in pins:
        text = str(pin).strip()
        if not text.startswith(distribution):
            continue
        spec = text[len(distribution) :].strip()
        if spec.startswith("["):
            _, _, spec = spec.partition("]")
            spec = spec.strip()
        return spec.partition(_MARKER_SEP)[0].strip()

    return ""


def _active_requires(pins: Sequence[str], distribution: str) -> str | None:
    """合并环境标记生效的全部版本要求，下限在前、上限在后"""
    want = canonicalize_name(distribution)
    clauses: list[str] = []
    for pin in pins:
        try:
            requirement = Requirement(pin)
        except InvalidRequirement:
            return None
        if canonicalize_name(requirement.name) != want:
            continue
        if requirement.marker and not requirement.marker.evaluate():
            continue
        if not requirement.specifier:
            return None
        clauses.extend(str(spec) for spec in requirement.specifier)
    clauses.sort(key=_clause_rank)
    return ",".join(clauses)


def _clause_rank(clause: str) -> int:
    """约束的排序档位"""
    return next(
        (index for index, op in enumerate(_CLAUSE_OPS) if clause.startswith(op)),
        len(_CLAUSE_OPS),
    )
