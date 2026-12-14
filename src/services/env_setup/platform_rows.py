"""平台组件行拼装

- 本机读数并上在线目录行，接口包在最前
- 接口包与组件按有无安装包和目录记录分档，已装适配器另判能否升级
- 来源与发行件名按同一条规则排，接口包与适配器不分两样
"""

from dataclasses import dataclass, replace
from enum import StrEnum

from finshin_sdk import PROJECT_MANIFEST_FILE, SDK_DISTRIBUTION
from system.distributions import installed_version
from system.profile_env import ROOT_DIR
from system.tool_settings import project_value

from ..adapter_manifest import (
    InstalledAdapter,
    installed_adapters,
    load_adapter_manifests,
    tree_distributions,
)
from ..catalog import Catalog, ReleaseRow
from .platform_state import upgrade_target

# 目录行归表时接口包占的那个空位
_SDK_CODE = ""

# 接口包源码的挂载目录，与 packaging 侧现打 wheel 时取的是同一处
_SDK_TREE_DIR = "finshin/sdk"


class ComponentSource(StrEnum):
    """一只组件在本机的来路

    - TREE_INSTALLED 挂载的源码仓在场，那只包也装进了环境
    - TREE_ONLY 挂载的源码仓在场，环境里没那只包
    - INSTALLED 声明与代码都取环境里那只包
    - NONE 本机没有
    """

    TREE_INSTALLED = "tree_installed"
    TREE_ONLY = "tree_only"
    INSTALLED = "installed"
    NONE = "none"


class ComponentBucket(StrEnum):
    """一只组件在本页归到哪一档

    - LOCAL 接口包、已装组件或没有目录记录的组件
    - UPGRADABLE 已装适配器有可安装的更高版本
    - ONLINE 有目录记录但未装包的组件
    """

    LOCAL = "local"
    UPGRADABLE = "upgradable"
    ONLINE = "online"


@dataclass(frozen=True, slots=True)
class ComponentRow:
    """一只组件在本页的一行

    - 接口包这行没有平台码，按空串排到最前
    - installed 与 requires 各留各的空串，本机没在场即是空
    - release 在场才有得装，目录行自带直链与指纹
    """

    platform: str
    distribution: str
    source: ComponentSource
    installed: str
    requires: str
    release: ReleaseRow | None
    bucket: ComponentBucket
    plugin: bool = False

    @property
    def in_tree(self) -> bool:
        """本机是否挂着源码仓"""
        return self.source in (
            ComponentSource.TREE_INSTALLED,
            ComponentSource.TREE_ONLY,
        )

    @property
    def source_protected(self) -> bool:
        """源码是否覆盖安装包"""
        return self.source == ComponentSource.TREE_INSTALLED or (
            self.plugin and self.in_tree
        )


def _bucket(
    platform: str, release: ReleaseRow | None, installed: str
) -> ComponentBucket:
    """按目录记录与安装版本划分基础档"""
    if platform and release and not installed:
        return ComponentBucket.ONLINE
    return ComponentBucket.LOCAL


def plugin_row(
    name: str, installed: str, release: ReleaseRow | None, *, source: ComponentSource
) -> ComponentRow:
    """按插件短名拼本机与目录读数"""
    return ComponentRow(
        platform=name,
        distribution=release.distribution if release else "",
        source=source,
        installed=installed,
        requires="",
        release=release,
        bucket=_bucket(name, release, installed),
        plugin=True,
    )


def component_rows(catalog: Catalog | None) -> tuple[ComponentRow, ...]:
    """标出已装适配器中可升级的行

    - 目录交 None 即只出本机在场的那些
    """
    rows = _rows(catalog)
    return tuple(
        replace(row, bucket=ComponentBucket.UPGRADABLE)
        if upgrade_target(rows, row) is not None
        else row
        for row in rows
    )


def present_platforms() -> frozenset[str]:
    """本机装着适配器包的平台码

    - 接口包那行不算平台
    - 源码仓挂着但没装进环境的不算可用
    """
    return frozenset(
        row.platform for row in _rows(None) if row.platform and row.installed
    )


def _rows(catalog: Catalog | None) -> tuple[ComponentRow, ...]:
    """按本机在场件与目录行排出组件行

    - 接口包在最前，只报读数
    """
    installed = _installed_by_platform()
    requires = _declared_requires()
    tree = {str(platform): name for platform, name in tree_distributions().items()}
    releases = _releases_by_code(catalog)
    sdk_name = _sdk_tree_name()
    sdk_version = installed_version(SDK_DISTRIBUTION)
    rows = [
        _row(
            _SDK_CODE,
            sdk_name or SDK_DISTRIBUTION,
            _source_of(bool(sdk_name), bool(sdk_version)),
            sdk_version,
            "",
            releases.get(_SDK_CODE),
        )
    ]

    codes = sorted(
        set(installed) | set(requires) | set(tree) | (set(releases) - {_SDK_CODE})
    )
    for code in codes:
        item = installed.get(code)
        release = releases.get(code)
        rows.append(
            _row(
                code,
                _distribution_name(tree.get(code, ""), item, release),
                _source_of(code in tree, item is not None),
                item.version if item else "",
                requires.get(code, ""),
                release,
            )
        )

    return tuple(rows)


def _sdk_tree_name() -> str:
    """挂载接口包仓声明的发行件名

    - 挂载仓不在场交出空串
    """
    return project_value("name", ROOT_DIR / _SDK_TREE_DIR / PROJECT_MANIFEST_FILE)


def _distribution_name(
    tree_name: str, item: InstalledAdapter | None, release: ReleaseRow | None
) -> str:
    """取发行件名

    - 挂载仓那份、已装包元数据、目录行三处取到哪个算哪个
    """
    if tree_name:
        return tree_name
    if item is not None:
        return item.distribution

    return release.distribution if release is not None else ""


def _row(
    platform: str,
    distribution: str,
    source: ComponentSource,
    installed: str,
    requires: str,
    release: ReleaseRow | None,
) -> ComponentRow:
    """拼装接口包或适配器的基础行"""
    return ComponentRow(
        platform=platform,
        distribution=distribution,
        source=source,
        installed=installed,
        requires=requires,
        release=release,
        bucket=_bucket(platform, release, installed),
    )


def _source_of(in_tree: bool, has_package: bool) -> ComponentSource:
    """代码与声明的来路

    - 挂载仓那份与已装包各记各的
    """
    if in_tree:
        return (
            ComponentSource.TREE_INSTALLED if has_package else ComponentSource.TREE_ONLY
        )
    if has_package:
        return ComponentSource.INSTALLED

    return ComponentSource.NONE


def _releases_by_code(catalog: Catalog | None) -> dict[str, ReleaseRow]:
    """目录行按平台码归表

    - 接口包那行记在空位下
    """
    if catalog is None:
        return {}
    rows = {str(platform): release for platform, release in catalog.adapters.items()}
    if catalog.sdk is not None:
        rows[_SDK_CODE] = catalog.sdk

    return rows


def _installed_by_platform() -> dict[str, InstalledAdapter]:
    """已装适配器按平台码归表"""
    return {str(item.platform): item for item in installed_adapters()}


def _declared_requires() -> dict[str, str]:
    """本机在场适配器声明的接口包版本要求

    - 按平台码归表
    """
    return {
        str(dto.platform): dto.sdk_requires for dto in load_adapter_manifests().values()
    }
