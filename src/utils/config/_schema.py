"""配置 Schema 组装

- 按装配好的来源表组装界面结构
"""

from finshin_sdk.contracts import FieldSpec, SectionSpec

from .models import AppSchema, FieldSchema, TabSchema
from .sources import SectionTable, SourceEntry, source_identity


def build_schema(table: SectionTable) -> AppSchema:
    """按装配来源表组装 AppSchema"""
    return [
        _build_tab(entry, spec) for entry in table.entries for spec in entry.sections
    ]


def _build_tab(entry: SourceEntry, spec: SectionSpec) -> TabSchema:
    """组装单个页签"""
    return TabSchema(
        title=spec.title,
        section=spec.section,
        source=source_identity(entry.kind, entry.code),
        source_title=entry.title,
        fields=[_build_field(fld) for fld in spec.fields],
    )


def _build_field(spec: FieldSpec) -> FieldSchema:
    """组装单个字段"""
    return FieldSchema(
        key=spec.key,
        label=spec.label,
        desc=spec.desc,
        default=spec.default,
        value_type=spec.value_type,
        options=_build_options(spec),
        required=spec.required,
        bounds=spec.bounds,
        visible_when=spec.visible_when,
        suffix=spec.suffix,
        template=spec.template,
    )


def _build_options(spec: FieldSpec) -> tuple[tuple[str, str], ...]:
    """组装枚举字段的值与文案选项对"""
    return tuple(
        (str(value), label)
        for value, label in zip(spec.options, spec.option_labels, strict=True)
    )
