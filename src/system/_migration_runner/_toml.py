"""配置文本渲染

- 迁移写回用，只靠标准库
- 表头与键按原层级展开，字符串与控制符统一转义
"""

from typing import Any

from ..toml_syntax import quote_key, render_value


def render(document: dict[str, Any]) -> str:
    """整份配置渲染成 TOML 文本"""
    units: list[str] = []
    for name, value in document.items():
        if _is_table(value):
            continue
        units.append(f"{quote_key(name)} = {render_value(value)}")
    for name, value in document.items():
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    _emit_table((name,), item, units, array=True)
        elif isinstance(value, dict):
            _emit_table((name,), value, units)
    return ("\n\n".join(units) + "\n") if units else ""


def _emit_table(
    header: tuple[str, ...],
    table: dict[str, Any],
    units: list[str],
    *,
    array: bool = False,
) -> None:
    head = f"[[{_header(header)}]]" if array else f"[{_header(header)}]"
    rows = [
        f"{quote_key(k)} = {render_value(v)}"
        for k, v in table.items()
        if not _is_table(v)
    ]
    units.append(head + ("\n" + "\n".join(rows) if rows else ""))
    for key, value in table.items():
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    _emit_table((*header, key), item, units, array=True)
        elif isinstance(value, dict):
            _emit_table((*header, key), value, units)


def _header(parts: tuple[str, ...]) -> str:
    return ".".join(quote_key(part) for part in parts)


def _is_table(value: Any) -> bool:
    if isinstance(value, dict):
        return True
    return (
        isinstance(value, list)
        and bool(value)
        and all(isinstance(item, dict) for item in value)
    )
