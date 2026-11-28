"""配置待办落盘"""

import json
from dataclasses import dataclass
from typing import Literal

from finshin_sdk.domain.config import ConfigRef
from system.atomic_write import write_text_atomic

from ..paths import CONFIG_DIR

_PENDING_FILE = CONFIG_DIR / "pending.json"

# 保存后还没做完的动作，restart 要重启，dispatch 只派发订阅
PendingAction = Literal["restart", "dispatch"]


@dataclass(frozen=True, slots=True)
class PendingConfig:
    """一次来源保存后还没做完的动作"""

    action: PendingAction
    changed: tuple[ConfigRef, ...]


def read_pending() -> PendingConfig | None:
    """读待办，文件坏或缺项按没有待办算"""
    try:
        raw = json.loads(_PENDING_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(raw, dict) or raw.get("action") not in ("restart", "dispatch"):
        return None
    items = raw.get("changed")
    if not isinstance(items, list):
        return None
    changed: list[ConfigRef] = []
    for item in items:
        if not isinstance(item, dict):
            return None
        section, key = item.get("section"), item.get("key")
        if not isinstance(section, str) or not isinstance(key, str):
            return None
        changed.append(ConfigRef(section, key))
    return PendingConfig(raw["action"], tuple(changed))


def write_pending(pending: PendingConfig) -> None:
    """写待办，失败由调用方中止本次生效"""
    write_text_atomic(
        _PENDING_FILE,
        json.dumps(
            {
                "action": pending.action,
                "changed": [
                    {"section": item.section, "key": item.key}
                    for item in pending.changed
                ],
            },
            ensure_ascii=False,
            indent=2,
        ),
    )


def clear_pending() -> None:
    """撤掉已完成的待办"""
    _PENDING_FILE.unlink(missing_ok=True)
