"""旧实例配置与库结构迁移

- 启动器、引导层与初始化共用的入口
- 插件与适配器的配置、私有库迁移走本包同步入口
"""

from ._runner import (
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
