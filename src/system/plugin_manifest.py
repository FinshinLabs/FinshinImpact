"""插件清单读取器

- 目录路读项目声明推包名并挂源码，只读声明不执行插件主体
- 已装路按发行件名筛插件，声明从包文件定位
- 源码仓成功读出的同名插件优先，已装发行件不重复入表
- 源码仓读不出或被规则拒收时仍可回落到同名已装发行件
- 同名后读到的副本进被顶掉表
- 外部插件短名撞内置短名整只不放行
"""

import importlib.metadata
from importlib.metadata import Distribution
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
    PLUGIN_ENTRY_MODULE,
    is_priority_allowed,
)

from .distributions import requires_of
from .module_mount import mount_package
from .plugin_declaration import PluginDeclarationError, read_declaration_file
from .plugin_rejections import note_rejection, reset_rejections
from .plugin_roster import BUNDLED_PLUGINS
from .profile_env import ROOT_DIR
from .toml_read import read_toml
from .tool_settings import declared_dependencies
from .versions import requires_met

# 开发态插件仓根，子目录名即项目名里的来源类别
_SOURCE_TREE = "finshin"

# 源码仓里代码与声明所在的包根目录名
_SOURCE_CODE_DIR = "src"

# 项目名里的连字符换成下划线即包名
_PACKAGE_SEP = "-"
_PACKAGE_JOIN = "_"


def display_name(manifest: PluginManifestDTO) -> str:
    """插件显示名，未填标题时用短名"""
    return manifest.declaration.title or manifest.name


def load_plugin_manifests() -> list[PluginManifestDTO]:
    """合并目录路与已装路的插件加载记录

    - 源码仓成功读出的名字不再收同名已装包
    - 其他同名记录仍只认先读到的，后面的记录进被顶掉表
    """
    picked: dict[str, PluginManifestDTO] = {}
    for manifest in _manifest_stream():
        picked.setdefault(manifest.name, manifest)
    return list(picked.values())


def shadowed_plugins() -> list[tuple[PluginManifestDTO, str]]:
    """读出被同名先读到的记录顶掉的副本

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


def _installed_plugins() -> list[PluginManifestDTO]:
    """列出已装且本体认得的插件包

    - 按发行件名筛出插件两族，包内两文件都在才收
    - 同名发行件只认先成功读到的一只，声明从包文件定位读取，不导入插件包
    """
    found: list[PluginManifestDTO] = []
    seen: set[str] = set()
    for dist in importlib.metadata.distributions():
        if _installed_identity(dist) is None:
            continue
        manifest = _read_installed(dist)
        if manifest is None:
            continue
        key = str(dist.name or "").lower()
        if key in seen:
            continue
        seen.add(key)
        found.append(manifest)
    return sorted(found, key=lambda item: item.name)


def _manifest_stream() -> list[PluginManifestDTO]:
    """按读取先后拼出去重后的候选加载记录，每轮扫描先清丢弃记录"""
    reset_rejections()
    source = _source_manifests()
    source_names = {manifest.name for manifest in source}
    installed = [
        manifest
        for manifest in _installed_plugins()
        if manifest.name not in source_names
    ]
    return [*source, *installed]


def _read_installed(dist: Distribution) -> PluginManifestDTO | None:
    """读取一只已装插件的加载记录

    - 包名由发行件名推出，包内两文件都在才收
    - 外部短名撞内置短名、接口包区间不合或档位越界整只不收
    """
    identity = _installed_identity(dist)
    if identity is None:
        return note_rejection(str(dist.name or ""), "名字不合项目名形状或不是插件两族")
    name, kind, package = identity
    if not dist.version:
        return note_rejection(name, "发行版本缺失")
    package_dir = _installed_package_dir(dist, package)
    if package_dir is None:
        return note_rejection(name, "包内声明或入口模块缺失")

    deps = tuple(str(pin) for pin in dist.requires or [])
    declaration = _declaration_of(package_dir)
    if declaration is None:
        return note_rejection(name, "声明缺失或形状不合法")
    blocked = _load_allowed(name, kind, deps, declaration)
    if blocked is not None:
        return note_rejection(name, blocked)
    return PluginManifestDTO(
        name=name,
        deps=deps,
        declaration=declaration,
        entry=package,
        bundled=kind == BUNDLED_KIND,
        version=dist.version,
    )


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
    code = declaration.with_name(f"{PLUGIN_ENTRY_MODULE}.py")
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

    - 项目名与依赖表都从同一份项目声明读
    - 项目名的来源类别与仓根对上、包内两文件齐全才收，声明不执行插件主体
    """
    manifest_path = repo_dir / PROJECT_MANIFEST_FILE
    data = read_toml(manifest_path)
    if data is None:
        return note_rejection(repo_dir.name, "项目声明读不出")
    identity = _source_identity(data, kind)
    if identity is None:
        return note_rejection(repo_dir.name, "项目名不合形状或类别对不上仓根")
    name, package = identity
    deps = declared_dependencies(manifest_path)
    if deps is None:
        return note_rejection(name, "依赖表读不出")
    code_dir = repo_dir / _SOURCE_CODE_DIR
    if not (code_dir / f"{PLUGIN_ENTRY_MODULE}.py").is_file():
        return note_rejection(name, "包内缺入口模块")
    declaration = _declaration_of(code_dir)
    if declaration is None:
        return note_rejection(name, "声明缺失或形状不合法")
    blocked = _load_allowed(name, kind, deps, declaration)
    if blocked is not None:
        return note_rejection(name, blocked)
    mount_package(package, code_dir)
    return PluginManifestDTO(
        name=name,
        deps=deps,
        declaration=declaration,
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
) -> str | None:
    """按短名、接口包区间与声明档位判这只收不收

    - 收即交出 None，不收交出原因
    """
    if kind == PLUGIN_KIND and name in BUNDLED_PLUGINS:
        return "短名撞内置"
    required = requires_of(deps, SDK_DISTRIBUTION)
    if not required or requires_met(SDK_VERSION, required) is not True:
        return "接口包区间缺失或不满足"
    if not is_priority_allowed(declaration.priority, bundled=kind == BUNDLED_KIND):
        return "档位非 NORMAL"
    return None
