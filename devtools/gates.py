"""五项闸门执行器

- 目标由一次动态发现算出：本体三棵树加挂载子仓的源码与用例目录
- 子仓认装载根下声明文件里 package-dir 那项改名映射，新增挂载不必改这里
- 测试分组读 devtools/test_groups.toml 单一清单，默认 pytest 只跑 core 组
- 每步跑完立刻出一行读数，任一步红即非零退出
- pytest 每跑完一个用例文件报一行条数，长步另按时间报到
- 用法 `python devtools/gates.py [--only 步名]... [--group 组名] [--list] [--menu]`
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import time
import tomllib
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

import gate_proc
from scan_targets import source_targets
from source_tree import is_pruned
from subrepos import subrepo_tests as _subrepo_tests

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent

_STEPS = ("ruff", "pyright", "imports", "style", "pytest")
_GROUP_FILE = "devtools/test_groups.toml"

_IS_WINDOWS = os.name == "nt"

# 虚拟环境的脚本目录名与可执行文件后缀，Windows 侧换 Scripts 加 exe
_VENV_SCRIPTS_DIR = "Scripts" if _IS_WINDOWS else "bin"
_EXE_SUFFIX = ".exe" if _IS_WINDOWS else ""

# lint-imports、扫描器、pytest 与收集按源码目录导入，须带这两个变量起
_DOC_ENV = {"PYTHONUTF8": "1", "PYTHONPATH": "src"}
_FAIL_TAIL_LINES = 30


@dataclass(frozen=True)
class _StepResult:
    """单步读数，含是否绿、一行数字、红时供截尾的原始输出"""

    ok: bool
    detail: str
    output: str


@dataclass(frozen=True)
class _TestGroup:
    """一组用例的组名、显示标签与归属文件"""

    name: str
    label: str
    files: tuple[str, ...]


@dataclass(frozen=True)
class _TestGroups:
    """测试分组清单，含默认组名与按序排列的组别"""

    default: str
    groups: tuple[_TestGroup, ...]

    def named(self, name: str) -> _TestGroup | None:
        """按组名找组，找不到回 None"""
        return next((group for group in self.groups if group.name == name), None)


def _pytest_targets(root: Path) -> tuple[str, ...]:
    """用例目录目标，本体用例树加各带用例目录的子仓，供静态检查用"""
    return ("devtools/tests", *_subrepo_tests(root))


def _expand_pattern(root: Path, pattern: str) -> list[Path]:
    """展开清单里的一条路径、目录或通配，跳过剪枝目录"""
    if any(char in pattern for char in "*?["):
        hits = list(root.glob(pattern))
    else:
        path = root / pattern
        if not path.exists():
            raise FileNotFoundError(f"测试分组清单点名的路径不存在：{pattern}")
        hits = [path]
    files: list[Path] = []
    for hit in hits:
        if hit.is_dir():
            files.extend(hit.rglob("test_*.py"))
        elif hit.is_file():
            files.append(hit)
    return sorted(
        {
            path
            for path in files
            if path.is_file() and not is_pruned(path.relative_to(root).parts)
        }
    )


def load_test_groups(root: Path) -> _TestGroups:
    """读测试分组清单，文件按组序首次命中认领，每组只算一次"""
    manifest = tomllib.loads((root / _GROUP_FILE).read_text(encoding="utf-8"))
    order = [str(name) for name in manifest.get("order", ())]
    raw_groups = manifest.get("groups", {})
    if not order or set(order) != set(raw_groups):
        raise ValueError(f"测试分组清单 order 与 groups 对不上：{_GROUP_FILE}")
    claimed: set[str] = set()
    groups: list[_TestGroup] = []
    for name in order:
        raw = raw_groups[name]
        label = str(raw.get("label", name))
        patterns = [str(item) for item in raw.get("paths", ())]
        files: list[str] = []
        for pattern in patterns:
            for path in _expand_pattern(root, pattern):
                rel = path.relative_to(root).as_posix()
                if rel in claimed:
                    continue
                claimed.add(rel)
                files.append(rel)
        groups.append(_TestGroup(name, label, tuple(files)))
    default = str(manifest.get("default", ""))
    if not any(group.name == default for group in groups):
        raise ValueError(f"默认测试分组不在清单里：{default}")
    return _TestGroups(default, tuple(groups))


def _files_of(root: Path, groups: _TestGroups, name: str) -> tuple[str, ...]:
    """取指定组的文件清单，组名不存在当场报出候选"""
    group = groups.named(name)
    if group is None:
        choices = "/".join(item.name for item in groups.groups)
        raise ValueError(f"未知测试分组：{name}，候选 {choices}")
    return group.files


def _parse_node_counts(text: str) -> dict[str, int]:
    """按 pytest 收集输出逐节点统计每个文件的条数"""
    counts: dict[str, int] = {}
    for line in text.splitlines():
        path, sep, _ = line.strip().partition("::")
        if not sep or not path:
            continue
        key = Path(path).as_posix()
        counts[key] = counts.get(key, 0) + 1
    return counts


def _collect_counts(root: Path, files: Sequence[str]) -> dict[str, int] | None:
    """用 pytest 收集模式现数各文件条数，收集失败回 None"""
    unique = tuple(dict.fromkeys(files))
    if not unique:
        return {}
    cmd = [_venv_tool("pytest"), "--collect-only", "-q", *unique]
    env = {**_DOC_ENV, "PYTHONUNBUFFERED": "1"}
    code, text = gate_proc.run(cmd, root, env, label="pytest 收集")
    if code != 0:
        return None
    return _parse_node_counts(text)


def _group_lines(
    groups: _TestGroups, counts: dict[str, int] | None, *, with_numbers: bool
) -> list[str]:
    """组装测试分组清单的展示行，条数现数，失败以问号表示"""
    lines: list[str] = []
    for index, group in enumerate(groups.groups, start=1):
        if counts is None:
            total = "?"
        else:
            total = str(sum(counts.get(name, 0) for name in group.files))
        prefix = f"[{index}] " if with_numbers else ""
        mark = "  默认" if group.name == groups.default else ""
        lines.append(
            f"  {prefix}{group.label}（{group.name}）  "
            f"{len(group.files)} 文件 {total} 条{mark}"
        )
    return lines


def _show_groups(
    root: Path,
    groups: _TestGroups,
    collect: Callable[[Path, Sequence[str]], dict[str, int] | None],
    *,
    with_numbers: bool,
) -> None:
    """打出测试分组清单，标题带单一清单路径"""
    files = tuple(item for group in groups.groups for item in group.files)
    counts = collect(root, files)
    print(f"测试分组（清单 {_GROUP_FILE}）")
    for line in _group_lines(groups, counts, with_numbers=with_numbers):
        print(line)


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
    targets = (*source_targets(_ROOT), *_pytest_targets(_ROOT))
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
        *source_targets(_ROOT),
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
        *source_targets(_ROOT),
    ]
    code, text = gate_proc.run(cmd, _ROOT, _DOC_ENV, label="style")
    hard = _match_int(r"硬性 (\d+)", text)
    soft = _match_int(r"待核 (\d+)", text)
    ok = code == 0 and hard == "0"
    return _StepResult(ok, f"硬性 {hard} / 待核 {soft}", text)


def _step_pytest(
    targets: tuple[str, ...] | None = None, *, root: Path = _ROOT
) -> _StepResult:
    """用例按组跑，缺省跑清单默认组，逐条输出使能按文件报数"""
    if targets is None:
        groups = load_test_groups(root)
        targets = _files_of(root, groups, groups.default)
    cmd = [_venv_tool("pytest"), *targets, "-v"]
    receipts = gate_proc.FileReceipts()
    env = {**_DOC_ENV, "PYTHONUNBUFFERED": "1"}
    code, text = gate_proc.stream(cmd, root, env, on_line=receipts.feed)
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


def _run_step(
    name: str,
    *,
    root: Path = _ROOT,
    pytest_files: tuple[str, ...] | None = None,
) -> _StepResult:
    """按步名执行对应的一步，pytest 可带指定组的文件清单"""
    if name == "pytest" and pytest_files is not None:
        return _step_pytest(pytest_files, root=root)
    return _STEP_FUNCS[name]()


def _emit(name: str, res: _StepResult, seconds: float) -> None:
    """一步跑完立刻打读数，红步追一段原始输出截尾"""
    verdict = "PASS" if res.ok else "FAIL"
    print(f"{name:<8} {verdict}  {res.detail}  用时 {seconds:.0f} 秒", flush=True)
    if not res.ok:
        for line in res.output.splitlines()[-_FAIL_TAIL_LINES:]:
            print(f"  | {line}", flush=True)


def _menu(
    root: Path,
    groups: _TestGroups,
    collect: Callable[[Path, Sequence[str]], dict[str, int] | None],
    read_line: Callable[[str], str],
    dispatch: Callable[[str], _StepResult] | None,
) -> int:
    """打数字菜单选一组只跑 pytest"""
    _show_groups(root, groups, collect, with_numbers=True)
    answer = read_line("选择要跑的测试分组编号：").strip()
    if not answer:
        print("未选择，已取消")
        return 0
    try:
        number = int(answer)
    except ValueError:
        print(f"编号不对：{answer}")
        return 2
    if not 1 <= number <= len(groups.groups):
        print(f"编号不在范围内：{number}")
        return 2
    group = groups.groups[number - 1]
    print(f"[1/1] pytest 开始（{group.label}）", flush=True)
    started = time.monotonic()
    result = (
        dispatch("pytest")
        if dispatch is not None
        else _step_pytest(group.files, root=root)
    )
    _emit("pytest", result, time.monotonic() - started)
    return 0 if result.ok else 1


def main(
    argv: list[str] | None = None,
    *,
    dispatch: Callable[[str], _StepResult] | None = None,
    root: Path | None = None,
    collect: Callable[[Path, Sequence[str]], dict[str, int] | None] | None = None,
    read_line: Callable[[str], str] | None = None,
) -> int:
    """选择要跑的步并按序执行，dispatch、collect 与 read_line 是用例注入口子"""
    parser = argparse.ArgumentParser(description="跑齐五项闸门，每步一行读数")
    parser.add_argument(
        "--only",
        action="append",
        choices=list(_STEPS),
        help=f"只跑指定步，可多次，候选 {'/'.join(_STEPS)}",
    )
    parser.add_argument("--group", help="pytest 步改跑指定测试分组，见 --list")
    parser.add_argument("--list", action="store_true", help="列出测试分组与文件/条数")
    parser.add_argument("--menu", action="store_true", help="用数字菜单选测试分组跑")
    args = parser.parse_args(argv)
    work_root = _ROOT if root is None else root
    collector = collect or _collect_counts
    if args.list:
        _show_groups(
            work_root, load_test_groups(work_root), collector, with_numbers=False
        )
        return 0
    if args.menu:
        groups = load_test_groups(work_root)
        asker = input if read_line is None else read_line
        return _menu(work_root, groups, collector, asker, dispatch)
    groups = load_test_groups(work_root)
    pytest_files: tuple[str, ...] | None = None
    if args.group is not None:
        try:
            pytest_files = _files_of(work_root, groups, args.group)
        except ValueError as error:
            parser.error(str(error))
    runner = dispatch if dispatch is not None else _real_runner(work_root, pytest_files)
    chosen = args.only or list(_STEPS)
    failed = 0
    for index, name in enumerate(chosen, start=1):
        label = f"（{args.group}）" if args.group and name == "pytest" else ""
        print(f"[{index}/{len(chosen)}] {name}{label} 开始", flush=True)
        started = time.monotonic()
        result = runner(name)
        _emit(name, result, time.monotonic() - started)
        failed += 0 if result.ok else 1
    return 1 if failed else 0


def _real_runner(
    root: Path, pytest_files: tuple[str, ...] | None
) -> Callable[[str], _StepResult]:
    """真实步骤执行口子，把选中的 pytest 组传进 pytest 步"""

    def run(name: str) -> _StepResult:
        return _run_step(name, root=root, pytest_files=pytest_files)

    return run


if __name__ == "__main__":
    sys.exit(main())
