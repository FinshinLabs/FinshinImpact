"""环境保留清单

- 六路依赖并成一份去重的保留清单，同名取先读到的那条 pin
- 随包三只排在外部插件之前，同名冲突优先保随包
- 同名被两处钉了不同版本时交出说明行
"""

from finshin_sdk import SDK_DISTRIBUTION
from finshin_sdk.domain.ids import PlatformCode
from skin.messages import PluginMessage
from system.distributions import installed_version
from system.plugin_roster import is_plugin_enabled
from system.plugin_state import StateKeys, load_instance_enabled
from system.profile_env import INSTANCE_PROFILE_NAME, INSTANCES_DIR
from system.tool_settings import DEVTOOLS_DECLARATION, declaration

from ..adapter_manifest import adapter_deps_union, installed_adapter_pins
from .deps_manifest import load_manifests, top_package_name


def keep_plan(exclude: PlatformCode | None = None) -> tuple[list[str], list[str]]:
    """全局保留清单与冲突说明，一次算齐

    - 核心依赖、接口包、适配器声明依赖、已装适配器包与全实例启用插件依赖并集
    - 同一只库只留一条，取各路顺序里先读到的那条 pin
    - 启用集按盘上状态现读
    - 点名排除即不计那一平台适配器的声明与包
    """
    return _merge_keep(exclude)


def keep_union(exclude: PlatformCode | None = None) -> list[str]:
    """全局保留清单，口径见 keep_plan"""
    return keep_plan(exclude)[0]


def dev_dependencies() -> list[str]:
    """读取开发工具清单

    - 只取钉了版本的条目，声明文件不在场返回空表
    """
    data = declaration(DEVTOOLS_DECLARATION)
    return [
        pin for pin in data.get("project", {}).get("dependencies", []) if "==" in pin
    ]


def _keep_sources(exclude: PlatformCode | None = None) -> list[list[str]]:
    """按保留优先级排开的各路依赖

    - 核心依赖与接口包最高
    - 随包三只的依赖先于适配器与外部插件，撞名时随包不被挤掉
    """
    return [
        _core_dependencies(),
        _installed_sdk_pin(),
        _bundled_deps_union(),
        adapter_deps_union(exclude),
        installed_adapter_pins(exclude),
        _external_deps_union(),
    ]


def _installed_sdk_pin() -> list[str]:
    """已装接口包的 pin

    - 不在场不追加
    """
    version = installed_version(SDK_DISTRIBUTION)
    return [f"{SDK_DISTRIBUTION}=={version}"] if version else []


def _core_dependencies() -> list[str]:
    """读取项目声明的核心依赖

    - 声明文件缺失时返回空表
    """
    data = declaration()
    return list(data.get("project", {}).get("dependencies", []))


def _merge_keep(
    exclude: PlatformCode | None = None,
) -> tuple[list[str], list[str]]:
    """聚合保留清单与冲突说明"""
    kept: dict[str, str] = {}
    notes: list[str] = []
    for pin in (pin for source in _keep_sources(exclude) for pin in source):
        name = top_package_name(pin)
        if not name:
            continue
        winner = kept.setdefault(name, pin)
        if winner != pin:
            notes.append(
                PluginMessage.KEEP_CONFLICT.format(name=name, kept=winner, skipped=pin)
            )

    return list(kept.values()), notes


def _bundled_deps_union() -> list[str]:
    """汇总随包三只的依赖

    - 随包插件恒在场，不看勾选
    """
    return [
        pin
        for manifest in load_manifests()
        if manifest.bundled
        for pin in manifest.deps
    ]


def _external_deps_union() -> list[str]:
    """汇总全部实例已启用外部插件的依赖并集

    - 实例目录逐个子目录扫自描述文件，目录不存在返回空表
    - 随包插件另走 _bundled_deps_union，这里只收外部
    """
    items: list[str] = []
    if not INSTANCES_DIR.is_dir():
        return items

    manifests = load_manifests()
    for path in sorted(INSTANCES_DIR.iterdir()):
        if not path.is_dir():
            continue
        enabled = load_instance_enabled(path / INSTANCE_PROFILE_NAME, StateKeys.ENABLED)
        for manifest in manifests:
            if manifest.bundled:
                continue
            if is_plugin_enabled(manifest.name, enabled):
                items.extend(manifest.deps)
    return items
