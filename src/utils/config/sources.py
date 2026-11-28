"""配置来源装配

- 定义来源类型、来源清单与装配结果
- 按来源顺序拼来源表，段名带来源前缀
- 交出各段的默认值与说明子表
"""

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from enum import StrEnum
from pathlib import Path

from finshin_sdk.contracts import FieldSpec, ProbeSpec, SectionSpec

from ..logger import get_logger
from .models import AppConfigData, NotesBySection, dotted_section

_logger = get_logger("Config")


class SourceKind(StrEnum):
    """配置段的来源类型

    - 定义段名前缀首段的词表
    """

    ADAPTER = "adapter"
    PLUGIN = "plugin"


@dataclass(frozen=True, slots=True)
class SourceEntry:
    """一份来源交出的配置段

    - 身份码为平台码或插件名
    - 标题随声明交出，定面板左列那一行
    - 交出顺序即面板页签顺序
    - 探测计划与文件模板根随声明带进本体
    """

    kind: SourceKind
    code: str
    title: str
    sections: tuple[SectionSpec, ...]
    probes: tuple[ProbeSpec, ...] = ()
    template_root: Path | None = None


@dataclass(frozen=True, slots=True)
class SectionTable:
    """装配交出的来源表

    - 每行一只来源，交出顺序即面板页签顺序
    - 探测计划与模板根按来源身份串索引
    """

    entries: tuple[SourceEntry, ...]
    probes: dict[str, tuple[ProbeSpec, ...]] = field(default_factory=dict)
    template_roots: dict[str, Path | None] = field(default_factory=dict)

    def defaults(self) -> AppConfigData:
        """逐来源交出各段的默认值，文件型项不落配置值"""
        return {
            dotted_section(source_identity(entry.kind, entry.code), spec.section): {
                fld.key: fld.default for fld in spec.fields if not fld.template
            }
            for entry in self.entries
            for spec in entry.sections
        }

    def notes(self) -> NotesBySection:
        """按交出模板算各段的说明子表，文件型项不进说明子表"""
        return {
            dotted_section(source_identity(entry.kind, entry.code), spec.section): {
                fld.key: fld.desc
                for fld in spec.fields
                if fld.desc and not fld.template
            }
            for entry in self.entries
            for spec in entry.sections
        }


_PLAN: SectionTable | None = None  # 最近一次装配的来源表


def assemble(sources: Sequence[SourceEntry]) -> SectionTable:
    """按来源顺序拼来源表

    - 同一身份码被两份认领时采纳先交的那份，后交的一份当场点名
    - 同一来源同一段里键重复时采纳先出现的一项，后出现的当场点名
    """
    entries: list[SourceEntry] = []
    probes: dict[str, tuple[ProbeSpec, ...]] = {}
    roots: dict[str, Path | None] = {}
    owners: dict[str, str] = {}
    for source in sources:
        identity = source_identity(source.kind, source.code)
        names = "、".join(str(sec.section) for sec in source.sections)
        if identity in owners:
            _logger.error(
                f"配置来源 {identity} 被两份认领，"
                f"先交的 {owners[identity]} 进配置，这份的 {names} 不进"
            )
            continue
        owners[identity] = names
        probes[identity] = source.probes
        roots[identity] = source.template_root
        entries.append(
            replace(
                source,
                sections=tuple(
                    _unique_fields(identity, sec) for sec in source.sections
                ),
            )
        )
    return SectionTable(tuple(entries), probes, roots)


def use_plan(plan: SectionTable) -> None:
    """来源表留存

    - 取值、渲染与写回都从这里取这份表
    """
    global _PLAN
    _PLAN = plan


def current_plan() -> SectionTable | None:
    """最近装配的来源表

    - 还没装配即无值
    """
    return _PLAN


def source_identity(kind: SourceKind, code: str) -> str:
    """来源身份码

    - 来源类型与身份码拼成点分串
    """
    return dotted_section(str(kind), code)


def _unique_fields(identity: str, spec: SectionSpec) -> SectionSpec:
    """段内重键去重

    - 后出现的那项点名拒收
    """
    kept: list[FieldSpec] = []
    seen: set[str] = set()
    for candidate in spec.fields:
        if candidate.key in seen:
            _logger.error(
                f"配置来源 {identity} 的段 {spec.section} 里键 {candidate.key} 重复，"
                "后出现的这一项不进配置"
            )
            continue
        seen.add(candidate.key)
        kept.append(candidate)
    if len(kept) == len(spec.fields):
        return spec
    return replace(spec, fields=tuple(kept))
