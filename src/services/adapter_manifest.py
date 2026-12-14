"""适配器清单读取器

- 目录与已装包两路读声明，同名平台认目录里那份
- 平台码判定收在 `platform_of`，在线目录行也共用同一处
- 接口包版本要求两路都从依赖声明里取，平台码目录一路取项目名尾段、已装包一路取入口点名
- 适配器代码一律取下进环境的那只包
- 导入前按入口包查引用范围，越界即拒载
- 声明缺失或字段非法的适配器不进表
"""

from dataclasses import dataclass
from importlib.metadata import EntryPoint, entry_points
from pathlib import Path
from typing import Any

from exceptions import AdapterImportError
from finshin_sdk import (
    ADAPTER_KIND,
    PROJECT_MANIFEST_FILE,
    PROJECT_NAME_PATTERN,
    SDK_DISTRIBUTION,
)
from finshin_sdk.domain import ADAPTER_ENTRY_ATTR, ADAPTER_ENTRY_GROUP
from finshin_sdk.domain.ids import PlatformCode
from finshin_sdk.dto import AdapterManifestDTO
from system.distributions import requires_of
from system.profile_env import ROOT_DIR
from system.toml_read import read_toml
from system.tool_settings import declared_dependencies
from utils.external_scope import check_external_imports

# 适配器装载根，安装目录下的适配器目录，每个平台各占一层子目录
_ADAPTERS_DIR = "finshin/adapter"

# 入口点值里模块与属性的分隔符
_ENTRY_SEP = ":"


def load_adapter_manifests() -> dict[PlatformCode, AdapterManifestDTO]:
    """按目录与已装包两路聚合适配器声明

    - 目录先读，同平台的已装包那份不进表
    - 目录按名升序插入并保留顺序
    """
    manifests: dict[PlatformCode, AdapterManifestDTO] = {}
    for dto, _name in _scan_dirs():
        manifests.setdefault(dto.platform, dto)
    for dto in _from_installed():
        manifests.setdefault(dto.platform, dto)

    return manifests


def check_entry_scope(platform: PlatformCode, entry: str) -> None:
    """导入前查入口包的引用范围

    - 无点入口是顶层单文件模块，父目录不能整扫，先跳过
    - 越界即按适配器拒载报错
    """
    package = entry.rpartition(".")[0]
    if package:
        check_external_imports(str(platform), package, AdapterImportError)


def tree_distributions() -> dict[PlatformCode, str]:
    """挂载仓适配器的发行件名表

    - 交出平台码到声明发行件名的表
    - 同平台目录里那份优先，表里只收目录这份
    """
    return {dto.platform: name for dto, name in _scan_dirs()}


def adapter_deps_union(exclude: PlatformCode | None = None) -> list[str]:
    """汇总各适配器声明的依赖

    - 全部适配器的依赖都进表，与启用集无关
    - 点名排除即只把那一平台的那份摘掉
    """
    return [
        pin
        for dto in load_adapter_manifests().values()
        if exclude is None or dto.platform != exclude
        for pin in dto.deps
    ]


def installed_adapter_pins(exclude: PlatformCode | None = None) -> list[str]:
    """已装适配器包的 pin 清单

    - 目录里的适配器以源码在场，不进这份表
    - 点名排除即只把那一平台的那只摘掉
    """
    # 同步删的是保留清单外的包，缺这一条即连适配器带它的引擎库一起删掉
    pins: list[str] = []
    for point in _installed_points():
        dist = point.dist
        if dist is None or _excluded(point.name, exclude):
            continue
        pins.append(f"{dist.name}=={dist.version}")

    return pins


def _excluded(name: str, exclude: PlatformCode | None) -> bool:
    """判入口点是否属点名排除的平台

    - 没点名排除即一律不排，平台标识认不出的也留下
    """
    return exclude is not None and platform_of(name) == exclude


def _adapters_dir() -> Path | None:
    """定位安装目录下的适配器根

    - 根不在盘上返回 None，由调用方处理
    """
    root = ROOT_DIR / _ADAPTERS_DIR
    return root if root.is_dir() else None


