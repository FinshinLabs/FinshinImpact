"""旧布局整成当前形状

- 顶层 proxy/model/ai/chore/data 按原键名与值整段搬进来源块
- core.data 搬进 plugin.AI.data
- plugins.toml 的启用集与目录指纹搬进 profile.json 的 plugins 块
- 新位置已有值为准，旧值只补缺
- 旧插件状态文件改名留底，其余内容保持原样
"""

import tomllib
from pathlib import Path
from typing import Any

from finshin_sdk.migration import MigrationInstance

_AI_DATA = ("plugin.AI", "data")
_CORE_DATA = ("core", "data")

# 旧裸段到新段名的对照表。顺序决定多个旧段争同一键时谁先落定
_MAPPING: tuple[tuple[str, str, str], ...] = (
    ("proxy", "adapter.tg", "proxy"),
    ("model", "plugin.AI", "model"),
    ("ai", "plugin.AI", "model"),
    ("chore", "plugin.AI", "chore"),
    ("data", *_AI_DATA),
)

_OLD_SECTIONS = tuple(old for old, _, _ in _MAPPING)

# 旧插件状态文件与自描述文件里的历史字面量
_OLD_STATE_NAME = "plugins.toml"
_PROFILE_NAME = "profile.json"
_PLUGINS_BLOCK = "plugins"
_ENABLED_KEY = "enabled"
_CATALOG_KEY = "catalog"


def matches(instance: MigrationInstance) -> bool:
    """旧配置或旧插件状态任一在场即命中"""
    return (
        _has_bare_sections(instance.document)
        or _has_core_data(instance.document)
        or (instance.root / _OLD_STATE_NAME).is_file()
    )


def apply(instance: MigrationInstance) -> tuple[bool, list[str]]:
    """搬旧配置与插件状态，交出「动过」与逐条说明"""
    notes: list[str] = []
    moved = _move_core_data(instance.document, notes)
    moved = _move_bare_sections(instance.document, notes) or moved
    moved = _move_plugin_state(instance, notes) or moved
    return moved, notes


def _has_bare_sections(document: dict[str, Any]) -> bool:
    """顶层还留着旧段，且 source 缺省或已是表列表"""
    if "source" in document and not isinstance(document["source"], list):
        return False
    return any(isinstance(document.get(old), dict) for old in _OLD_SECTIONS)


def _has_core_data(document: dict[str, Any]) -> bool:
    blocks = document.get("source")
    if not isinstance(blocks, list):
        return False
    return any(
        isinstance(block, dict)
        and str(block.get("id", "")) == _CORE_DATA[0]
        and isinstance(block.get(_CORE_DATA[1]), dict)
        for block in blocks
    )


def _move_core_data(document: dict[str, Any], notes: list[str]) -> bool:
    """core.data 搬进 AI 数据段，交出是否动过"""
    blocks = document.get("source")
    if not isinstance(blocks, list):
        return False
    moved = False
    for block in tuple(blocks):
        if not isinstance(block, dict) or str(block.get("id", "")) != _CORE_DATA[0]:
            continue
        value = block.get(_CORE_DATA[1])
        if not isinstance(value, dict):
            continue
        _merge_section(document, _AI_DATA[0], _AI_DATA[1], value, "core.data", notes)
        del block[_CORE_DATA[1]]
        if set(block) == {"id"}:
            blocks.remove(block)
        moved = True
    return moved


def _move_bare_sections(document: dict[str, Any], notes: list[str]) -> bool:
    """按对照表搬段，交出是否动过"""
    if not _has_bare_sections(document):
        return False
    for old, source, section in _MAPPING:
        if old not in document:
            continue
        value = document[old]
        if not isinstance(value, dict):
            notes.append(f"顶层 {old} 不是表，原样保留")
            continue
        _merge_section(document, source, section, value, f"[{old}]", notes)
        del document[old]
    return True


def _merge_section(
    document: dict[str, Any],
    source: str,
    section: str,
    value: dict[str, Any],
    origin: str,
    notes: list[str],
) -> None:
    """旧段并进来源块，已有键保留新值"""
    blocks: list[Any] = document.setdefault("source", [])
    block: dict[str, Any] | None = _find_block(blocks, source)
    if block is None:
        block = {"id": source}
        blocks.append(block)
    target: dict[str, Any] = block.setdefault(section, {})
    notes.append(f"搬 {origin} -> {source}.{section}")
    _merge_missing(target, value, f"{source}.{section}", notes)


def _find_block(blocks: list[Any], source: str) -> dict[str, Any] | None:
    for element in blocks:
        if isinstance(element, dict) and str(element.get("id", "")) == source:
            return element
    return None


def _merge_missing(
    target: dict[str, Any],
    source: dict[str, Any],
    path: str,
    notes: list[str],
) -> None:
    for key, value in source.items():
        if key not in target:
            target[key] = value
            notes.append(f"  {path}.{key} 取旧值")
        elif isinstance(target[key], dict) and isinstance(value, dict):
            _merge_missing(target[key], value, f"{path}.{key}", notes)
        else:
            notes.append(f"  {path}.{key} 新段已有同键，旧值不采用")


def _move_plugin_state(instance: MigrationInstance, notes: list[str]) -> bool:
    """把旧插件状态搬进自描述文件，交出是否动过

    - 自描述文件读不出时旧文件与内容保持原样
    - 自描述文件已有状态块时旧文件改名留底
    - 写盘失败时旧文件保持原样
    """
    old = instance.root / _OLD_STATE_NAME
    if not old.is_file():
        return False
    data = instance.read_profile()
    if not data:
        notes.append(f"{_PROFILE_NAME} 读不出，插件状态未动")
        return False

    if _PLUGINS_BLOCK in data:
        notes.extend(_retired(old, "插件状态新位置已有值，旧文件改名留底"))
        return True

    try:
        document = tomllib.loads(old.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as e:
        notes.append(f"{_OLD_STATE_NAME} 读不出，未动（{e}）")
        return False

    raw = document.get(_ENABLED_KEY, [])
    enabled = [str(item) for item in raw] if isinstance(raw, list) else []
    catalog = str(document.get(_CATALOG_KEY, ""))

    try:
        instance.write_plugin_state(enabled, catalog)
    except (OSError, ValueError) as e:
        notes.append(f"插件状态未写盘（{e}）")
        return False

    notes.extend(_retired(old, f"插件状态已并进 {_PROFILE_NAME}，旧文件改名留底"))
    return True


def _retired(old: Path, done: str) -> list[str]:
    """旧文件改名留底，改名失败时交错误说明"""
    target = old.with_name(old.name + ".bak")
    try:
        target.unlink(missing_ok=True)
        old.rename(target)
    except OSError as e:
        return [f"旧文件改名未成（{e}）"]

    return [done]
