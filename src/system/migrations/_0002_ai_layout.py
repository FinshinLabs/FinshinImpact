"""AI 配置、代理键与文件型人设迁移

- plugin.AI 改叫 plugin.ai，model/chore 改叫 api/chat
- `adapter.tg` 的 `proxy_mode`／`proxy` 改叫 `mode`／`url`
- 旧键按现名搬运，已有新值优先
- dev8 硬编码的接口地址与模型名缺失时补回，旧温度键删除
- 旧主人并进 profile.json 后从配置与说明删除
- 旧 persona 三件搬进按配置项身份命名的目录
- 主文件固定 main.md，存档与戳固定 cache／sha
"""

import shutil
from pathlib import Path
from typing import Any

from ..profile_env import (
    INSTANCE_PROFILE_NAME,
    OWNER_KEY,
    read_profile_file,
    write_profile_file,
)
from ._runner import MigrationInstance

# 旧 AI 来源、段名、键名与人设文件位置
_OLD_SOURCE = "plugin.AI"
_NEW_SOURCE = "plugin.ai"
_OLD_SECTIONS = {"model": "api", "chore": "chat"}
_KEYS = {
    "base_url": "url",
    "api_key": "key",
    "context_k": "context",
    "context_custom_k": "context_custom",
    "waiting": "check_interval",
}
_DROP_KEYS = frozenset({"temperature"})

# dev8 把这两项写在代码里，配置表里没有。升级后缺失就用旧值补上
_LEGACY_AI_DEFAULTS = {
    "url": "https://maas.qianwenaiapi.com/compatible-mode/v1",
    "model": "qwen3.7-flash",
}
_PROXY_SOURCE = "adapter.tg"
_PROXY_SECTION = "proxy"
_PROXY_KEYS = {"proxy_mode": "mode", "proxy": "url"}
_OLD_PERSONA = "persona"
_NEW_PERSONA = Path("config") / "plugin.ai.chat.persona"
_MAIN_NAME = "main.md"
_LEGACY_FILES = {
    "persona.md": _MAIN_NAME,
    "applied.cache": "cache",
    "template.sha256": "sha",
}
_BACKUP_SUFFIX = ".bak"


def matches(instance: MigrationInstance) -> bool:
    """旧 AI 形状或旧人设目录在场即命中"""
    return (
        _has_old_source(instance.document)
        or _has_old_proxy_keys(instance.document)
        or bool(_owner_locations(instance.document))
        or _has_persona_move(instance.root)
    )


def apply(instance: MigrationInstance) -> tuple[bool, list[str]]:
    """搬旧 AI 配置、主人与人设文件"""
    notes: list[str] = []
    moved = _move_source(instance.document, notes)
    moved = _move_proxy_keys(instance.document, notes) or moved
    moved = _move_owner(instance, notes) or moved
    moved = _move_persona(instance.root, notes) or moved
    return moved, notes


def _has_old_source(document: dict[str, Any]) -> bool:
    blocks = document.get("source")
    return isinstance(blocks, list) and any(
        isinstance(block, dict) and block.get("id") == _OLD_SOURCE for block in blocks
    )


def _move_source(document: dict[str, Any], notes: list[str]) -> bool:
    blocks = document.get("source")
    if not isinstance(blocks, list):
        return False
    moved = False
    for block in tuple(blocks):
        if not isinstance(block, dict) or block.get("id") != _OLD_SOURCE:
            continue
        target = _find_block(blocks, _NEW_SOURCE)
        if target is None:
            target = {"id": _NEW_SOURCE}
            blocks.append(target)
        for section, value in tuple(block.items()):
            if section == "id" or not isinstance(section, str):
                continue
            _merge(target, _target_section(section), value, notes)
        if _dev8_ai_block(block):
            _backfill_ai_defaults(target, notes)
        blocks.remove(block)
        notes.append(f"来源 {_OLD_SOURCE} -> {_NEW_SOURCE}")
        moved = True
    return moved


