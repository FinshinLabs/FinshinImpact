"""仓形状分节检查

- 按仓族核包根白名单，白名单外条目判硬性
- 抽屉内普通命名、子目录带 __init__.py、assets 只放扁平数据
- 包根 __init__.py 只许 docstring
"""

from __future__ import annotations

import ast
from pathlib import Path
from typing import TYPE_CHECKING

from source_tree import skip_names
from subrepos import discover_subrepos

from finshin_sdk import ADAPTER_KIND, BUNDLED_KIND, PLUGIN_KIND
from finshin_sdk.domain import (
    PLUGIN_DECLARATION_FILE,
    PLUGIN_ENTRY_MODULE,
)

from ._common import Finding

if TYPE_CHECKING:
    from ._common import FileData

# 插件包根白名单
_PLUGIN_ROOT = frozenset(
    {
        "__init__.py",
        f"{PLUGIN_ENTRY_MODULE}.py",
        PLUGIN_DECLARATION_FILE,
        "_routes.py",
        "_config.py",
        "_plan.py",
        "_probe.py",
        "migration",
        "_internal",
        "assets",
    }
)

# 适配器包根白名单
_ADAPTER_ROOT = frozenset(
    {
        "__init__.py",
        f"{PLUGIN_ENTRY_MODULE}.py",
        "_adapter.py",
        "_event.py",
        "_normalize.py",
        "_interaction.py",
        "_router_bridge.py",
        "_config.py",
        "_plan.py",
        "_probe.py",
        "_internal",
        "migration",
        "assets",
    }
)

# 挂载点下第一级目录即仓族，随包与外部插件共用插件白名单
_KIND_ROOTS = {
    PLUGIN_KIND: _PLUGIN_ROOT,
    BUNDLED_KIND: _PLUGIN_ROOT,
    ADAPTER_KIND: _ADAPTER_ROOT,
}

_SKIP_NAMES = skip_names(("cache",))


def check(files: list[FileData]) -> list[Finding]:
    """扫描挂载子仓的包根形状"""
    if not files:
        return []
    root = _root_of(files[0])
    present = {f.rel for f in files if f.path.suffix == ".py"}
    by_rel = {f.rel: f for f in files}
    findings: list[Finding] = []
    for sub in discover_subrepos(root):
        kind = _kind_of(sub.rel)
        if kind is None:
            continue
        allowed = _KIND_ROOTS.get(kind)
        if allowed is None:
            continue
        for src_rel in sub.sources:
            prefix = f"{src_rel}/"
            if not any(rel == src_rel or rel.startswith(prefix) for rel in present):
                continue
            findings.extend(_check_source(root / src_rel, src_rel, allowed, by_rel))
    return findings


def _root_of(file: FileData) -> Path:
    """按相对路径深度回推仓根"""
    return file.path.parents[len(file.rel.split("/")) - 1]


def _kind_of(mount_rel: str) -> str | None:
    """取挂载点下的第一级目录作仓族"""
    parts = mount_rel.split("/")
    return parts[1] if len(parts) > 1 else None


def _check_source(
    src: Path, src_rel: str, allowed: frozenset[str], files: dict[str, FileData]
) -> list[Finding]:
    """核一只仓的包根条目"""
    findings: list[Finding] = []
    for entry in sorted(src.iterdir(), key=lambda p: p.name):
        if entry.name in _SKIP_NAMES or entry.name.startswith("."):
            continue
        rel = f"{src_rel}/{entry.name}"
        if entry.name not in allowed:
            findings.append(_f(rel, f"包根出现白名单外条目 {entry.name}"))
        elif entry.name == "_internal":
            if entry.is_dir():
                findings.extend(_check_internal(entry, rel))
            else:
                findings.append(_f(rel, "包根条目 _internal 应为目录"))
        elif entry.name == "assets":
            findings.extend(_check_assets(entry, rel))
    init = files.get(f"{src_rel}/__init__.py")
    if init is not None:
        findings.extend(_check_init(init))
    return findings


def _check_internal(directory: Path, rel: str) -> list[Finding]:
    """核抽屉内的普通命名与子包 __init__.py"""
    findings: list[Finding] = []
    for entry in sorted(directory.iterdir(), key=lambda p: p.name):
        if entry.name == "__init__.py" or entry.name in _SKIP_NAMES:
            continue
        entry_rel = f"{rel}/{entry.name}"
        if entry.name.startswith("_"):
            findings.append(_f(entry_rel, f"抽屉内条目 {entry.name} 带下划线前缀"))
        if entry.is_dir():
            if not (entry / "__init__.py").is_file():
                findings.append(
                    _f(entry_rel, f"抽屉子目录 {entry.name} 缺 __init__.py")
                )
            findings.extend(_check_internal(entry, entry_rel))
    return findings


def _check_assets(directory: Path, rel: str) -> list[Finding]:
    """核静态资源目录不混 Python 文件、保持扁平"""
    findings: list[Finding] = []
    for entry in sorted(directory.rglob("*"), key=lambda p: p.as_posix()):
        entry_rel = f"{rel}/{entry.relative_to(directory).as_posix()}"
        if entry.is_dir():
            findings.append(_f(entry_rel, "assets 下出现子目录", hard=False))
            continue
        if entry.name == "__init__.py" or entry.suffix == ".py":
            findings.append(_f(entry_rel, "assets 不得放 Python 文件"))
    return findings


def _check_init(file: FileData) -> list[Finding]:
    """包根 __init__.py 只许 docstring"""
    body = file.tree.body
    if (
        len(body) == 1
        and isinstance(body[0], ast.Expr)
        and isinstance(body[0].value, ast.Constant)
        and isinstance(body[0].value.value, str)
    ):
        return []
    return [_f(file.rel, "包根 __init__.py 只许 docstring")]


def _f(rel: str, message: str, hard: bool = True) -> Finding:
    """按仓形状分节构造违规条目"""
    return Finding("仓形状", rel, 1, message, hard)
