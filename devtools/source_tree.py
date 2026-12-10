"""源码遍历口径

- 剪枝名单只读同目录的 scan_paths.toml
- 子仓发现、规范扫描、仓形状与迁移用例共用这一份
"""

from __future__ import annotations

import tomllib
from collections.abc import Iterator, Sequence
from pathlib import Path

_PRUNE_FILE = Path(__file__).resolve().parent / "scan_paths.toml"

_DIR_BLOCKS = ("build", "runtime", "cache")


def load_prune(path: Path | None = None) -> dict[str, tuple[str, ...]]:
    """读剪枝名单，缺块按空表"""
    with (path or _PRUNE_FILE).open("rb") as file:
        prune = tomllib.load(file).get("prune", {})
    keys = (*_DIR_BLOCKS, "suffixes")
    return {key: tuple(str(item) for item in prune.get(key, ())) for key in keys}


def skip_names(
    blocks: Sequence[str] = _DIR_BLOCKS, path: Path | None = None
) -> frozenset[str]:
    """按块取目录名并集"""
    prune = load_prune(path)
    return frozenset(name for block in blocks for name in prune[block])


def skip_suffixes(path: Path | None = None) -> tuple[str, ...]:
    """取要跳过的目录名后缀"""
    return load_prune(path)["suffixes"]


def is_pruned(parts: Sequence[str], path: Path | None = None) -> bool:
    """路径片段里带剪枝目录或后缀即跳过"""
    names = skip_names(path=path)
    suffixes = skip_suffixes(path)
    return any(part in names or part.endswith(suffixes) for part in parts)


def iter_source_dirs(root: Path) -> Iterator[Path]:
    """按 `**/src/migration` 找回场的迁移根

    - 缺这层目录时什么都不交，由调用方跳过
    """
    yield from _walk(root)


def _walk(directory: Path) -> Iterator[Path]:
    """递归找 src 下的 migration 目录，剪枝目录不进"""
    names = skip_names()
    suffixes = skip_suffixes(path=None)
    for entry in sorted(directory.iterdir(), key=lambda item: item.name):
        if not entry.is_dir() or entry.name in names or entry.name.endswith(suffixes):
            continue
        if entry.name == "src" and (entry / "migration").is_dir():
            yield entry / "migration"
            continue
        yield from _walk(entry)
