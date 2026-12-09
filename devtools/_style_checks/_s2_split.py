"""拆分粒度分节检查

- 单函数体超 80 行硬拆
"""

from __future__ import annotations

import ast
from functools import partial
from typing import TYPE_CHECKING

from ._common import Finding
from ._shared import docstring_node, finding

if TYPE_CHECKING:
    from ._common import FileData

# 单函数体硬拆线
_BODY_HARD_LINES = 80

_f = partial(finding, "拆分粒度")


def check(files: list[FileData]) -> list[Finding]:
    """扫描超长函数体"""
    findings: list[Finding] = []
    for file in files:
        if file.parse_error:
            continue
        findings.extend(_check_functions(file))
    return findings


def _check_functions(file: FileData) -> list[Finding]:
    """函数体超硬拆线报硬性"""
    findings: list[Finding] = []
    for node in _all_funcs(file.tree):
        span = _body_span(node)
        if span > _BODY_HARD_LINES:
            findings.append(
                _f(
                    file,
                    node.lineno,
                    f"函数 `{node.name}` 体 {span} 行，超 {_BODY_HARD_LINES} 行硬拆线",
                    hard=True,
                )
            )
    return findings


def _all_funcs(tree: ast.Module) -> list[ast.FunctionDef | ast.AsyncFunctionDef]:
    """收集全部函数定义"""
    return [
        n
        for n in ast.walk(tree)
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]


def _body_span(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """函数体有效行数"""
    body = list(node.body)
    if body and docstring_node(node) is not None:
        body.pop(0)
    if not body:
        return 0
    first, last = body[0], body[-1]
    return (last.end_lineno or last.lineno) - first.lineno + 1
