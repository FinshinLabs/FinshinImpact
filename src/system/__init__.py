"""运行环境底座包

- 实例身份与路径单源见 profile_env
- 任务栏身份锚定与图标路径见 app_identity
- 单实例互斥守卫见 instance_lock
- 同目录原子落盘见 atomic_write
- 旧实例配置、插件配置与库结构迁移入口由本包门面代发
"""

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
