"""插件加载记录读取

- 面板与启动判定读统一清单服务交来的加载记录
- 外部插件的库取自家声明的依赖表，随包插件的库在根声明里
- 目录指纹只随名称、依赖与资源变化
"""

import re
from typing import Any

from finshin_sdk.contracts import PluginManifestDTO
from system.digest import lines_digest
from system.plugin_manifest import load_plugin_manifests, shadowed_plugins
from system.plugin_state import StateKeys, load_instance_catalog, state_path_of

# 依赖 pin 串顶层包名截断符，"playwright>=1.40" 切出 "playwright"
_PIN_SPLIT = re.compile(r"[<>=!~\[;\s]+")


def load_manifests() -> list[PluginManifestDTO]:
    """取全仓插件加载记录

    - 同名按清单服务的先后取先读到的，随包压住外部同名
    - 随包件先成一组，两组组内都按显示名的拼音序
    """
    return sorted(load_plugin_manifests(), key=_sort_key)


def shadowed_manifests() -> list[tuple[PluginManifestDTO, str]]:
    """读出被同名前一份顶掉的插件记录

    - 交出 (被顶掉的加载记录, 插件名) 序列
    """
    return shadowed_plugins()


def catalog_digest(manifests: list[PluginManifestDTO]) -> str:
    """计算目录指纹

    - 只摘要名称、依赖与资源
    - 行序与扫描顺序无关，同集合必同摘要
    """
    items = sorted(
        f"{manifest.name}"
        f"|{'|'.join(manifest.deps)}"
        f"|{'|'.join(manifest.declaration.assets)}"
        for manifest in manifests
    )
    return lines_digest(items)


def _sort_key(manifest: PluginManifestDTO) -> tuple[Any, ...]:
    """拼面板行序的排序键

    - 先按是否随包分两组，组内按显示名的拼音序
    - 显示名取标题，没填标题时退化成插件短名
    - 拼音相同再比显示名整串，仍相同比插件短名
    """
    display = manifest.declaration.title or manifest.name
    return (
        not manifest.bundled,
        _pinyin_key(display),
        display.lower(),
        manifest.name,
    )


def _pinyin_key(text: str) -> tuple[str, ...]:
    """把文本切成拼音片段用于排序

    - 非汉字片段原样保留，中英混排的标题照该片段比
    """
    from pypinyin import lazy_pinyin

    return tuple(piece.lower() for piece in lazy_pinyin(text))


def panel_needed(code: str) -> bool:
    """判断是否需要自动弹面板

    - 状态缺失、缺目录指纹或指纹与现目录不符，任一为真
    """
    catalog = load_instance_catalog(state_path_of(code), StateKeys.CATALOG)
    if not catalog:
        return True
    manifests = load_manifests()
    if not manifests:
        return False
    return catalog_digest(manifests) != catalog


def top_package_name(pin: str) -> str:
    """从依赖 pin 串截出顶层包名"""
    return _PIN_SPLIT.split(pin, 1)[0]
