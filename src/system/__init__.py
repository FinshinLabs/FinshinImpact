"""运行环境底座包

- 实例身份与路径单源见 profile_env
- 任务栏身份锚定与图标路径见 app_identity
- 单实例互斥守卫见 instance_lock
- 同目录原子落盘见 atomic_write
- 旧实例配置、插件配置与库结构迁移入口由本包门面代发
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ._migration_runner import (
        ConflictDecision as ConflictDecision,
        MigrationAborted as MigrationAborted,
        PluginMigrationFailure as PluginMigrationFailure,
        apply_plan as apply_plan,
        run_all as run_all,
        run_database as run_database,
        run_instance as run_instance,
        run_plugin_config as run_plugin_config,
        run_plugin_database as run_plugin_database,
    )


# 启动器先读依赖与指纹，接口包装好后才能加载迁移执行器
__all__ = (
    "ConflictDecision",
    "MigrationAborted",
    "PluginMigrationFailure",
    "apply_plan",
    "run_all",
    "run_database",
    "run_instance",
    "run_plugin_config",
    "run_plugin_database",
)


def __getattr__(name: str) -> object:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from . import _migration_runner

    return getattr(_migration_runner, name)
