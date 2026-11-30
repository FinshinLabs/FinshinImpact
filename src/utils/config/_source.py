"""按来源保存

- 按左侧大类取表单段、算差异与合并磁盘现值
- 保存或复验请求携带本来源当前值和已通过的检测记录
"""

from copy import deepcopy
from dataclasses import dataclass, field

from finshin_sdk.domain.config import ConfigRef

from ._differ import changed_items, compare_configs
from ._models import AppConfigData, AppSchema


@dataclass(frozen=True, slots=True)
class ProbeRecord:
    """来源检测通过记录"""

    reuse_key: object
    resolved_proxy: str | None = None


@dataclass(frozen=True, slots=True)
class SourceSaveRequest:
    """单类保存或复验请求"""

    source: str
    candidate: AppConfigData
    write: bool
    changed: frozenset[ConfigRef] = field(default_factory=frozenset)
    probes: dict[str, ProbeRecord] = field(default_factory=dict)


def changed_sources(
    schema: AppSchema, disk: AppConfigData, values: AppConfigData
) -> list[str]:
    """列出表单现值与磁盘现值不同的来源"""
    changed = changed_items(schema, disk, values)
    return [
        source
        for source in dict.fromkeys(tab.source for tab in schema)
        if any(
            tab.source == source and tab.ref_of(field) in changed
            for tab in schema
            for field in tab.fields
        )
    ]


def changed_sections(
    schema: AppSchema, disk: AppConfigData, values: AppConfigData
) -> list[str]:
    """列出表单现值与磁盘现值不同的页签段"""
    changes, _ = compare_configs(schema, disk, values)
    return list(
        dict.fromkeys(tab.full_section for tab in schema if tab.full_section in changes)
    )


def _source_tabs(schema: AppSchema, source: str) -> AppSchema:
    """取本来源的页签"""
    return [tab for tab in schema if tab.source == source]


def _source_form_values(
    schema: AppSchema, source: str, values: AppConfigData
) -> AppConfigData:
    """只取本来源声明过的段与字段"""
    return {
        tab.full_section: {
            field.key: deepcopy((values.get(tab.full_section) or {})[field.key])
            for field in tab.fields
            if field.key in (values.get(tab.full_section) or {})
        }
        for tab in _source_tabs(schema, source)
    }


def merge_source_config(
    schema: AppSchema,
    disk: AppConfigData,
    source: str,
    values: AppConfigData,
) -> AppConfigData:
    """以磁盘现值为底替换本来源的段"""
    merged = deepcopy(disk)
    merged.update(_source_form_values(schema, source, values))
    return merged
