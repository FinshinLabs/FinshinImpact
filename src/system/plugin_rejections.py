"""插件扫描丢弃记录

- 扫描层只攒记录，不引日志，由注册后的上层取出落 debug
- 记录只对单次扫描有效，取走即清空
"""

_rejections: list[tuple[str, str]] = []


def reset_rejections() -> None:
    """清空上一轮扫描的丢弃记录"""
    _rejections.clear()


def note_rejection(label: str, reason: str) -> None:
    """记一条丢弃，交出 None 以便调用点原地 return"""
    _rejections.append((label, reason))


def take_rejections() -> list[tuple[str, str]]:
    """取走本轮丢弃记录，取后清空"""
    items = list(_rejections)
    _rejections.clear()
    return items
