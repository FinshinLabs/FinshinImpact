"""插件加载记录读取器

- 从统一清单服务取候选加载记录，按实例启用集算启用序列
- 档位从代码声明读，同档按插件短名字典序
- 命令名被在场插件拿走的整只不放行
"""

import importlib.util
from pathlib import Path

from finshin_sdk.contracts import PluginManifestDTO
from finshin_sdk.domain import PluginClaim
from system.plugin_manifest import load_plugin_manifests
from system.plugin_roster import is_plugin_enabled, resolve_claims
from system.plugin_state import StateKeys, load_instance_enabled
from system.profile_env import INSTANCE_PROFILE_NAME

from ..paths import PROFILE_DIR


def _resolve_enabled(
    manifests: list[PluginManifestDTO],
    enabled: frozenset[str] | None,
) -> list[PluginManifestDTO]:
    """计算启用插件序列

    - 在场与否由 is_plugin_enabled 定，随包短名表里的插件恒启用
    - 档位读自身代码声明，同档按插件短名字典序
    """
    return sorted(
        (
            manifest
            for manifest in manifests
            if is_plugin_enabled(manifest.name, enabled)
        ),
        key=lambda manifest: (manifest.declaration.priority, manifest.name),
    )


def _declared_commands(manifest: PluginManifestDTO) -> tuple[str, ...]:
    """取代码声明里的命令名"""
    return tuple(
        command.cmd
        for section in manifest.declaration.help
        for command in section.commands
    )


def plugin_code_dir(manifest: PluginManifestDTO) -> Path | None:
    """按加载记录定位包目录，供宿主读取包内资源

    - 按入口点包名定位，不导入插件包
    """
    spec = importlib.util.find_spec(manifest.entry)
    if spec is None or not spec.submodule_search_locations:
        return None
    return Path(next(iter(spec.submodule_search_locations)))


def _enabled_manifests(state_path: Path) -> list[PluginManifestDTO]:
    """读取启用插件的加载记录序列

    - 一份清单都没有时返回空列表
    - 命令名被在场插件拿走的整只不进序列，互抢的多只外部件一起不作数
    """
    manifests = load_plugin_manifests()
    enabled = load_instance_enabled(state_path, StateKeys.ENABLED)
    claims = [
        PluginClaim(
            name=manifest.name,
            commands=_declared_commands(manifest),
            bundled=manifest.bundled,
        )
        for manifest in manifests
    ]
    allowed, _ = resolve_claims(claims, enabled)

    return [
        manifest
        for manifest in _resolve_enabled(manifests, enabled)
        if manifest.name in allowed
    ]


def instance_enabled_manifests() -> list[PluginManifestDTO]:
    """读取本实例启用插件的加载记录序列

    - 实例自描述文件固定取当前实例
    """
    return _enabled_manifests(PROFILE_DIR / INSTANCE_PROFILE_NAME)
