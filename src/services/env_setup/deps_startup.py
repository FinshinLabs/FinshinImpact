"""插件依赖规则

- 启动期定本实例结算范围，把装失败的插件移出启用集
- 保存插件选择后按全局清单补缺，只加不删
"""

from finshin_sdk.contracts import PluginManifestDTO
from system.plugin_roster import is_plugin_enabled
from system.plugin_state import (
    StateKeys,
    load_instance_enabled,
    save_state,
    state_path_of,
)

from ..tasks import settle_disabled
from .deps_keep import keep_union
from .deps_manifest import catalog_digest, load_manifests, top_package_name
from .subprocess_ops import is_pin_installed


def missing_global() -> list[str]:
    """全局保留清单里本机还缺的 pin

    - 保存插件选择后按这份清单增量补装
    """
    return [pin for pin in keep_union() if not is_pin_installed(pin)]


def target_manifests(code: str) -> list[PluginManifestDTO]:
    """取本实例应结算的插件加载记录

    - 范围是随包插件与本实例启用集
    - 随包插件不看勾选，读取侧恒并入
    """
    enabled = load_instance_enabled(state_path_of(code), StateKeys.ENABLED)
    return [
        manifest
        for manifest in load_manifests()
        if is_plugin_enabled(manifest.name, enabled)
    ]


def settle_migration_failure(code: str, manifest: PluginManifestDTO) -> None:
    """插件库迁移失败的落账

    - 外部插件移出启用集并判死该只任务
    - 随包插件只记报告，跳过本只
    """
    if manifest.bundled:
        return
    disable_one(code, manifest.name)
    settle_disabled([manifest.name])


def disable_one(code: str, name: str) -> bool:
    """把该只移出启用集并写目录指纹

    - 只删该只，不走 disable_failed 的整轮兜底
    - 该只本不在启用集即不动盘
    """
    manifests = load_manifests()
    if not manifests:
        return False
    enabled = load_instance_enabled(state_path_of(code), StateKeys.ENABLED)
    if not enabled or name not in enabled:
        return False
    ordered = [manifest.name for manifest in manifests if manifest.name in enabled]
    if name not in ordered:
        return False
    keep = [item for item in ordered if item != name]
    save_state(state_path_of(code), keep, catalog_digest(manifests))
    return True


def disable_failed(code: str, failed: list[str]) -> list[str]:
    """把安装失败的启用插件移出启用集并落盘

    - 失败项按顶层包名、资源声明或下载件名命中哪个插件就禁哪个
    - 命中不了具体插件（整轮异常）时启用集全禁
    - 落盘只写启用集与目录指纹，被禁插件名下的欠账只判死不删库
    """
    manifests = load_manifests()
    if not manifests:
        return []
    enabled = load_instance_enabled(state_path_of(code), StateKeys.ENABLED)
    if not enabled:
        return []

    tops = {top_package_name(item) for item in failed}
    ordered: list[str] = []
    dropped: list[str] = []
    for manifest in manifests:
        name = manifest.name
        if name not in enabled:
            continue
        ordered.append(name)
        deps = {top_package_name(pin) for pin in manifest.deps}
        assets = set(manifest.declaration.assets)
        tools = {tool.name for tool in manifest.declaration.tools}
        if deps & tops or assets & set(failed) or tools & set(failed):
            dropped.append(name)
    if not dropped:
        dropped = ordered

    keep = [name for name in ordered if name not in dropped]
    save_state(state_path_of(code), keep, catalog_digest(manifests))
    settle_disabled(dropped)
    return dropped