def _has_old_proxy_keys(document: dict[str, Any]) -> bool:
    blocks = document.get("source")
    if not isinstance(blocks, list):
        return False
    for block in blocks:
        if not isinstance(block, dict) or block.get("id") != _PROXY_SOURCE:
            continue
        values = block.get(_PROXY_SECTION)
        if not isinstance(values, dict):
            continue
        if any(key in values for key in _PROXY_KEYS):
            return True
        note_values = values.get("notes")
        if isinstance(note_values, dict) and any(
            key in note_values for key in _PROXY_KEYS
        ):
            return True
    return False


def _move_proxy_keys(document: dict[str, Any], notes: list[str]) -> bool:
    """代理两键在来源块里按新名落定，新名已有值优先"""
    blocks = document.get("source")
    if not isinstance(blocks, list):
        return False
    moved = False
    for block in blocks:
        if not isinstance(block, dict) or block.get("id") != _PROXY_SOURCE:
            continue
        values = block.get(_PROXY_SECTION)
        if not isinstance(values, dict):
            continue
        path = f"{_PROXY_SOURCE}.{_PROXY_SECTION}"
        moved = _rename_key_map(values, path, _PROXY_KEYS, notes) or moved
        note_values = values.get("notes")
        if isinstance(note_values, dict):
            moved = (
                _rename_key_map(note_values, f"{path}.notes", _PROXY_KEYS, notes)
                or moved
            )
    return moved


def _rename_key_map(
    values: dict[str, Any], path: str, mapping: dict[str, str], notes: list[str]
) -> bool:
    """按映射把旧键就地换成新键，新键已有值优先"""
    moved = False
    for old, new in mapping.items():
        if old not in values:
            continue
        if new in values:
            notes.append(f"  {path}.{new} 已有值，旧值不采用")
        else:
            values[new] = values[old]
            notes.append(f"  {path}.{new} 取旧值")
        del values[old]
        moved = True
    return moved


def _dev8_ai_block(block: dict[str, Any]) -> bool:
    """旧 AI 段只有密钥与温度，接口地址和模型名靠代码默认"""
    model = block.get("model")
    if not isinstance(model, dict) or not isinstance(model.get("api_key"), str):
        return False
    return bool(model["api_key"].strip()) and not ({"base_url", "model"} & set(model))


def _backfill_ai_defaults(target: dict[str, Any], notes: list[str]) -> None:
    """把 dev8 写在代码里的两项补进新段"""
    api = target.get("api")
    if not isinstance(api, dict):
        return
    for key, value in _LEGACY_AI_DEFAULTS.items():
        if key in api:
            continue
        api[key] = value
        notes.append(f"  {_NEW_SOURCE}.api.{key} 取 dev8 默认值")


def _find_block(blocks: list[Any], source: str) -> dict[str, Any] | None:
    for block in blocks:
        if isinstance(block, dict) and block.get("id") == source:
            return block
    return None


def _target_section(section: str) -> str:
    """旧段名换成新段名，带 .notes 后缀的也一起换"""
    base, dot, suffix = section.partition(".")
    mapped = _OLD_SECTIONS.get(base, base)
    return f"{mapped}.{suffix}" if dot else mapped


def _merge(target: dict[str, Any], section: str, value: Any, notes: list[str]) -> None:
    if not isinstance(value, dict):
        if section not in target:
            target[section] = value
        else:
            notes.append(f"  {_NEW_SOURCE}.{section} 已有值，旧值不采用")
        return
    current = target.setdefault(section, {})
    if not isinstance(current, dict):
        notes.append(f"  {_NEW_SOURCE}.{section} 不是表，旧值不采用")
        return
    for key, item in value.items():
        if key == "notes" and isinstance(item, dict):
            _merge_notes(current.setdefault("notes", {}), section, item, notes)
            continue
        if key in _DROP_KEYS:
            notes.append(f"  {_NEW_SOURCE}.{section}.{key} 旧项已删")
            continue
        name = _KEYS.get(key, key)
        if name not in current:
            current[name] = item
            notes.append(f"  {_NEW_SOURCE}.{section}.{name} 取旧值")
        else:
            notes.append(f"  {_NEW_SOURCE}.{section}.{name} 已有值，旧值不采用")
    if not current.get("notes"):
        current.pop("notes", None)


