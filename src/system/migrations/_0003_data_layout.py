"""插件数据区与旧文件搬家

- 旧 records/ 下的文件搬到 data/ai/records
- 实例根 ai_no_reasoning.json 搬到 data/ai/cache
- 旧 help/help.png 与 help.digest 搬到 data/help
- 复制后逐字节比对，一致才删旧件，空旧目录顺手移除
- 新位置已有同名件：内容一致删旧重复件，内容不同保留旧件并记一句
"""

import shutil
from pathlib import Path

from ._runner import MigrationInstance

# 旧位置
_OLD_RECORDS = "records"
_OLD_CACHE = "ai_no_reasoning.json"
_OLD_HELP = "help"

# 新位置
_DATA = "data"
_AI = "ai"
_HELP = "help"
_RECORDS = "records"
_CACHE = "cache"


def matches(instance: MigrationInstance) -> bool:
    """有可搬件才命中"""
    root = instance.root
    if _movable(root / _OLD_CACHE, root / _DATA / _AI / _CACHE / _OLD_CACHE):
        return True
    return _tree_has_movable(
        root / _OLD_RECORDS, root / _DATA / _AI / _RECORDS
    ) or _tree_has_movable(root / _OLD_HELP, root / _DATA / _HELP)


def apply(instance: MigrationInstance) -> tuple[bool, list[str]]:
    """按件搬旧文件，收尾清掉空旧目录"""
    root = instance.root
    notes: list[str] = []
    moved = _move_file(
        root / _OLD_CACHE,
        root / _DATA / _AI / _CACHE / _OLD_CACHE,
        root,
        notes,
    )
    moved = (
        _move_tree(root / _OLD_RECORDS, root / _DATA / _AI / _RECORDS, root, notes)
        or moved
    )
    moved = _move_tree(root / _OLD_HELP, root / _DATA / _HELP, root, notes) or moved
    _remove_empty(root / _OLD_RECORDS)
    _remove_empty(root / _OLD_HELP)
    return moved, notes


def _tree_has_movable(old_dir: Path, new_dir: Path) -> bool:
    """旧目录这一层任一件还能搬进新位置就算命中"""
    if not old_dir.is_dir():
        return False
    return any(
        old.is_file() and _movable(old, new_dir / old.name) for old in old_dir.iterdir()
    )


def _movable(old: Path, target: Path) -> bool:
    """旧件存在且新位置空着或已是同内容才算可搬"""
    if not old.is_file():
        return False
    if not target.exists():
        return True
    if not target.is_file():
        return False
    try:
        return _same_bytes(old, target)
    except OSError:
        return False


def _move_tree(old_dir: Path, new_dir: Path, root: Path, notes: list[str]) -> bool:
    """只搬这一层文件，子目录不动"""
    if not old_dir.is_dir():
        return False
    moved = False
    for old in sorted(old_dir.iterdir()):
        if old.is_file():
            moved = _move_file(old, new_dir / old.name, root, notes) or moved
    return moved


def _move_file(old: Path, target: Path, root: Path, notes: list[str]) -> bool:
    """复制一件并核数，一致才删旧件

    - 新位置已有同名件时比内容，一致删旧件，不同则保留旧件
    """
    if not old.is_file():
        return False
    try:
        if target.is_file():
            if _same_bytes(old, target):
                old.unlink()
                notes.append(f"{_rel(old, root)} 新位置已有同内容件，旧重复件已删")
                return True
            notes.append(f"{_rel(old, root)} 新位置已有同名的不同内容，旧件保留")
            return False
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(old, target)
        if not _same_bytes(old, target):
            target.unlink(missing_ok=True)
            notes.append(f"{_rel(old, root)} 复制后比对不一致，旧件保留")
            return False
    except OSError as error:
        notes.append(f"{_rel(old, root)} 未搬成（{error}）")
        return False
    try:
        old.unlink()
    except OSError as error:
        notes.append(f"{_rel(old, root)} 已复制，待删旧件（{error}）")
        return False
    notes.append(f"{_rel(old, root)} -> {_rel(target, root)}")
    return True


def _same_bytes(first: Path, second: Path) -> bool:
    return first.read_bytes() == second.read_bytes()


def _remove_empty(folder: Path) -> None:
    """搬空后的旧目录顺手移除，删不掉只留着"""
    try:
        if folder.is_dir() and not any(folder.iterdir()):
            folder.rmdir()
    except OSError:
        pass


def _rel(path: Path, root: Path) -> str:
    return str(path.relative_to(root))
