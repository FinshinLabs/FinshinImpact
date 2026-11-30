"""配置比对

- 新旧配置的逐项差异
"""

from finshin_sdk.domain.config import ConfigRef, ConfigValue

from ._models import AppConfigData, AppSchema, FieldSchema, TabSchema

_LType = list[tuple[str, ConfigValue, ConfigValue]]


def _value(tab: TabSchema, field: FieldSchema, data: AppConfigData) -> ConfigValue:
    """取本项现值，缺键按声明默认值"""
    return data.get(tab.full_section, {}).get(field.key, field.default)


def changed_items(
    schema: AppSchema,
    original: AppConfigData,
    modified: AppConfigData,
    *,
    source: str | None = None,
) -> frozenset[ConfigRef]:
    """列出表单现值与磁盘现值不同的配置项"""
    return frozenset(
        tab.ref_of(field)
        for tab in schema
        if source is None or tab.source == source
        for field in tab.fields
        if not field.template
        if _value(tab, field, original) != _value(tab, field, modified)
    )


def compare_configs(
    schema: AppSchema,
    original: AppConfigData,
    modified: AppConfigData,
    *,
    source: str | None = None,
) -> tuple[AppConfigData, list[tuple[str, ConfigValue, ConfigValue]]]:
    """提取配置变更

    - 遍历结构表，逐字段比对
    - 给了来源即只比本来源
    """
    changes: AppConfigData = {}
    logs: _LType = []
    for tab in schema:
        if source is not None and tab.source != source:
            continue
        section = tab.full_section
        section_changes = {}
        for field in tab.fields:
            if field.template:
                continue
            ori = _value(tab, field, original)
            mod = _value(tab, field, modified)
            if ori != mod:
                section_changes[field.key] = mod
                logs.append((field.label, ori, mod))
        if section_changes:
            changes[section] = section_changes

    return changes, logs