def _merge_notes(
    target: dict[str, Any],
    section: str,
    source: dict[str, Any],
    notes: list[str],
) -> None:
    """说明子表的键跟着字段键改名，新键已有值优先"""
    if not isinstance(target, dict):
        notes.append(f"  {_NEW_SOURCE}.{section}.notes 不是表，旧值不采用")
        return
    for key, text in source.items():
        if key in _DROP_KEYS:
            notes.append(f"  {_NEW_SOURCE}.{section}.notes.{key} 旧项已删")
            continue
        name = _KEYS.get(key, key)
        if name not in target:
            target[name] = text
            notes.append(f"  {_NEW_SOURCE}.{section}.notes.{name} 取旧值")
        else:
            notes.append(f"  {_NEW_SOURCE}.{section}.notes.{name} 已有值，旧值不采用")


def _move_owner(instance: MigrationInstance, notes: list[str]) -> bool:
    locations = _owner_locations(instance.document)
    if not locations:
        return False
    profile = instance.root / INSTANCE_PROFILE_NAME
    data = read_profile_file(profile)
    if not data:
        notes.append(f"{INSTANCE_PROFILE_NAME} 读不出，旧主人未动")
        return False
    if OWNER_KEY not in data:
        backup = profile.with_name(profile.name + _BACKUP_SUFFIX)
        if not backup.exists():
            shutil.copyfile(profile, backup)
        data[OWNER_KEY] = locations[0][2]
        try:
            write_profile_file(profile, data)
        except OSError as error:
            notes.append(f"旧主人未写盘（{error}）")
            return False
        notes.append(f"旧主人已搬进 {INSTANCE_PROFILE_NAME}.{OWNER_KEY}")
    else:
        notes.append(f"{INSTANCE_PROFILE_NAME}.{OWNER_KEY} 已有值，旧值不采用")
    for block, section, _ in locations:
        values = block.get(section)
        if not isinstance(values, dict):
            continue
        values.pop("owner", None)
        note_values = values.get("notes")
        if isinstance(note_values, dict):
            note_values.pop("owner", None)
            if not note_values:
                values.pop("notes", None)
    return True


def _owner_locations(
    document: dict[str, Any],
) -> list[tuple[dict[str, Any], str, str]]:
    blocks = document.get("source")
    if not isinstance(blocks, list):
        return []
    locations: list[tuple[dict[str, Any], str, str]] = []
    for block in blocks:
        if not isinstance(block, dict):
            continue
        source = block.get("id")
        if source not in (_OLD_SOURCE, _NEW_SOURCE):
            continue
        for section in ("chore", "chat"):
            values = block.get(section)
            if isinstance(values, dict) and isinstance(values.get("owner"), str):
                locations.append((block, section, values["owner"]))
    return sorted(locations, key=lambda item: item[0].get("id") != _NEW_SOURCE)


def _has_persona_move(root: Path) -> bool:
    old_dir = root / _OLD_PERSONA
    return any(
        (old_dir / old_name).is_file() and not (root / _NEW_PERSONA / new_name).exists()
        for old_name, new_name in _LEGACY_FILES.items()
    )


def _move_persona(root: Path, notes: list[str]) -> bool:
    old_dir = root / _OLD_PERSONA
    new_dir = root / _NEW_PERSONA
    if not old_dir.is_dir():
        return False
    moved = False
    for old_name, new_name in _LEGACY_FILES.items():
        old = old_dir / old_name
        if not old.is_file():
            continue
        target = new_dir / new_name
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            notes.append(f"人设 {old_name} 新位置已有值，旧文件保留")
            continue
        try:
            shutil.move(str(old), str(target))
        except OSError as error:
            notes.append(f"人设 {old_name} 未搬成（{error}）")
            continue
        notes.append(f"人设 {old_name} -> {_NEW_PERSONA / new_name}")
        moved = True
    if not any(old_dir.iterdir()):
        old_dir.rmdir()
    return moved
