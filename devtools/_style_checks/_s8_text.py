"""日志与文案分节检查

- GUI 可见文案收敛进 skin/messages/，ui 下 f-string 裸写业务话术提示
- Bot 对话话术按归属收敛：跨插件命令话术进 `_shared`，插件私有话术进各自插件，插件内长中文提示裸写提示
- 运行日志不收敛：logger/print 调用内中文不报
- 日志器禁用长级别名，面板列宽只容五字符
- 日志消息串禁 `%s` 占位传参，要求就地拼好
- theme 令牌文件禁持有话术字面量
- CHANGELOG 载体的三类判据拆在 `_s8b_changelog`，由登记表按载体分拨
"""

from __future__ import annotations

import ast
import re
from functools import partial
from typing import TYPE_CHECKING

from ._common import Finding, has_cjk
from ._shared import docstring_holders, docstring_node, finding

if TYPE_CHECKING:
    from ._common import FileData

# 运行日志豁免：标准 logging 级别 + 双规日志器的面板发送方法
_GUI_LOG_CALLS: frozenset[str] = frozenset(
    {
        "info",
        "warning",
        "error",
        "debug",
        "exception",
        "critical",
        "log",
        "print",
        "send_error",
    }
)
_MIN_BUSINESS_LEN = 6

# 长级别名禁用：格式器列宽 %(levelname)-5s 按五字符定死，顶宽就歪一整列
_BANNED_LEVELS: frozenset[str] = frozenset({"warning", "warn", "critical", "fatal"})

# 日志器对象名尾缀，避开 QMessageBox.warning 这类同名控件方法
_LOGGER_SUFFIXES: tuple[str, ...] = ("logger", "log")

# 旧式惰性占位：%(名)s 与 %s/%d/%f/%r 一类，出现即说明消息串没就地拼好
_LAZY_PLACEHOLDER = re.compile(r"%\(|%[-+ #0]*\d*(?:\.\d+)?[sdifgr]")

_f = partial(finding, "日志与文案")


def check(files: list[FileData]) -> list[Finding]:
    """扫描日志与文案违规"""
    findings: list[Finding] = []
    for file in files:
        if file.parse_error:
            continue
        findings.extend(_check_log_levels(file))
        findings.extend(_check_lazy_log_args(file))
        if file.module.startswith("ui"):
            findings.extend(_check_gui_text(file))
        if file.module.startswith("finshin_bundled_") and not _is_message_module(file):
            findings.extend(_check_bot_text(file))
        if file.module.startswith("skin.theme"):
            findings.extend(_check_theme_tokens(file))
    return findings


def _is_message_module(file: FileData) -> bool:
    """定义 XxxMessage 类的文件即文案模块"""
    return any(
        isinstance(node, ast.ClassDef) and node.name.endswith("Message")
        for node in file.tree.body
    )


def _log_call(node: ast.Call) -> tuple[str, bool, bool] | None:
    """日志调用识别，交出调用名、是否属性调用、属主是否日志器"""
    func = node.func
    if isinstance(func, ast.Name):
        return func.id, False, False
    if isinstance(func, ast.Attribute):
        owner = func.value
        owner_name = getattr(owner, "id", "") or getattr(owner, "attr", "")
        return func.attr, True, owner_name.lower().endswith(_LOGGER_SUFFIXES)
    return None


def _check_log_levels(file: FileData) -> list[Finding]:
    """日志器上的禁用级别调用"""
    findings: list[Finding] = []
    for node in ast.walk(file.tree):
        if not isinstance(node, ast.Call):
            continue
        hit = _log_call(node)
        if hit is None:
            continue
        name, is_attr, logger_owned = hit
        if not (is_attr and logger_owned and name in _BANNED_LEVELS):
            continue
        findings.append(
            _f(
                file,
                node.lineno,
                f"日志器调用禁用级别 `{name}`，面板列宽只容五字符，改用 info 或 debug",
                hard=True,
            )
        )
    return findings


def _lazy_log_message(node: ast.Call, attr_ok: bool, owner_ok: bool) -> str | None:
    """判断是否日志器调用，并交出带占位的首参文案"""
    if not (attr_ok and owner_ok):
        return None
    if len(node.args) < 2 or not isinstance(node.args[0], ast.Constant):
        return None
    text = node.args[0].value
    if not isinstance(text, str) or not _LAZY_PLACEHOLDER.search(text):
        return None
    return text


