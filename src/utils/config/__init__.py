"""配置工具门面

- 检查、读写与校验出口
- 装配入口与段名出处
"""

from __future__ import annotations

from collections.abc import Sequence as _Sequence
from typing import TYPE_CHECKING as _TYPE_CHECKING

from finshin_sdk.domain.config import ConfigRef as _ConfigRef
from system.atomic_write import write_text_atomic as _write_text_atomic

from ..paths import CONFIG_FILE as _CONFIG_FILE
from ._differ import (
    changed_items as changed_items,
    compare_configs as compare_configs,
)
from ._files import (
    applied_path as _applied_path,
)
from ._files import (
    main_text_path as _main_text_path,
)
from ._files import (
    stamp_path as _stamp_path,
)
from ._files import (
    write_text_pair as _write_text_pair,
)
from ._io import ConfigIO as _ConfigIO
from ._models import (
    AppConfigData as AppConfigData,
    AppSchema as AppSchema,
    FieldSchema as FieldSchema,
    TabData as TabData,
    TabSchema as TabSchema,
    source_values as source_values,
)
from ._models import (
    is_blank as _is_blank,
)
from ._models import (
    tabs_by_source as _tabs_by_source,
)
from ._pending import (
    PendingConfig as _PendingConfig,
)
from ._pending import (
    clear_pending as _clear_pending,
)
from ._pending import (
    read_pending as _read_pending,
)
from ._pending import (
    write_pending as _write_pending,
)
from ._schema import build_schema as _build_schema
from ._source import (
    ProbeRecord as ProbeRecord,
    SourceSaveRequest as SourceSaveRequest,
    changed_sections as changed_sections,
    changed_sources as changed_sources,
    merge_source_config as merge_source_config,
)
from ._sources import (
    SectionTable as SectionTable,
    SourceEntry as SourceEntry,
    SourceKind as SourceKind,
    assemble as _assemble,
    current_plan as current_plan,
    source_identity as source_identity,
    use_plan as _use_plan,
)
from ._validator import validate_types as validate_types

if _TYPE_CHECKING:
    from pathlib import Path
    from typing import Literal


def _io() -> _ConfigIO:
    """取得配置读写器

    - 每次调用按当前配置文件路径构造
    """
    return _ConfigIO(_CONFIG_FILE)


def is_filled(value: object) -> bool:
    """判断必填项是否已有值"""
    return not _is_blank(value)


def group_tabs_by_source(schema: AppSchema) -> dict[str, list[TabSchema]]:
    """按来源把页签归组，组序即首次出现序"""
    return _tabs_by_source(schema)


def load_pending() -> (
    tuple[Literal["restart", "dispatch"], tuple[_ConfigRef, ...]] | None
):
    """读取尚未完成的配置动作"""
    pending = _read_pending()
    if pending is None:
        return None
    return pending.action, pending.changed


def save_pending(
    action: Literal["restart", "dispatch"], changed: tuple[_ConfigRef, ...]
) -> None:
    """记下尚未完成的配置动作"""
    _write_pending(_PendingConfig(action, changed))


def discard_pending() -> None:
    """撤掉已完成的配置动作"""
    _clear_pending()


def read_template_stamp(target: Path) -> str:
    """读取模板戳

    - 缺失或读不到时回空串
    """
    try:
        return _stamp_path(target).read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def write_template_stamp(target: Path, value: str) -> None:
    """写入模板戳"""
    _write_text_atomic(_stamp_path(target), value)


def read_applied_text(target: Path) -> str | None:
    """读取生效正文

    - 缺失或读不懂时回 None
    """
    try:
        return _applied_path(target).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def write_config_text(target: Path, text: str) -> bool:
    """成对写入正文

    - 主文件与生效存档都写成才成功
    """
    return _write_text_pair(target, text)


def main_config_path(source: str, section: str, key: str, suffix: str) -> Path | None:
    """定位配置主文件

    - 后缀不合法或目录越界回 None
    """
    return _main_text_path(source, section, key, suffix)


def _plan() -> SectionTable:
    """装配来源表

    - 装配没发生即空表
    """
    return current_plan() or SectionTable(())


def ensure_config(sources: _Sequence[SourceEntry]) -> None:
    """装配来源表并确保配置文件存在

    - 文件不存在时按来源表写默认值与说明
    - 文件已存在则不读内容、不改、不写盘
    - 必填项留空由本地校验报出，向导据此标红引导填写
    """
    plan = _assemble(sources)
    _use_plan(plan)
    if not _CONFIG_FILE.exists():
        _io().save(plan.defaults(), notes=plan.notes())


def ensure_source_files(sources: _Sequence[SourceEntry]) -> None:
    """按声明补齐文件型配置项的主文件"""
    from ..config_state import config_view as _config_view

    for entry in sources:
        source = source_identity(entry.kind, entry.code)
        view = _config_view(source, entry.template_root)
        for section in entry.sections:
            for field in section.fields:
                if field.template:
                    view.ensure_text(_ConfigRef(section.section, field.key))


def get_schema() -> AppSchema:
    """获取当前实例的 Schema 树"""
    return _build_schema(_plan())


def load_config() -> AppConfigData:
    """读取配置数据"""
    return _io().load()


def save_config(config_data: AppConfigData) -> None:
    """GUI 数据写回磁盘

    - 说明子表按交出模板重打
    """
    _io().save(config_data, notes=_plan().notes())
