"""插件清单读取器

- 目录路读项目声明推包名并挂源码，只读声明不执行插件主体
- 已装路按两个入口点组配对发行件，声明从包文件定位
- 入口点键名与值只做字面校验，宿主不调 point.load()
- 两路合并时源码仓在前，同名后读到的进被顶掉表
- 外部插件短名撞内置短名整只不放行
"""

import importlib.metadata
from importlib.metadata import Distribution, EntryPoint
from pathlib import Path
from typing import Any

from finshin_sdk import (
    BUNDLED_KIND,
    PLUGIN_KIND,
    PROJECT_MANIFEST_FILE,
    PROJECT_NAME_PATTERN,
    SDK_DISTRIBUTION,
    SDK_VERSION,
)
from finshin_sdk.contracts import PluginDeclaration, PluginManifestDTO
from finshin_sdk.domain import (
    PLUGIN_DECLARATION_FILE,
    PLUGIN_DECLARATION_GROUP,
    PLUGIN_ENTRY_ATTR,
    PLUGIN_ENTRY_GROUP,
    is_priority_allowed,
)

from .distributions import requires_of
from .module_mount import mount_package
from .plugin_declaration import PluginDeclarationError, read_declaration_file
from .plugin_roster import (
    BUNDLED_PLUGINS,
    PLUGIN_CODE_MODULE,
    PLUGIN_DECLARATION_ATTR,
)
from .profile_env import ROOT_DIR
from .toml_read import read_toml
from .tool_settings import declared_dependencies
from .versions import requires_met

# 开发态插件仓根，子目录名即项目名里的来源类别
_SOURCE_TREE = "finshin"

# 源码仓里代码与声明所在的包根目录名
_SOURCE_CODE_DIR = "src"

# 声明模块名，入口点键名与值里冒号前段同字面
_PLUGIN_DECLARATION_MODULE = PLUGIN_DECLARATION_FILE.removesuffix(".py")

# 项目名里的连字符换成下划线即包名
_PACKAGE_SEP = "-"
_PACKAGE_JOIN = "_"


def load_plugin_manifests() -> list[PluginManifestDTO]:
    """合并目录路与已装路的插件加载记录

    - 源码仓在前，旧随包树次之，已装包在后
    - 同名只认先读到的，后面的记录进被顶掉表
    """
    picked: dict[str, PluginManifestDTO] = {}
    for manifest in _manifest_stream():
        picked.setdefault(manifest.name, manifest)
    return list(picked.values())


def shadowed_plugins() -> list[tuple[PluginManifestDTO, str]]:
    """读出被同名先读到的顶掉的插件记录

    - 每条交出 (被顶掉的加载记录, 顶掉它的插件短名)
    """
    claimed: set[str] = set()
    shadowed: list[tuple[PluginManifestDTO, str]] = []
    for manifest in _manifest_stream():
        if manifest.name in claimed:
            shadowed.append((manifest, manifest.name))
            continue
        claimed.add(manifest.name)
    return shadowed


def installed_plugins() -> list[PluginManifestDTO]:
    """列出已装且本体认得的插件包

    - 两个入口点组按发行件配对，任一组缺失或键值字面不符即整只不进表
    - 声明从包文件定位读取，不导入插件包
    """
    found: list[PluginManifestDTO] = []
    for dist, groups in _paired_points():
        manifest = _read_installed(dist, groups)
        if manifest is not None:
            found.append(manifest)
    return sorted(found, key=lambda item: item.distribution)


def _manifest_stream() -> list[PluginManifestDTO]:
    """按读取先后拼出全部候选加载记录"""
    return [
        *_source_manifests(),
        *installed_plugins(),
    ]


def _paired_points() -> list[tuple[Distribution, dict[str, list[EntryPoint]]]]:
    """按发行件归拢两个入口点组的条目

    - 同一发行件的两组条目归在一条，缺一组的也留下由读取侧判
    """
    grouped: dict[str, dict[str, list[EntryPoint]]] = {}
    dists: dict[str, Distribution] = {}
    for group in (PLUGIN_ENTRY_GROUP, PLUGIN_DECLARATION_GROUP):
        for point in importlib.metadata.entry_points(group=group):
            dist = point.dist
            if dist is None or not dist.name:
                continue
            key = str(dist.name).lower()
            dists.setdefault(key, dist)
            grouped.setdefault(key, {}).setdefault(group, []).append(point)
    return [(dists[key], grouped[key]) for key in sorted(grouped)]


