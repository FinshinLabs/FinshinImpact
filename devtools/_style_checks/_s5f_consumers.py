"""门面出口的消费者判据

- 自用导入须在本文件引用，字符串注解里的前向引用也算
- 公开再导出名按包外生产消费者核算
- 惰性表与子仓形状供出口分节共用
"""

from __future__ import annotations

import ast
import re
from functools import partial
from typing import TYPE_CHECKING

from ._common import DEVTOOLS_PREFIX, Finding
from ._shared import finding

if TYPE_CHECKING:
    from ._common import FileData, ImportGraph

_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

_f = partial(finding, "命名与门面导出")


def unused_private_import_findings(files: list[FileData]) -> list[Finding]:
    """门面自用导入须在本文件内被引用"""
    findings: list[Finding] = []
    for file in files:
        if file.parse_error or not file.is_init or is_subrepo(file):
            continue
        used = _referenced_names(file.tree)
        for node in ast.walk(file.tree):
            if not isinstance(node, ast.ImportFrom) or not node.level:
                continue
            for alias in node.names:
                local = _private_binding(node, alias)
                if local and local not in used:
                    findings.append(
                        _f(
                            file,
                            alias.lineno,
                            f"门面自用导入 `{local}` 未在本文件引用，删除该导入",
                            hard=True,
                        )
                    )
    return findings


def orphan_export_findings(files: list[FileData], graph: ImportGraph) -> list[Finding]:
    """门面再导出的公开名须有包外生产消费者"""
    findings: list[Finding] = []
    for file in files:
        if (
            file.parse_error
            or not file.is_init
            or is_subrepo(file)
            or file.rel.startswith(DEVTOOLS_PREFIX)
        ):
            continue
        consumed = _outside_consumed_names(file, graph)
        for name, line in _public_exports(file):
            if name in consumed:
                continue
            findings.append(
                _f(
                    file,
                    line,
                    f"门面再导出 `{name}` 包外无生产消费者，改自用或删除",
                    hard=False,
                )
            )
    return findings


def lazy_targets(file: FileData) -> list[tuple[str, str, int]]:
    """`_SYMBOL_MODULES` 表里符号名、目标模块与行号"""
    entries: list[tuple[str, str, int]] = []
    for node in file.tree.body:
        if isinstance(node, ast.Assign):
            targets, value = node.targets, node.value
        elif isinstance(node, ast.AnnAssign):
            targets, value = [node.target], node.value
        else:
            continue
        if not isinstance(value, ast.Dict):
            continue
        if not any(
            isinstance(target, ast.Name) and target.id == "_SYMBOL_MODULES"
            for target in targets
        ):
            continue
        for key, val in zip(value.keys, value.values, strict=True):
            name = _string_literal(key)
            target = _string_literal(val)
            if name is not None and target is not None and key is not None:
                entries.append((name, target, key.lineno))
    return entries


def _string_literal(node: ast.expr | None) -> str | None:
    """字面量字符串取值，其余回 None"""
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def is_subrepo(file: FileData) -> bool:
    """挂载子仓不参与本体门面私有名检查"""
    return file.rel.startswith("finshin/") or is_subrepo_name(file.module)


def is_subrepo_name(module: str) -> bool:
    """接口包与适配器子仓的模块名形状"""
    return module.startswith(("finshin.", "finshin_"))


def _private_binding(node: ast.ImportFrom, alias: ast.alias) -> str:
    """自用导入在本文件的绑定名，代发与裸导入不归本条"""
    if alias.asname and alias.asname.startswith("_"):
        return alias.asname
    if node.module is None and not alias.asname and alias.name.startswith("_"):
        return alias.name
    return ""


def _referenced_names(tree: ast.Module) -> set[str]:
    """本文件引用到的名字，含字符串注解里的前向引用"""
    used = {
        node.id
        for node in ast.walk(tree)
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load)
    }
    for text in _annotation_strings(tree):
        used.update(_IDENTIFIER.findall(text))
    return used


def _annotation_strings(tree: ast.Module) -> list[str]:
    """函数返回、形参与变量注解里的字符串字面量"""
    texts: list[str] = []
    for node in ast.walk(tree):
        annotations: list[ast.expr | None] = []
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            annotations = [node.returns]
        elif isinstance(node, ast.arg):
            annotations = [node.annotation]
        elif isinstance(node, ast.AnnAssign):
            annotations = [node.annotation]
        texts.extend(
            annotation.value
            for annotation in annotations
            if isinstance(annotation, ast.Constant)
            and isinstance(annotation.value, str)
        )
    return texts


def outside_production_consumers(
    graph: ImportGraph, target: str, package: str
) -> list[str]:
    """包外生产消费者模块名，同包与工具侧直连不计

    - devtools 消费方不计入 src 符号的转正，但 devtools 自家树互用是真消费者
    """
    target_devtools = target in graph.devtools_modules
    result: list[str] = []
    for module in graph.consumers.get(target, {}):
        if module == target or module == package:
            continue
        if module.rpartition(".")[0] == package:
            continue
        if package and module.startswith(f"{package}."):
            continue
        if module in graph.devtools_modules and not target_devtools:
            continue
        result.append(module)
    return result


def _outside_consumed_names(file: FileData, graph: ImportGraph) -> set[str]:
    """包外生产代码经本门面取到的符号名，工具侧不计"""
    names: set[str] = set()
    for module in outside_production_consumers(graph, file.module, file.package):
        names |= graph.consumers[file.module][module]
    return names


def _public_exports(file: FileData) -> list[tuple[str, int]]:
    """门面显式代发的公开名与惰性表键，按先见行号去重"""
    exports: dict[str, int] = {}
    for node in ast.walk(file.tree):
        if not isinstance(node, ast.ImportFrom) or not node.level or not node.module:
            continue
        for alias in node.names:
            if alias.asname == alias.name:
                exports.setdefault(alias.name, alias.lineno)
    for name, _target, line in lazy_targets(file):
        exports.setdefault(name, line)
    return sorted(exports.items(), key=lambda item: item[1])
