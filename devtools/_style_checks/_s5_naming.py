"""命名与门面导出分节检查

- 被其他模块导入的符号禁 `_` 前缀
- 私有模块不得替公开符号当导入路径，消费方应改从来源模块直连
- 消费者只算 src 侧调用，devtools 直连内部实现不属业务消费，其引用不给私有名转正
- 门面出口细则委托 _s5e_facade_exports
- 模块级常量细则委托 _s5c_constants
- 命名风格细则委托 _s5b_naming_style
"""

from __future__ import annotations

import ast
from functools import partial
from typing import TYPE_CHECKING

from ._common import Finding, ImportGraph
from ._s5b_naming_style import check_style
from ._s5c_constants import check_constants
from ._s5e_facade_exports import check as check_facade_exports
from ._shared import finding

if TYPE_CHECKING:
    from ._common import FileData

_f = partial(finding, "命名与门面导出")


def check(files: list[FileData], graph: ImportGraph) -> list[Finding]:
    """扫描命名与门面导出违规"""
    findings: list[Finding] = []
    dynamic = _getattr_names(files)
    findings.extend(check_facade_exports(files, graph))
    findings.extend(_check_symbol_prefix(files, graph))
    findings.extend(_check_private_reexport(files, graph))
    for file in files:
        if file.parse_error:
            continue
        findings.extend(check_constants(file, graph, dynamic))
    findings.extend(check_style(files))
    return findings


def _getattr_names(files: list[FileData]) -> set[str]:
    """全树内 getattr 第二参数字面量，动态加载消费方对静态图不可见"""
    names: set[str] = set()
    for file in files:
        if file.parse_error:
            continue
        for node in ast.walk(file.tree):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name):
                continue
            if node.func.id != "getattr" or len(node.args) < 2:
                continue
            second = node.args[1]
            if isinstance(second, ast.Constant) and isinstance(second.value, str):
                names.add(second.value)
    return names


def _check_symbol_prefix(files: list[FileData], graph: ImportGraph) -> list[Finding]:
    """符号私有性一致检查"""
    findings: list[Finding] = []
    consumed: dict[str, dict[str, set[str]]] = {}
    for target, consumers in graph.consumers.items():
        target_devtools = target in graph.devtools_modules
        merged: dict[str, set[str]] = {}
        for consumer, symbols in consumers.items():
            if consumer == target:
                continue
            if consumer in graph.devtools_modules and not target_devtools:
                continue
            for symbol in symbols:
                if symbol and symbol != "*":
                    merged.setdefault(symbol, set()).add(consumer)
        consumed[target] = merged
    for file in files:
        if file.parse_error or not file.module:
            continue
        defs = _def_defs(file)
        usage = consumed.get(file.module, {})
        for name, line in sorted(defs.items(), key=lambda kv: kv[1]):
            if not name.startswith("_") or name.startswith("__"):
                continue
            users = usage.get(name, set())
            if users:
                joined = ", ".join(sorted(users)[:3])
                findings.append(
                    _f(
                        file,
                        line,
                        f"被其他模块导入的符号 `{name}` 带 `_` 前缀（{joined}）",
                        hard=True,
                    ),
                )
    return findings


def _check_private_reexport(files: list[FileData], graph: ImportGraph) -> list[Finding]:
    """私有模块不得替公开符号当导入路径"""
    findings: list[Finding] = []
    for file in files:
        if file.parse_error or file.is_init or not file.stem.startswith("_"):
            continue
        forwarded = _imported_names(file)
        for consumer, symbols in sorted(graph.consumers.get(file.module, {}).items()):
            if consumer == file.module:
                continue
            for symbol in sorted(symbols & forwarded.keys()):
                if symbol.startswith("_"):
                    continue
                findings.append(
                    _f(
                        file,
                        forwarded[symbol],
                        f"私有模块转发公开符号 `{symbol}`（{consumer} 经本模块取用），"
                        "应改从来源模块直连",
                        hard=True,
                    ),
                )
    return findings


def _imported_names(file: FileData) -> dict[str, int]:
    """模块级 from 导入进来的名字到行号"""
    return {
        alias.asname or alias.name: node.lineno
        for node in file.tree.body
        if isinstance(node, ast.ImportFrom)
        for alias in node.names
    }


def _def_defs(file: FileData) -> dict[str, int]:
    """模块级函数与类的名字到行号"""
    return {
        node.name: node.lineno
        for node in file.tree.body
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef)
    }
