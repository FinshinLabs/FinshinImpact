"""五项闸门执行器

- 目标由一次动态发现算出：本体三棵树加挂载子仓的源码与用例目录
- 子仓认装载根下声明文件里 package-dir 那项改名映射，新增挂载不必改这里
- 每步跑完立刻出一行读数，任一步红即非零退出
- pytest 每跑完一个用例文件报一行条数，长步另按时间报到
- 用法 `python devtools/gates.py [--only 步名]...`，缺省跑齐五步
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import gate_proc
from subrepos import subrepo_sources as _shared_sources
from subrepos import subrepo_tests as _subrepo_tests

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent

_MAIN_TARGETS = ("src", "packaging", "devtools")

_STEPS = ("ruff", "pyright", "imports", "style", "pytest")

_IS_WINDOWS = os.name == "nt"

# 虚拟环境的脚本目录名与可执行文件后缀，Windows 侧换 Scripts 加 exe
_VENV_SCRIPTS_DIR = "Scripts" if _IS_WINDOWS else "bin"
_EXE_SUFFIX = ".exe" if _IS_WINDOWS else ""

# lint-imports、扫描器与 pytest 三步按源码目录导入，须带这两个变量起
_DOC_ENV = {"PYTHONUTF8": "1", "PYTHONPATH": "src"}
_FAIL_TAIL_LINES = 30


@dataclass(frozen=True)
class _StepResult:
    """单步读数，含是否绿、一行数字、红时供截尾的原始输出"""

    ok: bool
    detail: str
    output: str


def _subrepo_sources(root: Path) -> tuple[str, ...]:
    """各发现到的子仓源码目录，没挂载时回空表"""
    return _shared_sources(root)


def _source_targets(root: Path) -> tuple[str, ...]:
    """源码类步的目标，本体三棵树加挂载子仓的源码目录"""
    return (*_MAIN_TARGETS, *_subrepo_sources(root))


def _pytest_targets(root: Path) -> tuple[str, ...]:
    """用例目标，本体用例树加各带用例目录的子仓"""
    return ("devtools/tests", *_subrepo_tests(root))


def _venv_tool(name: str) -> str:
    """虚拟环境里的工具路径，按平台补脚本目录与 exe 后缀"""
    return str(_ROOT / ".venv" / _VENV_SCRIPTS_DIR / f"{name}{_EXE_SUFFIX}")


def _match_int(pattern: str, text: str) -> str:
    """从输出抓一个数字读数，抓不到回问号"""
    hit = re.search(pattern, text)
    return hit.group(1) if hit else "?"


def _step_ruff() -> _StepResult:
    """格式与静态检查两步合一，都只检查不改写"""
    ruff = _venv_tool("ruff")
    targets = (*_source_targets(_ROOT), *_pytest_targets(_ROOT))
    code_fmt, text_fmt = gate_proc.run(
        [ruff, "format", "--check", *targets], _ROOT, label="ruff format"
    )
    code_chk, text_chk = gate_proc.run(
        [ruff, "check", *targets], _ROOT, label="ruff check"
    )
    combined = f"{text_fmt}\n{text_chk}".strip()
    fmt = _match_int(r"(\d+) files? would be reformatted", text_fmt) if code_fmt else 0
    chk = _match_int(r"Found (\d+) error", text_chk) if code_chk else 0
    ok = code_fmt == 0 and code_chk == 0
    return _StepResult(ok, f"format {fmt} / check {chk}", combined)


def _step_pyright() -> _StepResult:
    """类型检查，跑开发依赖随装的 pyright"""
    cmd = [
        _venv_tool("pyright"),
        "--pythonpath",
        _venv_tool("python"),
        "--project",
        "pyrightconfig.json",
        *_source_targets(_ROOT),
    ]
    code, text = gate_proc.run(cmd, _ROOT, label="pyright")
    errors = _match_int(r"(\d+) errors", text)
    return _StepResult(code == 0, f"errors {errors}", text)


def _step_imports() -> _StepResult:
    """分层契约检查"""
    code, text = gate_proc.run(
        [_venv_tool("lint-imports")], _ROOT, _DOC_ENV, label="imports"
    )
    broken = _match_int(r"(\d+) broken", text)
    return _StepResult(code == 0, f"broken {broken}", text)


def _step_style() -> _StepResult:
    """编码规范扫描器扫本体三棵树与挂载子仓的源码目录"""
    cmd = [
        _venv_tool("python"),
        "devtools/check_coding_style.py",
        *_source_targets(_ROOT),
    ]
    code, text = gate_proc.run(cmd, _ROOT, _DOC_ENV, label="style")
    hard = _match_int(r"硬性 (\d+)", text)
    soft = _match_int(r"待核 (\d+)", text)
    ok = code == 0 and hard == "0"
    return _StepResult(ok, f"硬性 {hard} / 待核 {soft}", text)


def _step_pytest() -> _StepResult:
    """用例全量跑，逐条输出使能按文件报数"""
    cmd = [_venv_tool("pytest"), *_pytest_targets(_ROOT), "-v"]
    receipts = gate_proc.FileReceipts()
    env = {**_DOC_ENV, "PYTHONUNBUFFERED": "1"}
    code, text = gate_proc.stream(cmd, _ROOT, env, on_line=receipts.feed)
    receipts.close()
    passed = _match_int(r"(\d+) passed", text)
    return _StepResult(code == 0, f"passed {passed}", text)


_STEP_FUNCS: dict[str, Callable[[], _StepResult]] = {
    "ruff": _step_ruff,
    "pyright": _step_pyright,
    "imports": _step_imports,
    "style": _step_style,
    "pytest": _step_pytest,
}


def _run_step(name: str) -> _StepResult:
    """按步名执行对应的一步"""
    return _STEP_FUNCS[name]()


def _emit(name: str, res: _StepResult, seconds: float) -> None:
    """一步跑完立刻打读数，红步追一段原始输出截尾"""
    verdict = "PASS" if res.ok else "FAIL"
    print(f"{name:<8} {verdict}  {res.detail}  用时 {seconds:.0f} 秒", flush=True)
    if not res.ok:
        for line in res.output.splitlines()[-_FAIL_TAIL_LINES:]:
            print(f"  | {line}", flush=True)


def main(
    argv: list[str] | None = None,
    *,
    dispatch: Callable[[str], _StepResult] | None = None,
) -> int:
    """选择要跑的步并按序执行，dispatch 是用例注入的替身口子"""
    parser = argparse.ArgumentParser(description="跑齐五项闸门，每步一行读数")
    parser.add_argument(
        "--only",
        action="append",
        choices=list(_STEPS),
        help=f"只跑指定步，可多次，候选 {'/'.join(_STEPS)}",
    )
    args = parser.parse_args(argv)
    runner = dispatch if dispatch is not None else _run_step
    chosen = args.only or list(_STEPS)
    failed = 0
    for index, name in enumerate(chosen, start=1):
        print(f"[{index}/{len(chosen)}] {name} 开始", flush=True)
        started = time.monotonic()
        result = runner(name)
        _emit(name, result, time.monotonic() - started)
        failed += 0 if result.ok else 1
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