def _read_installed(
    dist: Distribution, groups: dict[str, list[EntryPoint]]
) -> PluginManifestDTO | None:
    """读取一只已装插件的加载记录

    - 两组各一条、键名与值逐字对上、包内两文件都在才收
    - 外部短名撞内置短名、接口包区间不合或档位越界整只不收
    """
    code_points = groups.get(PLUGIN_ENTRY_GROUP, [])
    decl_points = groups.get(PLUGIN_DECLARATION_GROUP, [])
    if len(code_points) != 1 or len(decl_points) != 1:
        return None
    if not _point_literal(code_points[0], PLUGIN_CODE_MODULE, PLUGIN_ENTRY_ATTR):
        return None
    if not _point_literal(
        decl_points[0], _PLUGIN_DECLARATION_MODULE, PLUGIN_DECLARATION_ATTR
    ):
        return None

    identity = _installed_identity(dist)
    if identity is None:
        return None
    name, kind, package = identity
    package_dir = _installed_package_dir(dist, package)
    if package_dir is None:
        return None

    deps = tuple(str(pin) for pin in dist.requires or [])
    declaration = _declaration_of(package_dir)
    if declaration is None or not _load_allowed(name, kind, deps, declaration):
        return None
    return PluginManifestDTO(
        name=name,
        module=package,
        deps=deps,
        declaration=declaration,
        distribution=str(dist.name),
        version=str(dist.version),
        entry=package,
        bundled=kind == BUNDLED_KIND,
    )


def _point_literal(point: EntryPoint, key: str, attr: str) -> bool:
    """入口点名称与值是否逐字对上约定的记号"""
    return point.name == key and point.value == f"{key}:{attr}"


def _installed_identity(dist: Distribution) -> tuple[str, str, str] | None:
    """从发行件名取短名、来源类别与包名

    - 名字不合项目名形状或不是插件两族即拒
    """
    dist_name = str(dist.name or "")
    match = PROJECT_NAME_PATTERN.fullmatch(dist_name)
    if match is None or match.group("kind") not in (PLUGIN_KIND, BUNDLED_KIND):
        return None
    package = dist_name.replace(_PACKAGE_SEP, _PACKAGE_JOIN)
    return match.group("short"), match.group("kind"), package


def _installed_package_dir(dist: Distribution, package: str) -> Path | None:
    """按发行件的文件清单定位包目录

    - 声明文件与入口模块都要在清单里且在盘上
    - 不导入插件包，也不扫 sys.path
    """
    decl_name = f"{package}/{PLUGIN_DECLARATION_FILE}"
    rel = next((item for item in dist.files or () if str(item) == decl_name), None)
    if rel is None:
        return None
    declaration = Path(str(dist.locate_file(rel)))
    code = declaration.with_name(f"{PLUGIN_CODE_MODULE}.py")
    if not declaration.is_file() or not code.is_file():
        return None
    return declaration.parent


def _source_roots() -> list[tuple[Path, str]]:
    """开发态插件仓根

    - 项目根下 finshin/bundled 与 finshin/plugin，目录不在即不进表
    """
    base = ROOT_DIR / _SOURCE_TREE
    return [
        (base / kind, kind)
        for kind in (BUNDLED_KIND, PLUGIN_KIND)
        if (base / kind).is_dir()
    ]


def _source_manifests() -> list[PluginManifestDTO]:
    """扫描开发态插件仓

    - 每只仓认项目声明与包内声明，读取次序即根表次序
    """
    found: list[PluginManifestDTO] = []
    for root, kind in _source_roots():
        for path in sorted(root.iterdir()):
            if not path.is_dir():
                continue
            manifest = _read_source(path, kind)
            if manifest is not None:
                found.append(manifest)
    return found


