"""旧主人搬进自描述文件

- 认新旧两种 AI 来源名下的 chore／chat.owner
- 自描述文件已有主人时保留新值，旧键照样从配置与说明删除
- 自描述文件读不出时旧键保持原样
"""

from typing import Any

from finshin_sdk.migration import MigrationInstance

# 新旧 AI 来源名与主人键的历史字面量
_OLD_SOURCE = "plugin.AI"
_NEW_SOURCE = "plugin.ai"
_SECTIONS = ("chore", "chat")
_OWNER_KEY = "owner"
_PROFILE_NAME = "profile.json"


def matches(instance: MigrationInstance) -> bool:
    """配置里还留着任一旧主人键即命中"""
    return bool(_owner_locations(instance.document))


def apply(instance: MigrationInstance) -> tuple[bool, list[str]]:
    """把主人搬进自描述文件并从配置与说明删除"""
    locations = _owner_locations(instance.document)
    if not locations:
        return False, []
    notes: list[str] = []
    data = instance.read_profile()
    if not data:
        notes.append(f"{_PROFILE_NAME} 读不出，旧主人未动")
        return False, notes
    if _OWNER_KEY not in data:
        try:
            instance.write_profile({_OWNER_KEY: locations[0][2]})
        except (OSError, ValueError) as error:
            notes.append(f"旧主人未写盘（{error}）")
            return False, notes
        notes.append(f"旧主人已搬进 {_PROFILE_NAME}.{_OWNER_KEY}")
    else:
        notes.append(f"{_PROFILE_NAME}.{_OWNER_KEY} 已有同键，旧值不采用")
    for block, section, _ in locations:
        values = block.get(section)
        if not isinstance(values, dict):
            continue
        values.pop(_OWNER_KEY, None)
        note_values = values.get("notes")
        if isinstance(note_values, dict):
            note_values.pop(_OWNER_KEY, None)
            if not note_values:
                values.pop("notes", None)
    return True, notes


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
        for section in _SECTIONS:
            values = block.get(section)
            if isinstance(values, dict) and isinstance(values.get(_OWNER_KEY), str):
                locations.append((block, section, values[_OWNER_KEY]))
    return sorted(locations, key=lambda item: item[0].get("id") != _NEW_SOURCE)
