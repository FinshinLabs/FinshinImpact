"""dev10 版本迁移门面

- 根档案脚本搬旧布局、主人与数据区
- 库结构只交删除声明，建表与补索引归主仓数据层的 apply_schema
- 本版配置变更由根档案脚本承担
"""

from types import ModuleType

from finshin_sdk.migration import DbPlan, MigrationPlan

from . import _data_layout, _old_layout, _owner
from ._db_drop import DB_CHANGES as _DB_CHANGES

# 本版配置计划
MIGRATIONS: MigrationPlan = ()

ROOT_FILE_MIGRATIONS: tuple[ModuleType, ...] = (
    _old_layout,
    _owner,
    _data_layout,
)

# 库结构删除声明
DATABASE_MIGRATIONS: DbPlan = _DB_CHANGES
