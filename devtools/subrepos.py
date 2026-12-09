"""挂载子仓发现

- 装载根下逐份声明文件找带 package-dir 改名映射的子仓
- 闸门目标与仓形状检查共用这一份
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

from finshin_sdk import PROJECT_MANIFEST_FILE

_MOUNT_ROOT = "finshin"

# 构建产物与缓存目录里的声明文件不参与发现
_IGNORED_PARTS = frozenset({"build", "dist", "__pycache__", ".git"})
_IGNORED_SUFFIXES = (".egg-info",)


def _ignored(parts: tuple[str, ...]) -> bool:
    """路径里带构建目录或 egg-info 副本即跳过"""
    return bool(_IGNORED_PARTS & set(parts)) or any(
        part.endswith(_IGNORED_SUFFIXES) for part in parts
    )


@dataclass(frozen=True)
class _Subrepo:
    """一只按改名声明发现的挂载子仓"""

    rel: str
    sources: tuple[str, ...]
    tests: str | None


def discover_subrepos(root: Path) -> tuple[_Subrepo, ...]:
    """装载根下逐份声明文件找子仓，带 package-dir 改名映射的才算"""
    mounts = root / _MOUNT_ROOT
    if not mounts.is_dir():
        return ()
    found: list[_Subrepo] = []
    for cfg in sorted(mounts.rglob(PROJECT_MANIFEST_FILE)):
        if _ignored(cfg.relative_to(mounts).parts):
            continue
        dirs = _package_dirs(cfg)
        if not dirs:
            continue
        rel = cfg.parent.relative_to(root).as_posix()
        sources = tuple(sorted(f"{rel}/{d}" for d in dirs))
        tests = f"{rel}/tests" if (cfg.parent / "tests").is_dir() else None
        found.append(_Subrepo(rel, sources, tests))
    return tuple(found)


def subrepo_sources(root: Path) -> tuple[str, ...]:
    """各子仓源码目录，没挂载时回空表"""
    return tuple(sorted(d for sub in discover_subrepos(root) for d in sub.sources))


def subrepo_tests(root: Path) -> tuple[str, ...]:
    """各子仓带用例目录的位置，没挂载时回空表"""
    return tuple(sorted(sub.tests for sub in discover_subrepos(root) if sub.tests))


def _package_dirs(cfg: Path) -> tuple[str, ...]:
    """读声明里的包名到目录映射，缺项或读不动回空表"""
    try:
        data = tomllib.loads(cfg.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return ()
    mapping = data.get("tool", {}).get("setuptools", {}).get("package-dir") or {}
    return tuple(sorted({str(v) for v in mapping.values() if str(v).strip("./")}))
