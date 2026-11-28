"""配置工具门面

- 检查、读写与校验出口
- 装配入口与段名出处
"""

from collections.abc import Sequence

from finshin_sdk.domain.config import ConfigRef

from ..paths import CONFIG_FILE
from ._differ import changed_items, compare_configs
from ._io import ConfigIO
from ._schema import build_schema
from ._source import (
    ProbeRecord,
    SourceSaveRequest,
    changed_sections,
    changed_sources,
    merge_source_config,
)
from ._validator import validate_types
from .models import AppConfigData, AppSchema, source_values
from .sources import (
    SectionTable,
    SourceEntry,
    assemble,
    current_plan,
    source_identity,
    use_plan,
)


def _io() -> ConfigIO:
    """取得配置读写器

    - 每次调用按当前配置文件路径构造
    """
    return ConfigIO(CONFIG_FILE)


def _plan() -> SectionTable:
    """装配来源表

    - 装配没发生即空表
    """
    return current_plan() or SectionTable(())


def ensure_config(sources: Sequence[SourceEntry]) -> None:
    """装配来源表并确保配置文件存在

    - 文件不存在时按来源表写默认值与说明
    - 文件已存在则不读内容、不改、不写盘
    - 必填项留空由本地校验报出，向导据此标红引导填写
    """
    plan = assemble(sources)
    use_plan(plan)
    if not CONFIG_FILE.exists():
        _io().save(plan.defaults(), notes=plan.notes())


def ensure_source_files(sources: Sequence[SourceEntry]) -> None:
    """按声明补齐文件型配置项的主文件"""
    from ..config_state import config_view

    for entry in sources:
        identity = source_identity(entry.kind, entry.code)
        view = config_view(identity, entry.template_root)
        for section in entry.sections:
            for field in section.fields:
                if field.template:
                    view.ensure_text(ConfigRef(section.section, field.key))


def get_schema() -> AppSchema:
    """获取当前实例的 Schema 树"""
    return build_schema(_plan())


def load_config() -> AppConfigData:
    """读取配置数据"""
    return _io().load()


def save_config(config_data: AppConfigData) -> None:
    """GUI 数据写回磁盘

    - 说明子表按交出模板重打
    """
    _io().save(config_data, notes=_plan().notes())
