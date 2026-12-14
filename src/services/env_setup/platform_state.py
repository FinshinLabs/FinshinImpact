"""组件版本与安装判定

- 发布最高与兼容最高都按有效版本号取值
- 批量更新只收已装且可升的适配器
- 版本窗保留逐版来路与挡装原因
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from finshin_sdk import SDK_DISTRIBUTION
from skin.messages import PlatformMessage
from system.distributions import installed_version
from system.versions import (
    is_upgrade,
    over_ceiling,
    requires_met,
    same_version,
    version_number,
)

from ..catalog import ReleaseRow
from ._wheel_fetch import is_cached
from .toolchain import WHEELS_DIR

if TYPE_CHECKING:
    from .platform_rows import ComponentRow


class InstallOrigin(StrEnum):
    """目标版的取件来路"""

    WHEEL = "wheel"
    CATALOG = "catalog"
    TREE = "tree"
    NONE = "none"


class VersionState(StrEnum):
    """一版在本机的状态"""

    CURRENT = "current"
    LOCAL = "local"
    NETWORK = "network"


@dataclass(frozen=True, slots=True)
class VersionEntry:
    """版本窗里一版的读数

    - blocked 非空时只能查看
    """

    release: ReleaseRow
    state: VersionState
    blocked: str


def _versions(row: ComponentRow) -> tuple[ReleaseRow, ...]:
    """以目录主行为首的版本清单"""
    release = row.release
    if release is None:
        return ()

    return release.versions or (release,)


def _highest(releases: Iterable[ReleaseRow]) -> ReleaseRow | None:
    """有效版本号最高的发行件

    - 同号留先读到的那一版
    """
    best = None
    highest = None
    for release in releases:
        number = version_number(release.version)
        if number is not None and (highest is None or number > highest):
            highest = number
            best = release

    return best


def latest_release(row: ComponentRow) -> ReleaseRow | None:
    """发布版本号最高的发行件"""
    return _highest(_versions(row))


def update_target(rows: Sequence[ComponentRow], row: ComponentRow) -> ReleaseRow | None:
    """本机兼容的最高版本

    - 当前版和旧版也参与比较
    - 接口包只报发布读数
    """
    if not row.platform:
        return None

    return _highest(
        item for item in _versions(row) if not release_blocked(rows, row, item)
    )


def upgrade_target(
    rows: Sequence[ComponentRow], row: ComponentRow
) -> ReleaseRow | None:
    """已装组件可自动升级到的版本"""
    if not row.installed:
        return None
    target = update_target(rows, row)
    if target is not None and is_upgrade(row.installed, target.version) is True:
        return target

    return None


def update_targets(rows: Sequence[ComponentRow]) -> list[ReleaseRow]:
    """批量更新的适配器发行件"""
    return [
        target
        for row in rows
        if not row.plugin and (target := upgrade_target(rows, row)) is not None
    ]


def target_note(rows: Sequence[ComponentRow], row: ComponentRow) -> str:
    """没有兼容版本的原因

    - 各版原因不同时只报无匹配
    - 无目录与只读接口包不报冲突
    """
    if not row.platform or row.release is None:
        return ""
    reasons = {release_blocked(rows, row, item) for item in _versions(row)}
    if "" in reasons:
        return ""

    return reasons.pop() if len(reasons) == 1 else PlatformMessage.NO_MATCH


def release_blocked(
    rows: Sequence[ComponentRow], row: ComponentRow, release: ReleaseRow
) -> str:
    """指定版本的挡装原因

    - 适配器缺要求时回落本机声明，插件只认该版声明
    - 源码插件与源码覆盖的已装适配器不改装
    """
    if version_number(release.version) is None:
        return PlatformMessage.INVALID_VERSION
    if not row.platform:
        return ""
    if row.source_protected:
        return (
            PlatformMessage.SOURCE_PLUGIN
            if row.plugin
            else PlatformMessage.SOURCE_TREE_TAKEN
        )
    if row.plugin and not release.sdk_requires.strip():
        return PlatformMessage.INCOMPLETE
    actual = next((item.installed for item in rows if not item.platform), "")
    if not actual:
        return PlatformMessage.NEED_SDK_INSTALL
    requires = release.sdk_requires or row.requires
    met = requires_met(actual, requires)
    if met is None:
        return PlatformMessage.INCOMPLETE
    if met:
        return ""
    if over_ceiling(actual, requires):
        return PlatformMessage.SDK_TOO_NEW

    return PlatformMessage.NEED_SDK_UPDATE


def source_origin(rows: Sequence[ComponentRow], row: ComponentRow) -> InstallOrigin:
    """兼容最高版的取件来路"""
    target = update_target(rows, row)
    if target is None:
        return InstallOrigin.TREE if row.in_tree else InstallOrigin.NONE
    if is_cached(target, WHEELS_DIR):
        return InstallOrigin.WHEEL

    return InstallOrigin.CATALOG


def version_entries(
    rows: Sequence[ComponentRow], row: ComponentRow
) -> tuple[VersionEntry, ...]:
    """版本窗的逐版读数与挡装原因"""
    entries: list[VersionEntry] = []
    for item in _versions(row):
        state = _version_state(item, row)
        blocked = (
            PlatformMessage.VERSION_CURRENT
            if state == VersionState.CURRENT
            else release_blocked(rows, row, item)
        )
        entries.append(VersionEntry(item, state, blocked))

    return tuple(entries)


def _version_state(item: ReleaseRow, row: ComponentRow) -> VersionState:
    """一版在本机的状态

    - 接口包只读，不查安装缓存
    """
    if same_version(item.version, row.installed):
        return VersionState.CURRENT
    if row.platform and is_cached(item, WHEELS_DIR):
        return VersionState.LOCAL

    return VersionState.NETWORK


def deps_text(row: ComponentRow) -> str:
    """本机在场适配器声明的接口包要求，只挂源码仓的行也算"""
    if row.plugin or not (row.installed or row.in_tree):
        return ""
    if not row.requires:
        return PlatformMessage.REQUIRES_NONE

    actual = installed_version(SDK_DISTRIBUTION)
    if not actual:
        return PlatformMessage.REQUIRES_NO_SDK.format(requires=row.requires)

    met = requires_met(actual, row.requires)
    if met is None:
        return PlatformMessage.REQUIRES_UNREADABLE.format(requires=row.requires)

    return (
        PlatformMessage.REQUIRES_MET if met else PlatformMessage.REQUIRES_GAP
    ).format(requires=row.requires, actual=actual)