def _check_lazy_log_args(file: FileData) -> list[Finding]:
    """日志消息串用占位符往后传参"""
    findings: list[Finding] = []
    for node in ast.walk(file.tree):
        if not isinstance(node, ast.Call):
            continue
        hit = _log_call(node)
        if hit is None:
            continue
        name, is_attr, logger_owned = hit
        message = _lazy_log_message(
            node, is_attr and name in _GUI_LOG_CALLS, logger_owned
        )
        if message is None:
            continue
        shown = f"日志消息串 `{message[:30]}…` 留占位往后传参，改就地 f-string 拼好"
        findings.append(_f(file, node.lineno, shown, hard=True))
    return findings


def _log_call_lines(file: FileData) -> set[int]:
    """logger/print 调用覆盖的行号区间"""
    ranges: list[tuple[int, int]] = []
    for node in ast.walk(file.tree):
        if not isinstance(node, ast.Call):
            continue
        hit = _log_call(node)
        if hit is not None and hit[0] in _GUI_LOG_CALLS:
            ranges.append((node.lineno, node.end_lineno or node.lineno))
    covered: set[int] = set()
    for start, end in ranges:
        covered |= set(range(start, end + 1))
    return covered


def _string_nodes(file: FileData) -> list[tuple[ast.Constant, str]]:
    """文件中全部字符串字面量节点及其文本"""
    results: list[tuple[ast.Constant, str]] = []
    for n in ast.walk(file.tree):
        if isinstance(n, ast.Constant) and isinstance(n.value, str):
            results.append((n, n.value))
    return results


def _check_gui_text(file: FileData) -> list[Finding]:
    """GUI 裸写业务话术检查"""
    log_lines = _log_call_lines(file)
    doc_lines = _docstring_lines(file)
    findings: list[Finding] = []
    for node, text in _string_nodes(file):
        if node.lineno in log_lines or node.lineno in doc_lines:
            continue
        if not has_cjk(text) or len(text) < _MIN_BUSINESS_LEN:
            continue
        if _in_fstring(file, node):
            findings.append(
                _f(
                    file,
                    node.lineno,
                    f"GUI 内 f-string 裸写业务话术：`{text[:30]}…`，应收敛进 skin/messages/",
                    hard=False,
                ),
            )
        else:
            findings.append(
                _f(
                    file,
                    node.lineno,
                    f"GUI 内裸写业务话术：`{text[:30]}…`，应收敛进 skin/messages/",
                    hard=False,
                ),
            )
    return findings


def _check_bot_text(file: FileData) -> list[Finding]:
    """插件裸写对话话术检查"""
    log_lines = _log_call_lines(file)
    doc_lines = _docstring_lines(file)
    findings: list[Finding] = []
    for node, text in _string_nodes(file):
        if node.lineno in log_lines or node.lineno in doc_lines:
            continue
        if not has_cjk(text) or len(text) < 10:
            continue
        if "？" in text or "！" in text or "。" in text:
            findings.append(
                _f(
                    file,
                    node.lineno,
                    f"插件内裸写对话话术：`{text[:30]}…`，应收敛进对应插件的文案模块",
                    hard=False,
                ),
            )
    return findings


def _check_theme_tokens(file: FileData) -> list[Finding]:
    """_theme 令牌只代理引用，不持有话术字面量"""
    doc_lines = _docstring_lines(file)
    findings: list[Finding] = []
    for node, text in _string_nodes(file):
        if node.lineno in doc_lines:
            continue
        if has_cjk(text) and len(text) >= 4:
            findings.append(
                _f(
                    file,
                    node.lineno,
                    f"主题令牌文件持有话术字面量：`{text[:30]}…`",
                    hard=False,
                )
            )
    return findings


def _docstring_lines(file: FileData) -> set[int]:
    """全部 docstring 覆盖的行号"""
    covered: set[int] = set()
    for holder in docstring_holders(file.tree):
        node = docstring_node(holder)
        if node is None:
            continue
        covered |= set(range(node.lineno, (node.end_lineno or node.lineno) + 1))
    return covered


def _in_fstring(file: FileData, node: ast.Constant) -> bool:
    """f-string 归属判定"""
    for joined in (n for n in ast.walk(file.tree) if isinstance(n, ast.JoinedStr)):
        for child in ast.walk(joined):
            if child is node:
                return True
    return False
