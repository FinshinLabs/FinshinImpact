"""编码规范扫描器

- 按 docs/coding-style-details.md 条文静态检查代码与入库 md，分节与归属见 docs/style-checker.md
- 输出违规清单供人工核实，不自动修改任何文件
- 硬性=[H] 规则明确可判
- 待核=[?] 启发式提示需人工确认
- 已审过的待核登记在 devtools/style_waivers.toml，条目失效即转硬性报出
- 用法 `python devtools/check_coding_style.py [目录...] [--section 分节] [--scope 归属] [--hard-only]`
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from _style_checks import (  # noqa: E402
    SECTION_SCOPES,
    SECTIONS,
    Finding,
    ImportGraph,
    SectionScope,
    Waiver,
    apply_waivers,
    load_files,
    load_waivers,
    run_checks,
)
from scan_targets import source_targets  # noqa: E402

_WAIVER_FILE = _HERE / "style_waivers.toml"

# 命令行归属键到分节归属的映射
_SCOPE_CHOICES: dict[str, SectionScope] = {
    "general": SectionScope.GENERAL,
    "mixed": SectionScope.MIXED,
    "project": SectionScope.PROJECT,
}


def _run(
    targets: list[Path], sections: list[str], hard_only: bool
) -> tuple[list[Finding], int]:
    """装载文件、执行检查并按豁免清单过滤"""
    files = load_files(_ROOT, targets)

    # 导入图须含被检文件与全量源码树，扫子目录或非 src 目录时才能查全跨模块消费方
    by_rel = {f.rel: f for f in files}
    for f in load_files(_ROOT, [_ROOT / part for part in source_targets(_ROOT)]):
        by_rel.setdefault(f.rel, f)
    graph = ImportGraph(list(by_rel.values()))
    findings = run_checks(files, graph)
    return _filter_findings(
        findings,
        load_waivers(_WAIVER_FILE),
        sections,
        hard_only=hard_only,
        loaded={f.rel for f in files},
    )


def _filter_findings(
    findings: list[Finding],
    waivers: tuple[Waiver, ...],
    sections: list[str],
    *,
    hard_only: bool,
    loaded: set[str],
) -> tuple[list[Finding], int]:
    """按分节过滤、匹配豁免、判失效并按节序排列"""
    findings = [f for f in findings if f.section in sections]

    # 豁免只罩待核，须拿全量算命中，先滤硬性会把在用的条目全判失效
    kept, dead = apply_waivers(findings, waivers)
    waived = len(findings) - len(kept)
    if hard_only:
        kept = [f for f in kept if f.hard]

    # 只在扫到清单覆盖面时才判失效，局部扫描的没命中不作数
    dead = _judged_dead(dead, sections, loaded)
    entries = kept + [_dead_finding(waiver) for waiver in dead]
    ordered = sorted(entries, key=lambda f: (SECTIONS.index(f.section), f.rel, f.line))
    return ordered, waived


def _dead_finding(waiver: Waiver) -> Finding:
    """失效豁免按硬性条目报出，逼着改完代码回来删清单"""
    return Finding(
        waiver.section,
        waiver.path,
        0,
        f"失效豁免：清单仍留着但已不再命中，确认后删掉这条（{waiver.reason}）",
        True,
    )


def _judged_dead(
    dead: tuple[Waiver, ...], sections: list[str], loaded: set[str]
) -> tuple[Waiver, ...]:
    """哪些没命中的豁免算真失效

    - 只扫单个分节时其余分节的条目不作数
    - 本轮没装载的路径不作数，只扫本体时指向子仓的条目本来命中不了
    """
    if len(sections) != len(SECTIONS):
        return ()
    return tuple(
        waiver for waiver in dead if any(waiver.matches_path(rel) for rel in loaded)
    )


def _render(findings: list[Finding], sections: list[str]) -> str:
    """按选中分节分组渲染输出"""
    lines: list[str] = []
    for section in sections:
        bucket = [f for f in findings if f.section == section]
        lines.append(f"━━ {section} ━━ {len(bucket)} 条")
        if not bucket:
            lines.append("  （无违规）")
            continue
        current_rel = ""
        for f in bucket:
            if f.rel != current_rel:
                current_rel = f.rel
                lines.append(f"  {f.rel}")
            tag = "H" if f.hard else "?"
            lines.append(f"    :{f.line:<4} [{tag}] {f.message}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """命令行入口"""
    parser = argparse.ArgumentParser(
        description="按 docs/coding-style-details.md 扫描编码规范违规"
    )
    parser.add_argument(
        "targets", nargs="*", default=None, help="扫描目录或文件，默认 src"
    )
    parser.add_argument(
        "--section",
        action="append",
        default=None,
        choices=list(SECTIONS),
        help="只输出指定分节，可多次",
    )
    parser.add_argument(
        "--scope",
        choices=list(_SCOPE_CHOICES),
        help="只跑一类归属：general 通用规范、mixed 混合、project 本项目契约",
    )
    parser.add_argument("--hard-only", action="store_true", help="只输出硬性违规")
    args = parser.parse_args(argv)

    raw = args.targets or ["src"]
    targets: list[Path] = []
    for item in raw:
        path = Path(item)
        if not path.is_absolute():
            path = _ROOT / path
        if not path.exists():
            print(f"路径不存在：{path}", file=sys.stderr)
            return 2
        targets.append(path)

    sections = args.section or list(SECTIONS)
    if args.scope:
        scope = _SCOPE_CHOICES[args.scope]
        sections = [s for s in sections if SECTION_SCOPES[s] == scope]
        print(f"归属：{scope}，{len(sections)} 个分节")
    findings, waived = _run(targets, sections, args.hard_only)
    print(_render(findings, sections))
    hard = sum(1 for f in findings if f.hard)
    print(
        f"合计 {len(findings)} 条（硬性 {hard}，待核 {len(findings) - hard}），扫描 {len(targets)} 个目标"
    )
    if waived:
        print(f"已豁免 {waived} 条，理由见 devtools/style_waivers.toml")
    return 0


if __name__ == "__main__":
    sys.exit(main())
