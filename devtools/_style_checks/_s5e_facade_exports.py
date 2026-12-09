"""门面出口检查

- `_` 前缀模块被包外直接导入提示转正
- 惰性门面表不得把符号指向公开模块，消费方直连该模块
- 包外不得经门面取用同包公开子模块代发的符号
- 门面从相对模块导入符号必须显式标注代发或自用
- 门面自用导入须在本文件内被引用，含字符串注解里的前向引用
- 包外生产代码不得经门面取用私有符号
"""

from __future__ import annotations

import ast
import re
from functools import partial
from typing import TYPE_CHECKING

from ._common import Finding, ImportGraph
from ._shared import finding

if TYPE_CHECKING:
    from ._common import FileData

_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

_f = partial(finding, "命名与门面导出")


def check(files: list[FileData], graph: ImportGraph) -> list[Finding]:
    """扫描包门面的出口形状"""
    findings: list[Finding] = []
    findings.extend(_check_module_prefix(files, graph))
    findings.extend(_check_lazy_targets(files))
    findings.extend(_check_public_forwarding(files, graph))
    findings.extend(_explicit_facade_import_findings(files))
    findings.extend(_unused_private_import_findings(files))
    findings.extend(_private_facade_import_findings(files))
    return findings


def _outside_consumers(graph: ImportGraph, target: str) -> set[str]:
    """包外消费者集合"""
    return set(_outside_production_consumers(graph, target, target.rpartition(".")[0]))


def _is_ancestor_package(module: str, package: str) -> bool:
    """子包模块使用父包内部模块属包内互用"""
    return bool(package) and module.startswith(f"{package}.")


def _check_module_prefix(files: list[FileData], graph: ImportGraph) -> list[Finding]:
    """子模块文件名的内外前缀规则"""
    findings: list[Finding] = []
    for file in files:
        if file.is_init or not file.module:
            continue
        if file.stem.startswith("_"):
            outside = _outside_consumers(graph, file.module)
            if outside:
                joined = ", ".join(sorted(outside)[:3])
                findings.append(
                    _f(
                        file,
                        1,
                        f"内部模块 `{file.rel}` 被包外直接导入（{joined}），应转正去前缀",
                        hard=True,
                    ),
                )
    return findings


def _check_lazy_targets(files: list[FileData]) -> list[Finding]:
    """惰性门面表指向的模块须为私有模块"""
    findings: list[Finding] = []
    for file in files:
        if file.parse_error or not file.is_init:
            continue
        for name, target, line in _lazy_targets(file):
            leaf = target.rpartition(".")[2]
            if leaf and not leaf.startswith("_"):
                findings.append(
                    _f(
                        file,
                        line,
                        f"惰性门面把 `{name}` 指向公开模块 `{target}`，"
                        "消费方应直连该模块",
                        hard=True,
                    ),
                )
    return findings


def _check_public_forwarding(
    files: list[FileData], graph: ImportGraph
) -> list[Finding]:
    """包外经门面取用公开子模块符号报硬性"""
    findings: list[Finding] = []
    for file in files:
        if file.parse_error or not file.is_init:
            continue
        forwarded = _public_forwarders(file)
        for consumer, symbols in sorted(graph.consumers.get(file.module, {}).items()):
            if consumer == file.module or _is_ancestor_package(consumer, file.package):
                continue
            for name, (source, line) in sorted(forwarded.items()):
                if name in symbols:
                    findings.append(
                        _f(
                            file,
                            line,
                            f"门面代发公开子模块符号 `{name}`（{consumer} 经本模块取用），"
                            f"消费方应直连 `{source}`",
                            hard=True,
                        )
                    )
    return findings


def _public_forwarders(file: FileData) -> dict[str, tuple[str, int]]:
    """门面从同包公开子模块导入的别名到来源与行号"""
    forwarded: dict[str, tuple[str, int]] = {}
    for node in file.tree.body:
        if not isinstance(node, ast.ImportFrom):
            continue
        source = _from_module(file, node)
        if source.rpartition(".")[0] != file.package:
            continue
        if source.rpartition(".")[2].startswith("_"):
            continue
        for alias in node.names:
            if alias.name != "*":
                forwarded.setdefault(alias.asname or alias.name, (source, node.lineno))
    return forwarded


def _from_module(file: FileData, node: ast.ImportFrom) -> str:
    """把门面里的相对导入折算成点分模块名"""
    if not node.level:
        return node.module or ""
    parts = file.package.split(".") if file.package else []
    up = node.level - 1
    if up > len(parts):
        return ""
    base = ".".join(parts[: len(parts) - up]) if up else file.package
    return f"{base}.{node.module}" if node.module else base


def _explicit_facade_import_findings(files: list[FileData]) -> list[Finding]:
    """门面从相对模块导入符号时必须显式标注用途"""
    findings: list[Finding] = []
    for file in files:
        if file.parse_error or not file.is_init:
            continue
        for node in ast.walk(file.tree):
            if (
                not isinstance(node, ast.ImportFrom)
                or not node.level
                or not node.module
            ):
                continue
            for alias in node.names:
                if alias.asname in {alias.name, f"_{alias.name}"}:
                    continue
                findings.append(
                    _f(
                        file,
                        alias.lineno,
                        f"门面导入 `{alias.name}` 必须写 `{alias.name} as {alias.name}` "
                        f"或 `{alias.name} as _{alias.name}`",
                        hard=True,
                    )
                )
    return findings


def _private_facade_import_findings(files: list[FileData]) -> list[Finding]:
    """包外生产代码不得经门面取用私有符号"""
    findings: list[Finding] = []
    facades = {file.module for file in files if file.is_init and file.module}
    for file in files:
        if file.parse_error or _is_subrepo(file):
            continue
        for node in ast.walk(file.tree):
            if not isinstance(node, ast.ImportFrom):
                continue
            target = _from_module(file, node)
            if target not in facades or _is_subrepo_name(target):
                continue
            if file.package == target:
                continue
            for alias in node.names:
                if not alias.name.startswith("_"):
                    continue
                findings.append(
                    _f(
                        file,
                        alias.lineno,
                        f"包外不得经门面 `{target}` 取用私有符号 `{alias.name}`",
                        hard=True,
                    )
                )
    return findings


def _unused_private_import_findings(files: list[FileData]) -> list[Finding]:
    """门面自用导入须在本文件内被引用"""
    findings: list[Finding] = []
    for file in files:
        if file.parse_error or not file.is_init or _is_subrepo(file):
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


def _lazy_targets(file: FileData) -> list[tuple[str, str, int]]:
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


def _is_subrepo(file: FileData) -> bool:
    """挂载子仓不参与本体门面私有名检查"""
    return file.rel.startswith("finshin/") or _is_subrepo_name(file.module)


def _is_subrepo_name(module: str) -> bool:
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


def _outside_production_consumers(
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
