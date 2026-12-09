"""配置来源装配

- 定义来源类型、来源清单与装配结果
- 按来源顺序拼来源表，段名带来源前缀
- 交出各段的默认值与说明子表
"""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from enum import StrEnum
from pathlib import Path

from finshin_sdk.contracts import ConnectionPlanSpec, FieldSpec, SectionSpec

from ..logger import get_logger
from ._models import AppConfigData, NotesBySection, dotted_section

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
    plan_specs: tuple[ConnectionPlanSpec, ...] = ()
    template_root: Path | None = None


@dataclass(frozen=True, slots=True)
class SectionTable:
    """装配交出的来源表

    - 每行一只来源，交出顺序即面板页签顺序
    """

    entries: tuple[SourceEntry, ...]

    def plan_specs_for(self, source: str) -> tuple[ConnectionPlanSpec, ...]:
        """按来源身份码取那份来源的探测计划

        - 找不到回空元组
        """
        for entry in self.entries:
            if source_identity(entry.kind, entry.code) == source:
                return entry.plan_specs
        return ()

    def template_root_for(self, source: str) -> Path | None:
        """按来源身份码取那份来源的模板根

        - 找不到回 None
        """
        for entry in self.entries:
            if source_identity(entry.kind, entry.code) == source:
                return entry.template_root
        return None

    def defaults(self) -> AppConfigData:
        """交出默认值

        - 文件型项不落配置值
        """
        return {
            dotted_section(source_identity(entry.kind, entry.code), spec.section): {
                fld.key: fld.default for fld in spec.fields if not fld.template
            }
            for entry in self.entries
            for spec in entry.sections
        }

    def notes(self) -> NotesBySection:
        """交出说明子表

        - 文件型项不进说明子表
        """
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

    - 同一身份码被两份认领时采纳先交的那份，后交的一份记录错误日志
    - 同一来源同一段里键重复时采纳先出现的一项，后出现的记录错误日志
    """
    entries: list[SourceEntry] = []
    claims: dict[str, str] = {}
    for entry in sources:
        source = source_identity(entry.kind, entry.code)
        names = "、".join(str(sec.section) for sec in entry.sections)
        if source in claims:
            _logger.error(
                f"配置来源 {source} 被两份认领，"
                f"先交的 {claims[source]} 进配置，这份的 {names} 不进"
            )
            continue
        claims[source] = names
        entries.append(
            replace(
                entry,
                sections=tuple(_unique_fields(source, sec) for sec in entry.sections),
            )
        )
    return SectionTable(tuple(entries))


def use_plan(plan: SectionTable) -> None:
    """来源表留存"""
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


def _unique_fields(source: str, spec: SectionSpec) -> SectionSpec:
    """段内重键去重

    - 后出现的那项记录错误日志
    """
    kept: list[FieldSpec] = []
    seen: set[str] = set()
    for candidate in spec.fields:
        if candidate.key in seen:
            _logger.error(
                f"配置来源 {source} 的段 {spec.section} 里键 {candidate.key} 重复，"
                "后出现的这一项不进配置"
            )
            continue
        seen.add(candidate.key)
        kept.append(candidate)
    if len(kept) == len(spec.fields):
        return spec
    return replace(spec, fields=tuple(kept))
