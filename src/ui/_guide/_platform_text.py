"""平台组件面板的读数文案

- 来源、来路、版本与版本窗状态各交一句给人看的话
- 该装哪版挡不挡的结算在服务层，这里只把结果写成句子
"""

import time
from collections.abc import Sequence

from services.env_setup.platform_rows import ComponentRow, ComponentSource
from services.env_setup.platform_state import (
    InstallOrigin,
    VersionEntry,
    VersionState,
    latest_release,
    update_target,
)
from skin.messages import PlatformMessage

# 来源四档给人看的那句
_SOURCE_TEXT = {
    ComponentSource.TREE_INSTALLED: PlatformMessage.SOURCE_TREE_INSTALLED,
    ComponentSource.TREE_ONLY: PlatformMessage.SOURCE_TREE_ONLY,
    ComponentSource.INSTALLED: PlatformMessage.LOCAL_INSTALLED,
    ComponentSource.NONE: PlatformMessage.SOURCE_NONE,
}

# 来路三档给人看的那句，没得取的档位不进表
_ORIGIN_TEXT = {
    InstallOrigin.WHEEL: PlatformMessage.ORIGIN_WHEEL,
    InstallOrigin.CATALOG: PlatformMessage.ORIGIN_CATALOG,
    InstallOrigin.TREE: PlatformMessage.ORIGIN_TREE,
}


def elapsed_seconds(start: float) -> int:
    """等待已过的整秒数"""
    return int(time.monotonic() - start)


def name_text(row: ComponentRow) -> str:
    """组件行首的组件名

    - 适配器与接口包各用一句模板填发行件名
    """
    template = (
        PlatformMessage.NAME_SDK if not row.platform else PlatformMessage.NAME_ADAPTER
    )
    return template.format(name=row.distribution)


def source_text(row: ComponentRow) -> str:
    """来源那一句

    - 按源码仓在不在场与包有没有装进环境选句
    """
    return _SOURCE_TEXT[row.source]


def origin_text(origin: InstallOrigin, version: str) -> str:
    """来路那一句

    - 点名取的是哪一版，没这一档即交空串
    """
    template = _ORIGIN_TEXT.get(origin)
    return template.format(version=version) if template else ""


def version_cells(
    rows: Sequence[ComponentRow], row: ComponentRow
) -> tuple[tuple[str, ...], str]:
    """版本栏各格与可搜索的版本号"""
    installed = row.installed or (
        PlatformMessage.SOURCE
        if row.source == ComponentSource.TREE_ONLY and row.plugin
        else PlatformMessage.LINE_ABSENT
    )
    cells = [f"{PlatformMessage.LOCAL_VERSION} {installed}"]
    numbers = [row.installed]
    if row.release:
        newest = latest_release(row)
        cells.append(
            PlatformMessage.AVAILABLE.format(
                version=newest.version if newest else PlatformMessage.UNMATCHED
            )
        )
        if newest:
            numbers.append(newest.version)
        if row.platform:
            target = update_target(rows, row)
            cells.append(
                PlatformMessage.COMPATIBLE.format(
                    version=target.version if target else PlatformMessage.UNMATCHED
                )
            )
            if target:
                numbers.append(target.version)
    return tuple(cells), "\n".join(numbers)


def version_state_text(entry: VersionEntry) -> str:
    """版本窗左清单里那一版的状态

    - 按环境里已装、盘上件核过、只能走网络分三档
    """
    return {
        VersionState.CURRENT: PlatformMessage.VERSION_CURRENT,
        VersionState.LOCAL: PlatformMessage.VERSION_LOCAL,
        VersionState.NETWORK: PlatformMessage.VERSION_NETWORK,
    }[entry.state]


def action_text(row: ComponentRow) -> str:
    """行内按钮的文案"""
    return (
        PlatformMessage.BTN_INSTALL if not row.installed else PlatformMessage.BTN_APPLY
    )
