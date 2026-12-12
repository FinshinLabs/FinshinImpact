"""TOML 语法常量与渲染

- bare key 字符集与 basic string 单字符转义
- 值、键与字符串的写法只此一份
- 配置写盘与迁移渲染共用这一份
"""

import re
from collections.abc import Mapping
from datetime import date, datetime, time
from typing import Any

# TOML bare key 字符集，集外的键名与表头段名一律加双引号
_BARE_KEY = re.compile(r"[A-Za-z0-9_-]+")

# basic string 的单字符转义，表外控制符走 \u00XX
_STRING_ESCAPES = {
    '"': '\\"',
    "\\": "\\\\",
    "\b": "\\b",
    "\t": "\\t",
    "\n": "\\n",
    "\f": "\\f",
    "\r": "\\r",
}


def render_value(value: Any) -> str:
    """值的 TOML 写法

    - 成员值即落盘值
    - 空值没有 TOML 写法，连同不认识的类型一并抛错，由调用处整份拒写
    """
    if isinstance(value, str):
        return quote_str(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return repr(value)
    if isinstance(value, (datetime, date, time)):
        stamp = value.isoformat()
        return f"{stamp[:-6]}Z" if stamp.endswith("+00:00") else stamp
    if isinstance(value, Mapping):
        inner = ", ".join(
            f"{quote_key(key)} = {render_value(item)}" for key, item in value.items()
        )
        return "{ " + inner + " }"
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(render_value(item) for item in value) + "]"
    raise TypeError(f"配置值不支持 {type(value).__name__}")


def quote_key(key: str) -> str:
    """bare 字符集外的键名与表头段名加双引号"""
    return key if _BARE_KEY.fullmatch(key) else quote_str(key)


def quote_str(value: str) -> str:
    """加双引号的 basic string

    - 非 ASCII 原样出
    - 控制符转义
    """
    parts: list[str] = []
    for char in value:
        escape = _STRING_ESCAPES.get(char)
        if escape:
            parts.append(escape)
        elif char < " " or char == "\x7f":
            # 0x1B 不进转义表：TOML 无 \e 写法，写出字面反斜杠 e 就读不回来
            parts.append(f"\\u{ord(char):04x}")
        else:
            parts.append(char)
    return '"' + "".join(parts) + '"'