def _scan_dirs() -> list[tuple[AdapterManifestDTO, str]]:
    """扫描挂载仓里认下来的声明与它声明的发行件名"""
    root = _adapters_dir()
    if root is None:
        return []

    found: list[tuple[AdapterManifestDTO, str]] = []
    for path in sorted(root.iterdir()):
        read = _read_dir(path)
        if read is not None:
            found.append(read)

    return found


def _read_dir(adapter_dir: Path) -> tuple[AdapterManifestDTO, str] | None:
    """读取适配器声明

    - 文件缺失或解析失败返回 None
    - 必填项缺失、字段空值、平台码为空则整份拒收
    - 数组字段缺省为空表，出现非字符串或空串项同样整份拒收
    - 入口点没点名本平台、或属性名不合本体规定，整份拒收
    - 认下来交出声明与项目名
    """
    data = read_toml(adapter_dir / PROJECT_MANIFEST_FILE)
    if data is None:
        return None

    project_name = _project_name(data)
    match = PROJECT_NAME_PATTERN.fullmatch(project_name)
    if match is None or match.group("kind") != ADAPTER_KIND:
        return None
    platform = PlatformCode(match.group("short"))

    entry = _entry_module(data, platform)
    if entry is None:
        return None

    deps = declared_dependencies(adapter_dir / PROJECT_MANIFEST_FILE)
    if deps is None:
        return None

    return (
        AdapterManifestDTO(
            platform=platform,
            deps=deps,
            sdk_requires=requires_of(deps, SDK_DISTRIBUTION),
            entry=entry,
        ),
        project_name,
    )


def _project_name(data: dict[str, Any]) -> str:
    """声明里的项目名

    - 缺键或非串交出空串
    """
    project = data.get("project")
    value = project.get("name") if isinstance(project, dict) else None
    return value if isinstance(value, str) else ""


def _entry_module(data: dict[str, Any], platform: PlatformCode) -> str | None:
    """读取本平台入口模块名

    - 段名即本体规定的入口点组，键为平台标识
    - 值写作「模块:属性」，属性名不合本体规定的整份不算
    """
    project = data.get("project")
    points = (project or {}).get("entry-points") if isinstance(project, dict) else None
    table = points.get(ADAPTER_ENTRY_GROUP) if isinstance(points, dict) else None
    if not isinstance(table, dict):
        return None

    value = table.get(str(platform))
    if not isinstance(value, str):
        return None

    module, sep, attr = value.partition(_ENTRY_SEP)
    if not sep or not module or attr != ADAPTER_ENTRY_ATTR:
        return None

    return module


def _from_installed() -> list[AdapterManifestDTO]:
    """聚合已装适配器声明

    - 平台标识取入口点的名，入口模块取值的冒号前段
    - 依赖取包元数据声明的顶层依赖
    - 接口包版本要求也从这串依赖里取
    """
    return [
        AdapterManifestDTO(
            platform=item.platform,
            deps=item.deps,
            sdk_requires=requires_of(item.deps, SDK_DISTRIBUTION),
            entry=item.entry,
        )
        for item in installed_adapters()
    ]


@dataclass(frozen=True, slots=True)
class InstalledAdapter:
    """一只已装的适配器包

    - 平台码取入口点名，发行件名与版本取包元数据
    """

    platform: PlatformCode
    distribution: str
    version: str
    deps: tuple[str, ...]
    entry: str


def installed_adapters() -> tuple[InstalledAdapter, ...]:
    """列已装且本体认得平台的适配器包

    - 平台码为空、或入口属性名不合本体规定的不进表
    """
    found: list[InstalledAdapter] = []
    for point in _installed_points():
        platform = platform_of(point.name)
        dist = point.dist
        if platform is None or dist is None or point.attr != ADAPTER_ENTRY_ATTR:
            continue
        found.append(
            InstalledAdapter(
                platform=platform,
                distribution=str(dist.name),
                version=str(dist.version),
                deps=tuple(str(pin) for pin in dist.requires or []),
                entry=point.module,
            )
        )

    return tuple(found)


def _installed_points() -> tuple[EntryPoint, ...]:
    """取本体规定的入口点组里在场的入口点"""
    return tuple(entry_points(group=ADAPTER_ENTRY_GROUP))


def platform_of(raw: Any) -> PlatformCode | None:
    """取适配器自报的平台码

    - 非字符串或空串交出 None，其余原样收下
    """
    return PlatformCode(raw) if isinstance(raw, str) and raw else None
