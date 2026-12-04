"""分节共用的违规构造与 AST、文本助手

- 违规条目构造，节名由各分节传入
- 取定义节点的 docstring 字面量与全部定义节点，供骨架、拆分、Docstring、注释、文案分节共用
- 主入口守卫判定与驼峰转大写
- 两种分号与中文收尾标点的正则，供 Docstring 与注释分节共用
- 模块级常量命名正则，供常量与命名风格分节共用
- 紧邻整行注释判定，供命名风格与文案分节共用
"""

from __future__ import annotations

import ast
import re
from typing import TYPE_CHECKING

from ._common import Finding

if TYPE_CHECKING:
    from ._common import FileData

# Docstring 与注释分节共用，分号与中文收尾标点同判
SEMICOLON_RE = re.compile(r"[;；]")
CN_BREAK_RE = re.compile(r"[，、；;]$")

# 模块级常量命名：至多一个前导下划线，中段大写字母数字下划线
UPPER_CONST_RE = re.compile(r"^_?[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$")

_CAMEL_SPLIT_RE = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])")


def finding(
    section: str,
    file: FileData,
    line: int,
    message: str,
    hard: bool = True,
) -> Finding:
    """按分节名构造违规条目"""
    return Finding(section, file.rel, line, message, hard)


def is_main_guard(test: ast.expr) -> bool:
    """判断 if 测试是否为 `__name__ == "__main__"` 守卫"""
    return (
        isinstance(test, ast.Compare)
        and isinstance(test.left, ast.Name)
        and test.left.id == "__name__"
    )


def camel_to_upper(name: str) -> str:
    """驼峰转下划线大写"""
    return _CAMEL_SPLIT_RE.sub("_", name).upper()


def docstring_node(holder: ast.AST) -> ast.Constant | None:
    """取定义节点 body 首句的 docstring 字面量"""
    body = getattr(holder, "body", None)
    first = body[0] if body else None
    if (
        isinstance(first, ast.Expr)
        and isinstance(first.value, ast.Constant)
        and isinstance(first.value.value, str)
    ):
        return first.value
    return None


def docstring_holders(tree: ast.Module) -> list[ast.AST]:
    """模块与全部函数类的节点，按出现顺序"""
    return [
        tree,
        *[
            n
            for n in ast.walk(tree)
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
        ],
    ]


def comments_between(file: FileData, after: int, before: int) -> bool:
    """开区间内存在整行注释"""
    return any(after < line < before for line in file.comments)


def comment_above(file: FileData, line: int) -> bool:
    """紧邻上一行是整行注释"""
    return (line - 1) in file.comments
