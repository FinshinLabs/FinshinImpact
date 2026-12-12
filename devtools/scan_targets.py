"""扫描目标发现

- 本体源码树与挂载子仓源码目录只此一份
- 五项闸门与规范扫描器共用这一份
"""

from __future__ import annotations

from pathlib import Path

from subrepos import subrepo_sources

_MAIN_TARGETS = ("src", "packaging", "devtools")


def source_targets(root: Path) -> tuple[str, ...]:
    """源码类目标，本体三棵树加挂载子仓源码目录"""
    return (*_MAIN_TARGETS, *subrepo_sources(root))