def _read_source(repo_dir: Path, kind: str) -> PluginManifestDTO | None:
    """读取一只开发态插件仓

    - 项目名、两组入口点与依赖表都从同一份项目声明读
    - 包内声明与入口模块缺一即拒，声明不执行插件主体
    """
    manifest_path = repo_dir / PROJECT_MANIFEST_FILE
    data = read_toml(manifest_path)
    if data is None:
        return None
    identity = _source_identity(data, kind)
    if identity is None or not _entries_valid(data):
        return None
    name, package = identity
    deps = declared_dependencies(manifest_path)
    if deps is None:
        return None
    code_dir = repo_dir / _SOURCE_CODE_DIR
    if not (code_dir / f"{PLUGIN_CODE_MODULE}.py").is_file():
        return None
    declaration = _declaration_of(code_dir)
    if declaration is None or not _load_allowed(name, kind, deps, declaration):
        return None
    mount_package(package, code_dir)
    return PluginManifestDTO(
        name=name,
        module=package,
        deps=deps,
        declaration=declaration,
        distribution=_project_name(data),
        version=_project_version(data),
        entry=package,
        bundled=kind == BUNDLED_KIND,
    )


def _source_identity(data: dict[str, Any], kind: str) -> tuple[str, str] | None:
    """从项目名取短名与推导包名

    - 项目名里的来源类别必须与所在的仓根对上
    """
    name = _project_name(data)
    match = PROJECT_NAME_PATTERN.fullmatch(name)
    if match is None or match.group("kind") != kind:
        return None
    return match.group("short"), name.replace(_PACKAGE_SEP, _PACKAGE_JOIN)


def _project_name(data: dict[str, Any]) -> str:
    """项目声明里的项目名

    - 缺键或非串交出空串
    """
    project = data.get("project")
    value = project.get("name") if isinstance(project, dict) else None
    return value if isinstance(value, str) else ""


def _project_version(data: dict[str, Any]) -> str:
    """项目声明里的版本号

    - 缺键或非串交出空串
    """
    project = data.get("project")
    value = project.get("version") if isinstance(project, dict) else None
    return value if isinstance(value, str) else ""


def _entries_valid(data: dict[str, Any]) -> bool:
    """核两组入口点的键与值是否全仓字面一致

    - 缺组、缺键或值不是约定的记号即整只不收
    """
    project = data.get("project")
    points = project.get("entry-points") if isinstance(project, dict) else None
    if not isinstance(points, dict):
        return False
    code = points.get(PLUGIN_ENTRY_GROUP)
    declared = points.get(PLUGIN_DECLARATION_GROUP)
    if not isinstance(code, dict) or not isinstance(declared, dict):
        return False
    return (
        code.get(PLUGIN_CODE_MODULE) == f"{PLUGIN_CODE_MODULE}:{PLUGIN_ENTRY_ATTR}"
        and declared.get(_PLUGIN_DECLARATION_MODULE)
        == f"{_PLUGIN_DECLARATION_MODULE}:{PLUGIN_DECLARATION_ATTR}"
    )


def _declaration_of(code_dir: Path) -> PluginDeclaration | None:
    """读包内的声明文件

    - 声明缺失或形状不合法交出空
    """
    try:
        return read_declaration_file(code_dir / PLUGIN_DECLARATION_FILE)
    except PluginDeclarationError:
        return None


def _load_allowed(
    name: str, kind: str, deps: tuple[str, ...], declaration: PluginDeclaration
) -> bool:
    """按短名、接口包区间与声明档位判这只收不收

    - 外部短名撞内置短名整只拒收
    - 接口包区间缺失或不满足整只拒收
    - 外部件写非常规档整只拒收
    """
    if kind == PLUGIN_KIND and name in BUNDLED_PLUGINS:
        return False
    required = requires_of(deps, SDK_DISTRIBUTION)
    if not required or requires_met(SDK_VERSION, required) is not True:
        return False
    return is_priority_allowed(declaration.priority, bundled=kind == BUNDLED_KIND)
