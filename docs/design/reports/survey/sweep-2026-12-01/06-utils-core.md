状态：待施工

# 06 · utils / exceptions / core / bootstrap 普查报告

> 只读普查。范围：`src/utils`、`src/exceptions`、`src/core`、`src/bootstrap` 下全部 `.py` 生产文件；排除 `__pycache__`、测试、生成物。行号现读，路径相对仓根。

## 一、范围与基数

| 项 | 读数 |
| :--- | :--- |
| 文件 | 51（utils 39、exceptions 9、core 2、bootstrap 4，含 7 个纯门面 `__init__`） |
| 行数 | 4849 |
| 定义账 | 339（class 58、def/async def 155、const/别名 120、模块级注解 6） |
| 调用账 | 调用点 346；被跨文件调用的本块对象 100 个（其余 239 个无跨文件消费） |
| 未覆盖 | 方法成员、同文件私有助手调用、类型注解、import 行按口径不计；`system` 侧 `atomic_write`/`digest` 定义归 05 块，本块只核验并记 D3；SDK/TG 内部与测试另段 |

> 口径注：孤儿判定采「除定义文件外无生产消费者」。仅被类型注解、Protocol 或 PEP562 `__getattr__` 依赖的符号，以及仅本文件内部调用的私有助手，单列观察，不硬判孤儿。

## 二、定义账

| 类别 | 对象 | 文件:行 | 类型 | 公开度 | 使用范围 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| CFG | `ConfigBody` | `utils/_config_body.py:36` | class | 公开 | 跨文件 1 |  |
| CFG | `_io` | `utils/config/__init__.py:83` | def | 私有 | 仅本文件/类型 |  |
| CFG | `is_filled` | `utils/config/__init__.py:91` | def | 公开 | 跨文件 5 |  |
| CFG | `group_tabs_by_source` | `utils/config/__init__.py:96` | def | 公开 | 跨文件 2 |  |
| CFG | `load_pending` | `utils/config/__init__.py:101` | def | 公开 | 跨文件 3 |  |
| CFG | `save_pending` | `utils/config/__init__.py:111` | def | 公开 | 跨文件 2 |  |
| CFG | `discard_pending` | `utils/config/__init__.py:118` | def | 公开 | 跨文件 2 |  |
| CFG | `read_template_stamp` | `utils/config/__init__.py:123` | def | 公开 | 跨文件 1 |  |
| CFG | `write_template_stamp` | `utils/config/__init__.py:134` | def | 公开 | 跨文件 1 |  |
| CFG | `read_applied_text` | `utils/config/__init__.py:139` | def | 公开 | 跨文件 1 |  |
| CFG | `write_config_text` | `utils/config/__init__.py:150` | def | 公开 | 跨文件 3 |  |
| CFG | `main_config_path` | `utils/config/__init__.py:158` | def | 公开 | 跨文件 1 |  |
| CFG | `_plan` | `utils/config/__init__.py:166` | def | 私有 | 仅本文件/类型 |  |
| CFG | `ensure_config` | `utils/config/__init__.py:174` | def | 公开 | 跨文件 1 |  |
| CFG | `ensure_source_files` | `utils/config/__init__.py:187` | def | 公开 | 跨文件 2 |  |
| CFG | `get_schema` | `utils/config/__init__.py:200` | def | 公开 | 跨文件 2 |  |
| CFG | `load_config` | `utils/config/__init__.py:205` | def | 公开 | 跨文件 3 |  |
| CFG | `save_config` | `utils/config/__init__.py:210` | def | 公开 | 跨文件 1 |  |
| CFG | `_value` | `utils/config/_differ.py:13` | def | 私有 | 仅本文件/类型 |  |
| CFG | `changed_items` | `utils/config/_differ.py:18` | def | 公开 | 跨文件 2 |  |
| CFG | `compare_configs` | `utils/config/_differ.py:36` | def | 公开 | 跨文件 2 |  |
| CFG | `applied_path` | `utils/config/_files.py:17` | def | 公开 | 跨文件 1 |  |
| CFG | `stamp_path` | `utils/config/_files.py:22` | def | 公开 | 跨文件 2 |  |
| CFG | `_text_file_dir` | `utils/config/_files.py:27` | def | 私有 | 仅本文件/类型 |  |
| CFG | `main_text_path` | `utils/config/_files.py:33` | def | 公开 | 跨文件 1 |  |
| CFG | `_valid_suffix` | `utils/config/_files.py:46` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_NOTES_TABLE` | `utils/config/_io.py:23` | const | 私有 | 仅本文件/类型 |  |
| CFG | `_SOURCE_TABLE` | `utils/config/_io.py:26` | const | 私有 | 仅本文件/类型 |  |
| CFG | `_IDENTITY_KEY` | `utils/config/_io.py:27` | const | 私有 | 仅本文件/类型 |  |
| CFG | `ConfigIO` | `utils/config/_io.py:30` | class | 公开 | 跨文件 1 |  |
| CFG | `_render_config` | `utils/config/_io.py:76` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_identities` | `utils/config/_io.py:97` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_section_units` | `utils/config/_io.py:111` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_table_unit` | `utils/config/_io.py:127` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_pair` | `utils/config/_io.py:134` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_render_value` | `utils/config/_io.py:139` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_quoted_key` | `utils/config/_io.py:163` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_quoted_str` | `utils/config/_io.py:168` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_warn_unknown_top_level` | `utils/config/_io.py:187` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_sources` | `utils/config/_io.py:196` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_flatten` | `utils/config/_io.py:242` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_write_order` | `utils/config/_io.py:266` | def | 私有 | 仅本文件/类型 |  |
| CFG | `is_blank` | `utils/config/_models.py:27` | def | 公开 | 跨文件 3 |  |
| CFG | `dotted_section` | `utils/config/_models.py:40` | def | 公开 | 跨文件 3 |  |
| CFG | `FieldSchema` | `utils/config/_models.py:46` | class | 公开 | 跨文件 1 |  |
| CFG | `TabSchema` | `utils/config/_models.py:71` | class | 公开 | 跨文件 1 |  |
| CFG | `tabs_by_source` | `utils/config/_models.py:102` | def | 公开 | 跨文件 1 |  |
| CFG | `source_values` | `utils/config/_models.py:110` | def | 公开 | 跨文件 3 |  |
| CFG | `PendingConfig` | `utils/config/_pending.py:16` | class | 公开 | 跨文件 1 |  |
| CFG | `read_pending` | `utils/config/_pending.py:23` | def | 公开 | 跨文件 1 |  |
| CFG | `write_pending` | `utils/config/_pending.py:48` | def | 公开 | 跨文件 1 |  |
| CFG | `clear_pending` | `utils/config/_pending.py:69` | def | 公开 | 跨文件 1 |  |
| CFG | `build_schema` | `utils/config/_schema.py:13` | def | 公开 | 跨文件 1 |  |
| CFG | `_build_tab` | `utils/config/_schema.py:20` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_build_field` | `utils/config/_schema.py:31` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_template_suffix` | `utils/config/_schema.py:48` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_build_options` | `utils/config/_schema.py:55` | def | 私有 | 仅本文件/类型 |  |
| CFG | `ProbeRecord` | `utils/config/_source.py:17` | class | 公开 | 跨文件 4 |  |
| CFG | `SourceSaveRequest` | `utils/config/_source.py:25` | class | 公开 | 跨文件 1 |  |
| CFG | `changed_sources` | `utils/config/_source.py:35` | def | 公开 | 跨文件 1 |  |
| CFG | `changed_sections` | `utils/config/_source.py:51` | def | 公开 | 跨文件 1 |  |
| CFG | `_source_tabs` | `utils/config/_source.py:61` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_source_form_values` | `utils/config/_source.py:66` | def | 私有 | 仅本文件/类型 |  |
| CFG | `merge_source_config` | `utils/config/_source.py:80` | def | 公开 | 跨文件 3 |  |
| CFG | `SourceKind` | `utils/config/_sources.py:21` | class | 公开 | 跨文件 8 | 枚举，2 成员 |
| CFG | `SourceEntry` | `utils/config/_sources.py:32` | class | 公开 | 跨文件 2 |  |
| CFG | `SectionTable` | `utils/config/_sources.py:50` | class | 公开 | 跨文件 1 |  |
| CFG | `_PLAN` | `utils/config/_sources.py:90` | ann | 私有 | 仅本文件/类型 | 模块级注解 |
| CFG | `assemble` | `utils/config/_sources.py:93` | def | 公开 | 跨文件 1 |  |
| CFG | `use_plan` | `utils/config/_sources.py:124` | def | 公开 | 跨文件 1 |  |
| CFG | `current_plan` | `utils/config/_sources.py:130` | def | 公开 | 跨文件 4 |  |
| CFG | `source_identity` | `utils/config/_sources.py:138` | def | 公开 | 跨文件 11 |  |
| CFG | `_unique_fields` | `utils/config/_sources.py:146` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_TYPE_NAMES` | `utils/config/_validator.py:20` | const | 私有 | 仅本文件/类型 |  |
| CFG | `validate_types` | `utils/config/_validator.py:27` | def | 公开 | 跨文件 4 |  |
| CFG | `_visible` | `utils/config/_validator.py:82` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_match` | `utils/config/_validator.py:97` | def | 私有 | 仅本文件/类型 |  |
| CFG | `_ConfigManager` | `utils/config_state.py:25` | class | 私有 | 仅本文件/类型 |  |
| CFG | `SourceConfigView` | `utils/config_state.py:58` | class | 公开 | 仅本文件/类型 |  |
| CFG | `config_manager` | `utils/config_state.py:120` | const | 公开 | 跨文件 18 |  |
| CFG | `config_view` | `utils/config_state.py:123` | def | 公开 | 跨文件 8 |  |
| EX | `AdapterError` | `exceptions/_adapter.py:9` | class | 公开 | 跨文件 1 |  |
| EX | `PlatformMissingError` | `exceptions/_adapter.py:18` | class | 公开 | 跨文件 1 |  |
| EX | `AdapterMissingError` | `exceptions/_adapter.py:25` | class | 公开 | 跨文件 2 |  |
| EX | `AdapterNotInstalledError` | `exceptions/_adapter.py:33` | class | 公开 | 跨文件 2 |  |
| EX | `AdapterOutOfDateError` | `exceptions/_adapter.py:42` | class | 公开 | 跨文件 2 |  |
| EX | `AdapterImportError` | `exceptions/_adapter.py:52` | class | 公开 | 跨文件 1 |  |
| EX | `ADAPTER_MAP` | `exceptions/_adapter.py:62` | const | 公开 | 跨文件 1 | 异常文案映射表，键为异常类 |
| EX | `ConfigMissingError` | `exceptions/_config.py:10` | class | 公开 | 跨文件 1 |  |
| EX | `ProfileMissingError` | `exceptions/_config.py:14` | class | 公开 | 跨文件 1 |  |
| EX | `ConfigInputError` | `exceptions/_config.py:20` | class | 公开 | 跨文件 1 |  |
| EX | `ConfigOutputError` | `exceptions/_config.py:26` | class | 公开 | 跨文件 2 |  |
| EX | `CONFIG_MAP` | `exceptions/_config.py:32` | const | 公开 | 跨文件 1 | 异常文案映射表，键为异常类 |
| EX | `CONNECTIVITY_MAP` | `exceptions/_connectivity.py:8` | const | 公开 | 跨文件 1 | 异常文案映射表，键为异常类 |
| EX | `_TEXTS` | `exceptions/_describe.py:18` | ann | 私有 | 仅本文件/类型 | 模块级注解 |
| EX | `describe_error` | `exceptions/_describe.py:31` | def | 公开 | 跨文件 12 |  |
| EX | `GUIError` | `exceptions/_gui.py:11` | class | 公开 | 仅本文件/类型 |  |
| EX | `DashboardWriteError` | `exceptions/_gui.py:15` | class | 公开 | 跨文件 1 |  |
| EX | `FontError` | `exceptions/_gui.py:19` | class | 公开 | 跨文件 2 |  |
| EX | `FontMissingError` | `exceptions/_gui.py:27` | class | 公开 | 跨文件 1 |  |
| EX | `FontLoadError` | `exceptions/_gui.py:31` | class | 公开 | 跨文件 1 |  |
| EX | `FontRegisterError` | `exceptions/_gui.py:35` | class | 公开 | 跨文件 1 |  |
| EX | `FontFamilyError` | `exceptions/_gui.py:39` | class | 公开 | 跨文件 1 |  |
| EX | `GUI_MAP` | `exceptions/_gui.py:43` | const | 公开 | 跨文件 1 | 异常文案映射表，键为异常类 |
| EX | `NETWORK_MAP` | `exceptions/_network.py:13` | const | 公开 | 跨文件 1 | 异常文案映射表，键为异常类 |
| EX | `PluginsError` | `exceptions/_plugins.py:10` | class | 公开 | 跨文件 1 |  |
| EX | `PluginsMissingError` | `exceptions/_plugins.py:14` | class | 公开 | 跨文件 1 |  |
| EX | `PluginEntryError` | `exceptions/_plugins.py:20` | class | 公开 | 跨文件 3 |  |
| EX | `PluginMissingError` | `exceptions/_plugins.py:31` | class | 公开 | 跨文件 1 |  |
| EX | `PluginDependencyError` | `exceptions/_plugins.py:35` | class | 公开 | 跨文件 1 |  |
| EX | `PluginLoadError` | `exceptions/_plugins.py:39` | class | 公开 | 跨文件 1 |  |
| EX | `PluginImportError` | `exceptions/_plugins.py:50` | class | 公开 | 跨文件 2 |  |
| EX | `PluginRoleError` | `exceptions/_plugins.py:60` | class | 公开 | 跨文件 2 |  |
| EX | `PLUGINS_MAP` | `exceptions/_plugins.py:68` | const | 公开 | 跨文件 1 | 异常文案映射表，键为异常类 |
| EX | `VersionError` | `exceptions/_version.py:9` | class | 公开 | 跨文件 3 |  |
| EX | `RemoteVersionError` | `exceptions/_version.py:13` | class | 公开 | 跨文件 8 |  |
| EX | `LocalVersionError` | `exceptions/_version.py:21` | class | 公开 | 跨文件 3 |  |
| EX | `NewVersionError` | `exceptions/_version.py:29` | class | 公开 | 跨文件 2 |  |
| EX | `VERSION_MAP` | `exceptions/_version.py:38` | const | 公开 | 跨文件 1 | 异常文案映射表，键为异常类 |
| LOG | `_logger` | `utils/_config_body.py:23` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_logger` | `utils/check/_diagnose.py:29` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_logger` | `utils/check/_verify.py:23` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_logger` | `utils/config/_io.py:20` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_logger` | `utils/config/_sources.py:18` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_initialized` | `utils/logger/__init__.py:20` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_setup_lock` | `utils/logger/__init__.py:21` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_FORMATTER` | `utils/logger/__init__.py:24` | const | 私有 | 仅本文件/类型 |  |
| LOG | `GUI_FORMATTER` | `utils/logger/__init__.py:25` | const | 公开 | 跨文件 1 |  |
| LOG | `_LEVELS` | `utils/logger/__init__.py:31` | ann | 私有 | 仅本文件/类型 | 模块级注解 |
| LOG | `_public_sink` | `utils/logger/__init__.py:38` | def | 私有 | 仅本文件/类型 |  |
| LOG | `get_logger` | `utils/logger/__init__.py:54` | def | 公开 | 跨文件 28 |  |
| LOG | `BotLogger` | `utils/logger/_enhancer.py:10` | class | 公开 | 跨文件 2 |  |
| LOG | `_FMT` | `utils/logger/_formatter.py:10` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_DATEFMT` | `utils/logger/_formatter.py:11` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_HEAD_SEPARATORS` | `utils/logger/_formatter.py:14` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_MARK_CANCEL` | `utils/logger/_formatter.py:17` | const | 私有 | 仅本文件/类型 | 日志标记 |
| LOG | `_MARK_PAUSE` | `utils/logger/_formatter.py:18` | const | 私有 | 仅本文件/类型 | 日志标记 |
| LOG | `_MARK_WARN` | `utils/logger/_formatter.py:19` | const | 私有 | 仅本文件/类型 | 日志标记 |
| LOG | `_MARK_ERR` | `utils/logger/_formatter.py:20` | const | 私有 | 仅本文件/类型 | 日志标记 |
| LOG | `_MARK_OK` | `utils/logger/_formatter.py:21` | const | 私有 | 仅本文件/类型 | 日志标记 |
| LOG | `_MARK_STOP` | `utils/logger/_formatter.py:22` | const | 私有 | 仅本文件/类型 | 日志标记 |
| LOG | `_MARK_HINT` | `utils/logger/_formatter.py:23` | const | 私有 | 仅本文件/类型 | 日志标记 |
| LOG | `_MARK_DEFAULT` | `utils/logger/_formatter.py:24` | const | 私有 | 仅本文件/类型 | 日志标记 |
| LOG | `_RESULT_RULES` | `utils/logger/_formatter.py:27` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_DOMAIN_RULES` | `utils/logger/_formatter.py:38` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_resolve_mark` | `utils/logger/_formatter.py:57` | def | 私有 | 仅本文件/类型 |  |
| LOG | `_MarkedFormatter` | `utils/logger/_formatter.py:76` | class | 私有 | 仅本文件/类型 |  |
| LOG | `create_formatter` | `utils/logger/_formatter.py:89` | def | 公开 | 跨文件 2 |  |
| LOG | `_MAX_BYTES` | `utils/logger/_handler.py:11` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_BACKUP_COUNT` | `utils/logger/_handler.py:12` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_PatientFileHandler` | `utils/logger/_handler.py:15` | class | 私有 | 仅本文件/类型 |  |
| LOG | `create_file_handler` | `utils/logger/_handler.py:31` | def | 公开 | 跨文件 2 |  |
| LOG | `_logger` | `utils/network/_link.py:24` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_logger` | `utils/plugin/_manifest.py:39` | const | 私有 | 仅本文件/类型 |  |
| LOG | `_logger` | `utils/plugin/_register.py:46` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_SCOPE_LABELS` | `utils/middleware.py:25` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_KIND_LABELS` | `utils/middleware.py:30` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_MEASURES` | `utils/middleware.py:37` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_DEFAULT_MEASURE` | `utils/middleware.py:38` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_TEXT_LABEL` | `utils/middleware.py:41` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_TEXT_UNIT` | `utils/middleware.py:42` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_CAPTION_LABEL` | `utils/middleware.py:43` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_COMMAND_LABEL` | `utils/middleware.py:44` | const | 私有 | 仅本文件/类型 |  |
| MSG | `_UNKNOWN` | `utils/middleware.py:45` | const | 私有 | 仅本文件/类型 |  |
| OTHER | `_migrate_config` | `bootstrap/_slot.py:47` | def | 私有 | 仅本文件/类型 |  |
| OTHER | `_acquire_slot` | `bootstrap/_slot.py:57` | def | 私有 | 仅本文件/类型 |  |
| OTHER | `_handle` | `bootstrap/_slot.py:113` | def | 私有 | 仅本文件/类型 |  |
| OTHER | `main` | `bootstrap/_slot.py:225` | def | 公开 | 跨文件 1 |  |
| OTHER | `_pop_crash` | `bootstrap/_slot.py:239` | def | 私有 | 仅本文件/类型 |  |
| OTHER | `_guide` | `bootstrap/_slot.py:250` | def | 私有 | 仅本文件/类型 |  |
| OTHER | `_SYMBOL_MODULES` | `utils/network/__init__.py:11` | const | 私有 | 仅本文件/类型 |  |
| OTHER | `__getattr__` | `utils/network/__init__.py:47` | def | 私有 | 仅本文件/类型 |  |
| PATH | `_MAIN_STEM` | `utils/config/_files.py:12` | const | 私有 | 仅本文件/类型 |  |
| PATH | `_APPLIED_NAME` | `utils/config/_files.py:13` | const | 私有 | 仅本文件/类型 |  |
| PATH | `_STAMP_NAME` | `utils/config/_files.py:14` | const | 私有 | 仅本文件/类型 |  |
| PATH | `_PENDING_FILE` | `utils/config/_pending.py:12` | const | 私有 | 仅本文件/类型 |  |
| PATH | `CHECKING` | `utils/network/_probe.py:14` | const | 公开 | 跨文件 7 | 协议状态串 |
| PATH | `RowId` | `utils/network/_probe.py:17` | class | 公开 | 跨文件 1 | 协议键类 |
| PATH | `FrameKey` | `utils/network/_probe.py:27` | class | 公开 | 跨文件 13 | 协议键类 |
| PATH | `_PROFILE` | `utils/paths.py:12` | const | 私有 | 仅本文件/类型 | 实例路径常量 |
| PATH | `PROFILE_DIR` | `utils/paths.py:17` | const | 公开 | 跨文件 1 | 实例路径常量 |
| PATH | `_platform` | `utils/paths.py:20` | const | 私有 | 仅本文件/类型 | 实例路径常量 |
| PATH | `PLATFORM` | `utils/paths.py:24` | const | 公开 | 跨文件 7 | 实例路径常量 |
| PATH | `CONFIG_DIR` | `utils/paths.py:26` | const | 公开 | 跨文件 3 | 实例路径常量 |
| PATH | `CONFIG_FILE` | `utils/paths.py:27` | const | 公开 | 跨文件 2 | 实例路径常量 |
| PATH | `HELP_IMAGE` | `utils/paths.py:30` | const | 公开 | 跨文件 2 | 实例路径常量 |
| PATH | `AI_SESSION_DB` | `utils/paths.py:33` | const | 公开 | 跨文件 1 | 实例路径常量 |
| PATH | `DB_DIR` | `utils/paths.py:36` | const | 公开 | 跨文件 1 | 实例路径常量 |
| PATH | `DB_FILE` | `utils/paths.py:37` | const | 公开 | 跨文件 4 | 实例路径常量 |
| PATH | `DB_BACKUP_DIR` | `utils/paths.py:38` | const | 公开 | 跨文件 2 | 实例路径常量 |
| PATH | `LOGS_DIR` | `utils/paths.py:41` | const | 公开 | 跨文件 1 | 实例路径常量 |
| PATH | `BOT_LOG` | `utils/paths.py:42` | const | 公开 | 跨文件 1 | 实例路径常量 |
| PATH | `DEBUG_LOG` | `utils/paths.py:43` | const | 公开 | 跨文件 1 | 实例路径常量 |
| PLUGIN | `_PluginRoot` | `utils/plugin/_manifest.py:42` | const | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_CODE_STEM` | `utils/plugin/_manifest.py:45` | const | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_bundled_dir` | `utils/plugin/_manifest.py:48` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_installed_dir` | `utils/plugin/_manifest.py:60` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_plugins_roots` | `utils/plugin/_manifest.py:65` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_code_dir` | `utils/plugin/_manifest.py:86` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_load_manifests` | `utils/plugin/_manifest.py:95` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_read_manifest` | `utils/plugin/_manifest.py:121` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_resolve_enabled` | `utils/plugin/_manifest.py:140` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_declared_commands` | `utils/plugin/_manifest.py:163` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `plugin_code_dir` | `utils/plugin/_manifest.py:172` | def | 公开 | 跨文件 2 |  |
| PLUGIN | `_enabled_manifests` | `utils/plugin/_manifest.py:183` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `instance_enabled_manifests` | `utils/plugin/_manifest.py:214` | def | 公开 | 跨文件 4 |  |
| PLUGIN | `_PluginReport` | `utils/plugin/_register.py:49` | const | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_LOADED` | `utils/plugin/_register.py:51` | ann | 私有 | 仅本文件/类型 | 模块级注解 |
| PLUGIN | `register_plugins` | `utils/plugin/_register.py:54` | def | 公开 | 跨文件 1 |  |
| PLUGIN | `bind_plugin_config` | `utils/plugin/_register.py:127` | def | 公开 | 跨文件 2 |  |
| PLUGIN | `_load_plugin` | `utils/plugin/_register.py:140` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_entry_class` | `utils/plugin/_register.py:158` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_log_receipt` | `utils/plugin/_register.py:181` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_collect` | `utils/plugin/_register.py:195` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_checked_routes` | `utils/plugin/_register.py:206` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_checked_actions` | `utils/plugin/_register.py:219` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_checked_subscriptions` | `utils/plugin/_register.py:237` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_report_moment` | `utils/plugin/_register.py:247` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_guarded_subscription` | `utils/plugin/_register.py:255` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_checked_hooks` | `utils/plugin/_register.py:268` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_resolve_plugins` | `utils/plugin/_register.py:275` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_check_roles` | `utils/plugin/_register.py:280` | def | 私有 | 仅本文件/类型 |  |
| PLUGIN | `_guarded_roles` | `utils/plugin/_register.py:293` | def | 私有 | 仅本文件/类型 |  |
| TASK | `_GUI_MODULES` | `bootstrap/_slot.py:23` | const | 私有 | 仅本文件/类型 |  |
| TASK | `_WARM_FAULTS` | `bootstrap/_slot.py:26` | ann | 私有 | 仅本文件/类型 | 模块级注解 |
| TASK | `_UTILS_READY` | `bootstrap/_slot.py:29` | const | 私有 | 仅本文件/类型 |  |
| TASK | `_JOIN_PUMP_S` | `bootstrap/_slot.py:32` | const | 私有 | 仅本文件/类型 |  |
| TASK | `_pump` | `bootstrap/_slot.py:140` | def | 私有 | 仅本文件/类型 |  |
| TASK | `_preload_engine_async` | `bootstrap/_slot.py:150` | def | 私有 | 仅本文件/类型 |  |
| TASK | `_preload_engine_worker` | `bootstrap/_slot.py:166` | def | 私有 | 仅本文件/类型 |  |
| TASK | `_wait_preload` | `bootstrap/_slot.py:193` | def | 私有 | 仅本文件/类型 |  |
| TASK | `_pump_imports` | `bootstrap/_slot.py:204` | def | 私有 | 仅本文件/类型 |  |
| TASK | `_QUIET` | `bootstrap/_warmup.py:14` | const | 私有 | 仅本文件/类型 |  |
| TASK | `_THREAD_NAME` | `bootstrap/_warmup.py:16` | const | 私有 | 仅本文件/类型 |  |
| TASK | `_THIRD_PARTY_DIR` | `bootstrap/_warmup.py:19` | const | 私有 | 仅本文件/类型 |  |
| TASK | `_compile_dirs` | `bootstrap/_warmup.py:22` | def | 私有 | 仅本文件/类型 |  |
| TASK | `_compile_src` | `bootstrap/_warmup.py:27` | def | 私有 | 仅本文件/类型 |  |
| TASK | `start_warmup` | `bootstrap/_warmup.py:39` | def | 公开 | 跨文件 1 |  |
| TASK | `_registry` | `utils/lifecycle.py:16` | ann | 私有 | 仅本文件/类型 | 模块级注解 |
| TASK | `_registry_lock` | `utils/lifecycle.py:25` | const | 私有 | 仅本文件/类型 |  |
| TASK | `_LOOP_TASK_TIMEOUT` | `utils/lifecycle.py:28` | const | 私有 | 仅本文件/类型 |  |
| TASK | `_THREAD_JOIN_TIMEOUT` | `utils/lifecycle.py:29` | const | 私有 | 仅本文件/类型 |  |
| TASK | `register_lifecycle` | `utils/lifecycle.py:32` | def | 公开 | 跨文件 3 |  |
| TASK | `unregister_lifecycle` | `utils/lifecycle.py:42` | def | 公开 | 跨文件 2 |  |
| TASK | `shutdown_all` | `utils/lifecycle.py:48` | def | 公开 | 跨文件 1 |  |
| TASK | `_run_shutdown` | `utils/lifecycle.py:62` | def | 私有 | 仅本文件/类型 |  |
| TASK | `_LinkReport` | `utils/network/_link.py:72` | class | 私有 | 仅本文件/类型 |  |
| TASK | `link_report` | `utils/network/_link.py:137` | const | 公开 | 跨文件 5 |  |
| TOOL | `_PAGE_HEADS` | `utils/check/_advice.py:19` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_STATUS_PREFIX` | `utils/check/_advice.py:20` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_HIDDEN_TAGS` | `utils/check/_advice.py:21` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_BLOCK_TAGS` | `utils/check/_advice.py:22` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_WHITESPACE` | `utils/check/_advice.py:62` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `failure_note` | `utils/check/_advice.py:65` | def | 公开 | 跨文件 3 |  |
| TOOL | `log_verdict` | `utils/check/_advice.py:78` | def | 公开 | 跨文件 2 |  |
| TOOL | `_PageText` | `utils/check/_advice.py:89` | class | 私有 | 仅本文件/类型 |  |
| TOOL | `display_note` | `utils/check/_advice.py:126` | def | 公开 | 跨文件 1 |  |
| TOOL | `_with_status` | `utils/check/_advice.py:153` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_never_stop` | `utils/check/_diagnose.py:32` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_never_emit` | `utils/check/_diagnose.py:37` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `bind_diagnose` | `utils/check/_diagnose.py:42` | def | 公开 | 跨文件 1 |  |
| TOOL | `_diagnose_flow` | `utils/check/_diagnose.py:71` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_RETRY_WARMUP` | `utils/check/_verify.py:26` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_never_stop` | `utils/check/_verify.py:32` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_probe_tag` | `utils/check/_verify.py:38` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_probe_safe` | `utils/check/_verify.py:47` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_settle_frame` | `utils/check/_verify.py:69` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_run_channels` | `utils/check/_verify.py:85` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_emit_skips` | `utils/check/_verify.py:147` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_build_outcome` | `utils/check/_verify.py:170` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `run_probe_round` | `utils/check/_verify.py:190` | def | 公开 | 跨文件 3 |  |
| TOOL | `local_row` | `utils/check/_verify.py:213` | def | 公开 | 跨文件 1 |  |
| TOOL | `write_text_pair` | `utils/config/_files.py:58` | def | 公开 | 跨文件 1 |  |
| TOOL | `_text_of` | `utils/error_guard.py:24` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `guard` | `utils/error_guard.py:29` | def | 公开 | 跨文件 3 |  |
| TOOL | `_TEST_DIR` | `utils/external_scope.py:16` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_BODY_ROOTS` | `utils/external_scope.py:19` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_THIRD_PARTY_ROOTS` | `utils/external_scope.py:37` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `check_external_imports` | `utils/external_scope.py:40` | def | 公开 | 跨文件 2 |  |
| TOOL | `_first_forbidden_import` | `utils/external_scope.py:63` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_file_forbidden_import` | `utils/external_scope.py:88` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_imported_names` | `utils/external_scope.py:110` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `init_project_files` | `utils/init_files.py:9` | def | 公开 | 跨文件 1 |  |
| TOOL | `_SPACE_RUN` | `utils/middleware.py:48` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_quoted_token` | `utils/middleware.py:51` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_reply_segment` | `utils/middleware.py:62` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_head_segment` | `utils/middleware.py:77` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_content_segments` | `utils/middleware.py:90` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `LoggingMiddleware` | `utils/middleware.py:120` | class | 公开 | 跨文件 1 |  |
| TOOL | `_DEFAULT_TIMEOUT` | `utils/network/_client.py:22` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_CONNECT_TIMEOUT` | `utils/network/_client.py:23` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_LIMIT_MARKS` | `utils/network/_client.py:26` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_LIMIT_CODES` | `utils/network/_client.py:29` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_CAUSE_LIMITED` | `utils/network/_client.py:31` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_CAUSE_MISSING` | `utils/network/_client.py:32` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_cause_of` | `utils/network/_client.py:35` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `BaseClient` | `utils/network/_client.py:47` | class | 公开 | 跨文件 2 |  |
| TOOL | `_HEADER` | `utils/network/_github.py:15` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_CONNECT_TIMEOUT` | `utils/network/_github.py:18` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_RETRY_DELAY` | `utils/network/_github.py:19` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `GitClient` | `utils/network/_github.py:22` | class | 公开 | 跨文件 3 |  |
| TOOL | `_DOWN_THRESHOLD` | `utils/network/_link.py:16` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_FAIL_LOG_EVERY` | `utils/network/_link.py:17` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_RETRY_OFFSET` | `utils/network/_link.py:18` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_SECONDS_PER_MINUTE` | `utils/network/_link.py:21` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_SECONDS_PER_HOUR` | `utils/network/_link.py:22` | const | 私有 | 仅本文件/类型 |  |
| TOOL | `_timer_of` | `utils/network/_link.py:27` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_span_of` | `utils/network/_link.py:39` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `opening_rows` | `utils/network/_probe.py:35` | def | 公开 | 跨文件 6 |  |
| TOOL | `verify_skeleton` | `utils/network/_probe.py:64` | def | 公开 | 跨文件 1 |  |
| TOOL | `probe_skeleton` | `utils/network/_probe.py:80` | def | 公开 | 跨文件 1 |  |
| TOOL | `advice_frame` | `utils/network/_probe.py:88` | def | 公开 | 跨文件 7 |  |
| TOOL | `is_conclusion` | `utils/network/_probe.py:100` | def | 公开 | 跨文件 3 |  |
| TOOL | `_advice_row` | `utils/network/_probe.py:111` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_pick_from_entries` | `utils/network/_proxy.py:11` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `_to_url` | `utils/network/_proxy.py:34` | def | 私有 | 仅本文件/类型 |  |
| TOOL | `detect_system_proxy` | `utils/network/_proxy.py:47` | def | 公开 | 跨文件 3 |  |
| TYPE | `_SlotResult` | `bootstrap/_slot.py:35` | class | 私有 | 仅本文件/类型 |  |
| TYPE | `PrincipalRepository` | `core/_repository.py:19` | class | 公开 | 跨文件 1 |  |
| TYPE | `TaskRepository` | `core/_repository.py:27` | class | 公开 | 跨文件 1 |  |
| TYPE | `MediaRepository` | `core/_repository.py:53` | class | 公开 | 跨文件 1 |  |
| TYPE | `GrantRepository` | `core/_repository.py:69` | class | 公开 | 跨文件 1 |  |
| TYPE | `_ConfigStore` | `utils/_config_body.py:26` | class | 私有 | 仅本文件/类型 |  |
| TYPE | `_EmitCallback` | `utils/check/_verify.py:28` | const | 私有 | 仅本文件/类型 |  |
| TYPE | `_StopCheckCallback` | `utils/check/_verify.py:29` | const | 私有 | 仅本文件/类型 |  |
| TYPE | `_LType` | `utils/config/_differ.py:10` | const | 私有 | 仅本文件/类型 |  |
| TYPE | `TabData` | `utils/config/_models.py:15` | const | 公开 | 仅本文件/类型 |  |
| TYPE | `AppConfigData` | `utils/config/_models.py:18` | const | 公开 | 仅本文件/类型 |  |
| TYPE | `SectionNotes` | `utils/config/_models.py:21` | const | 公开 | 仅本文件/类型 |  |
| TYPE | `NotesBySection` | `utils/config/_models.py:24` | const | 公开 | 仅本文件/类型 |  |
| TYPE | `AppSchema` | `utils/config/_models.py:99` | const | 公开 | 仅本文件/类型 |  |
| TYPE | `T` | `utils/config_state.py:22` | const | 公开 | 仅本文件/类型 |  |
| TYPE | `P` | `utils/error_guard.py:14` | const | 公开 | 仅本文件/类型 |  |
| TYPE | `T` | `utils/error_guard.py:15` | const | 公开 | 仅本文件/类型 |  |
| TYPE | `_Report` | `utils/error_guard.py:18` | const | 私有 | 仅本文件/类型 |  |
| TYPE | `_Stage` | `utils/error_guard.py:21` | const | 私有 | 仅本文件/类型 |  |
| TYPE | `_LifecycleType` | `utils/lifecycle.py:13` | const | 私有 | 仅本文件/类型 |  |
| TYPE | `_TargetType` | `utils/lifecycle.py:14` | const | 私有 | 仅本文件/类型 |  |
| TYPE | `LinkStatus` | `utils/network/_link.py:54` | class | 公开 | 仅本文件/类型 |  |

## 三、调用账

调用点为「本文件使用另一份本地文件定义的对象」。同文件私有助手、类型注解、import 行不计。按被调对象分组，每个点后括号为形态（call/实例化/ref/raise）。

### EX 类

- `AdapterError`（`exceptions/_adapter.py:9`）：`bot/_main.py:116`(ref)
- `PlatformMissingError`（`exceptions/_adapter.py:18`）：`utils/paths.py:23`(raise)
- `AdapterMissingError`（`exceptions/_adapter.py:25`）：`bot/_main.py:139`(ref)、`bot/_adapter_host/_parts.py:36`(raise)
- `AdapterNotInstalledError`（`exceptions/_adapter.py:33`）：`bot/_main.py:139`(ref)、`bot/_adapter_host/_parts.py:45`(raise)
- `AdapterOutOfDateError`（`exceptions/_adapter.py:42`）：`bot/_main.py:139`(ref)、`bot/_adapter_host/_parts.py:38`(raise)
- `AdapterImportError`（`exceptions/_adapter.py:52`）：`bot/_adapter_host/_parts.py:41`(ref)
- `ADAPTER_MAP`（`exceptions/_adapter.py:62`）：`exceptions/_describe.py:20`(ref)
- `ConfigMissingError`（`exceptions/_config.py:10`）：`utils/config/_io.py:62`(raise)
- `ProfileMissingError`（`exceptions/_config.py:14`）：`utils/paths.py:15`(raise)
- `ConfigInputError`（`exceptions/_config.py:20`）：`utils/config/_io.py:73`(raise)
- `ConfigOutputError`（`exceptions/_config.py:26`）：`bot/_managers/_apply.py:213`(ref)、`utils/config/_io.py:54`(raise)
- `CONFIG_MAP`（`exceptions/_config.py:32`）：`exceptions/_describe.py:21`(ref)
- `CONNECTIVITY_MAP`（`exceptions/_connectivity.py:8`）：`exceptions/_describe.py:22`(ref)
- `describe_error`（`exceptions/_describe.py:31`）：`bot/error_guard.py:31`(call)、`bot/error_guard.py:46`(call)、`bot/_describe_host.py:9`(ref)、`bot/_main.py:130`(call)、`bot/_managers/_service.py:151`(call)、`services/release_feed.py:118`(call)、`services/release_feed.py:120`(call)、`ui/_guide/_catalog_task.py:34`(call)、`ui/_guide/_versions_task.py:38`(call)、`ui/_windows/_controllers/_release_notes.py:38`(call)、`ui/_windows/_controllers/_release_notes.py:50`(call)、`ui/_windows/_controllers/_release_notes.py:52`(call)
- `DashboardWriteError`（`exceptions/_gui.py:15`）：`ui/_windows/_dashboard.py:58`(raise)
- `FontError`（`exceptions/_gui.py:19`）：`ui/_font.py:51`(ref)、`ui/_font.py:69`(ref)
- `FontMissingError`（`exceptions/_gui.py:27`）：`ui/_font.py:41`(raise)
- `FontLoadError`（`exceptions/_gui.py:31`）：`ui/_font.py:46`(raise)
- `FontRegisterError`（`exceptions/_gui.py:35`）：`ui/_font.py:55`(raise)
- `FontFamilyError`（`exceptions/_gui.py:39`）：`ui/_font.py:50`(raise)
- `GUI_MAP`（`exceptions/_gui.py:43`）：`exceptions/_describe.py:23`(ref)
- `NETWORK_MAP`（`exceptions/_network.py:13`）：`exceptions/_describe.py:24`(ref)
- `PluginsError`（`exceptions/_plugins.py:10`）：`utils/plugin/_register.py:49`(ref)
- `PluginsMissingError`（`exceptions/_plugins.py:14`）：`utils/plugin/_register.py:123`(raise)
- `PluginEntryError`（`exceptions/_plugins.py:20`）：`utils/plugin/_register.py:112`(ref)、`utils/plugin/_register.py:172`(raise)、`utils/plugin/_register.py:175`(raise)
- `PluginMissingError`（`exceptions/_plugins.py:31`）：`utils/plugin/_register.py:106`(call)
- `PluginDependencyError`（`exceptions/_plugins.py:35`）：`utils/plugin/_register.py:106`(call)
- `PluginLoadError`（`exceptions/_plugins.py:39`）：`utils/plugin/_register.py:120`(call)
- `PluginImportError`（`exceptions/_plugins.py:50`）：`utils/plugin/_register.py:112`(ref)、`utils/plugin/_register.py:148`(ref)
- `PluginRoleError`（`exceptions/_plugins.py:60`）：`utils/plugin/_register.py:112`(ref)、`utils/plugin/_register.py:290`(raise)
- `PLUGINS_MAP`（`exceptions/_plugins.py:68`）：`exceptions/_describe.py:25`(ref)
- `VersionError`（`exceptions/_version.py:9`）：`ui/_guide/_versions_task.py:34`(ref)、`ui/_windows/_controllers/_release_notes.py:37`(ref)、`ui/_windows/_controllers/_release_notes.py:51`(ref)
- `RemoteVersionError`（`exceptions/_version.py:13`）：`services/release_feed.py:92`(raise)、`services/release_feed.py:118`(raise)、`services/release_feed.py:120`(raise)、`services/release_feed.py:122`(raise)、`services/release_feed.py:168`(raise)、`services/release_feed.py:179`(raise)、`services/release_feed.py:259`(raise)、`services/release_feed.py:281`(raise)
- `LocalVersionError`（`exceptions/_version.py:21`）：`services/release_feed.py:103`(raise)、`services/release_feed.py:107`(raise)、`services/release_feed.py:110`(raise)
- `NewVersionError`（`exceptions/_version.py:29`）：`services/release_feed.py:283`(raise)、`ui/_windows/_controllers/_release_notes.py:49`(ref)
- `VERSION_MAP`（`exceptions/_version.py:38`）：`exceptions/_describe.py:26`(ref)

### LOG 类

- `BotLogger`（`utils/logger/_enhancer.py:10`）：`utils/logger/__init__.py:28`(ref)、`utils/logger/__init__.py:59`(ref)
- `create_formatter`（`utils/logger/_formatter.py:89`）：`utils/logger/__init__.py:24`(call)、`utils/logger/__init__.py:25`(call)
- `create_file_handler`（`utils/logger/_handler.py:31`）：`utils/logger/__init__.py:80`(call)、`utils/logger/__init__.py:82`(call)
- `GUI_FORMATTER`（`utils/logger/__init__.py:25`）：`ui/_windows/_assembly.py:28`(ref)
- `get_logger`（`utils/logger/__init__.py:54`）：`bot/error_guard.py:41`(call)、`bot/error_guard.py:68`(call)、`bot/_main.py:65`(call)、`bot/_service.py:28`(call)、`bot/_adapter_host/_parts.py:23`(call)、`bot/_managers/_base.py:23`(call)、`bot/_managers/_config_sources.py:22`(call)、`bot/_managers/_manager.py:35`(call)、`ui/_dialogs/_table.py:21`(call)、`ui/_dialogs/_settings/__init__.py:54`(call)、`ui/_primitives/_dialog.py:40`(call)、`ui/_windows/_link_watcher.py:23`(call)、`ui/_windows/_main_window.py:78`(call)、`ui/_windows/_main_window.py:174`(call)、`ui/_windows/_controllers/_base.py:38`(call)、`ui/_windows/_controllers/_decorator.py:13`(call)、`ui/_windows/_controllers/_diagnose.py:27`(call)、`ui/_windows/_controllers/_release_notes.py:22`(call)、`ui/_windows/_controllers/_source_probe.py:32`(call)、`utils/middleware.py:129`(call)、`utils/_config_body.py:23`(call)、`utils/check/_diagnose.py:29`(call)、`utils/check/_verify.py:23`(call)、`utils/config/_io.py:20`(call)、`utils/config/_sources.py:18`(call)、`utils/network/_link.py:24`(call)、`utils/plugin/_manifest.py:39`(call)、`utils/plugin/_register.py:46`(call)

### TOOL 类

- `guard`（`utils/error_guard.py:29`）：`bot/error_guard.py:95`(call)、`ui/_windows/_controllers/_decorator.py:34`(call)、`utils/plugin/_register.py:259`(call)
- `check_external_imports`（`utils/external_scope.py:40`）：`bot/_adapter_host/_parts.py:41`(call)、`utils/plugin/_register.py:145`(call)
- `init_project_files`（`utils/init_files.py:9`）：`bot/_managers/_initialization.py:82`(call)
- `LoggingMiddleware`（`utils/middleware.py:120`）：`bot/_adapter_host/_assembly.py:21`(call)
- `failure_note`（`utils/check/_advice.py:65`）：`bot/_managers/_settings.py:262`(call)、`ui/_windows/_controllers/_source_probe.py:189`(call)、`utils/check/_diagnose.py:111`(call)
- `log_verdict`（`utils/check/_advice.py:78`）：`bot/_managers/_settings.py:167`(call)、`ui/_windows/_controllers/_source_probe.py:193`(call)
- `display_note`（`utils/check/_advice.py:126`）：`ui/_dialogs/_table.py:43`(call)
- `bind_diagnose`（`utils/check/_diagnose.py:42`）：`bot/_main.py:89`(call)
- `run_probe_round`（`utils/check/_verify.py:190`）：`bot/_managers/_settings.py:214`(call)、`ui/_windows/_controllers/_source_probe.py:63`(call)、`utils/check/_diagnose.py:101`(call)
- `local_row`（`utils/check/_verify.py:213`）：`bot/_managers/_settings.py:149`(call)
- `write_text_pair`（`utils/config/_files.py:58`）：`utils/config/__init__.py:155`(call)
- `BaseClient`（`utils/network/_client.py:47`）：`bot/_network_host.py:9`(call)、`utils/network/_github.py:22`(ref)
- `GitClient`（`utils/network/_github.py:22`）：`services/adapter_catalog.py:247`(ref)、`services/release_feed.py:116`(ref)、`services/env_setup/_wheel_fetch.py:140`(ref)
- `opening_rows`（`utils/network/_probe.py:35`）：`bot/_managers/_settings.py:242`(call)、`ui/_windows/_controllers/_source_probe.py:37`(call)、`ui/_windows/_controllers/_source_probe.py:38`(call)、`ui/_windows/_controllers/_source_probe.py:55`(call)、`utils/check/_diagnose.py:89`(call)、`utils/check/_diagnose.py:96`(call)
- `verify_skeleton`（`utils/network/_probe.py:64`）：`ui/_windows/_controllers/_verify.py:94`(call)
- `probe_skeleton`（`utils/network/_probe.py:80`）：`ui/_windows/_controllers/_diagnose.py:119`(call)
- `advice_frame`（`utils/network/_probe.py:88`）：`bot/_managers/_settings.py:258`(call)、`ui/_windows/_controllers/_diagnose.py:70`(call)、`ui/_windows/_controllers/_diagnose.py:168`(call)、`ui/_windows/_controllers/_source_probe.py:80`(call)、`ui/_windows/_controllers/_source_probe.py:187`(call)、`utils/check/_diagnose.py:106`(call)、`utils/check/_diagnose.py:110`(call)
- `is_conclusion`（`utils/network/_probe.py:100`）：`ui/_dialogs/_check.py:243`(call)、`ui/_windows/_controllers/_diagnose.py:146`(call)、`ui/_windows/_controllers/_verify.py:174`(call)
- `detect_system_proxy`（`utils/network/_proxy.py:47`）：`bot/_managers/_settings.py:106`(call)、`ui/_dialogs/_settings/__init__.py:289`(call)、`utils/check/_diagnose.py:58`(call)

### TYPE 类

- `PrincipalRepository`（`core/_repository.py:19`）：`data/_sqlite/_principal.py:15`(ref)
- `TaskRepository`（`core/_repository.py:27`）：`data/_sqlite/_task.py:41`(ref)
- `MediaRepository`（`core/_repository.py:53`）：`data/_sqlite/_media.py:16`(ref)
- `GrantRepository`（`core/_repository.py:69`）：`data/_sqlite/_grant.py:14`(ref)

### CFG 类

- `config_manager`（`utils/config_state.py:120`）：`bot/_managers/_apply.py:143`(ref)、`bot/_managers/_apply.py:206`(ref)、`bot/_managers/_apply.py:227`(ref)、`bot/_managers/_settings.py:79`(ref)、`bot/_managers/_settings.py:100`(ref)、`bot/_managers/_settings.py:101`(ref)、`bot/_managers/_settings.py:133`(ref)、`bot/_managers/_signal.py:75`(ref)、`ui/_windows/_controllers/_save.py:87`(ref)、`ui/_windows/_controllers/_save.py:90`(ref)、`ui/_windows/_controllers/_save.py:96`(ref)、`ui/_windows/_controllers/_save.py:102`(ref)、`ui/_windows/_controllers/_settings.py:146`(ref)、`ui/_windows/_controllers/_settings.py:146`(ref)、`ui/_windows/_controllers/_settings.py:185`(ref)、`ui/_windows/_controllers/_settings.py:186`(ref)、`utils/check/_diagnose.py:51`(ref)、`utils/check/_diagnose.py:52`(ref)
- `config_view`（`utils/config_state.py:123`）：`bot/_managers/_file_apply.py:42`(call)、`bot/_managers/_file_apply.py:70`(call)、`bot/_managers/_initialization.py:91`(call)、`ui/_dialogs/_file/_sync.py:70`(call)、`ui/_dialogs/_settings/_chrome.py:216`(call)、`ui/_windows/_file_reviews.py:104`(call)、`utils/config/__init__.py:193`(call)、`utils/plugin/_register.py:135`(call)
- `ConfigBody`（`utils/_config_body.py:36`）：`utils/config_state.py:58`(ref)
- `changed_items`（`utils/config/_differ.py:18`）：`ui/_windows/_controllers/_save.py:87`(call)、`utils/config/_source.py:39`(call)
- `compare_configs`（`utils/config/_differ.py:36`）：`ui/_windows/_controllers/_save.py:89`(call)、`utils/config/_source.py:55`(call)
- `applied_path`（`utils/config/_files.py:17`）：`utils/config/__init__.py:145`(call)
- `stamp_path`（`utils/config/_files.py:22`）：`utils/config/__init__.py:129`(call)、`utils/config/__init__.py:136`(call)
- `main_text_path`（`utils/config/_files.py:33`）：`utils/config/__init__.py:163`(call)
- `ConfigIO`（`utils/config/_io.py:30`）：`utils/config/__init__.py:88`(call)
- `is_blank`（`utils/config/_models.py:27`）：`utils/config/_validator.py:51`(call)、`utils/config/_validator.py:56`(call)、`utils/config/__init__.py:93`(call)
- `dotted_section`（`utils/config/_models.py:40`）：`utils/config/_sources.py:67`(call)、`utils/config/_sources.py:80`(call)、`utils/config/_sources.py:143`(call)
- `FieldSchema`（`utils/config/_models.py:46`）：`utils/config/_schema.py:33`(call)
- `TabSchema`（`utils/config/_models.py:71`）：`utils/config/_schema.py:22`(call)
- `tabs_by_source`（`utils/config/_models.py:102`）：`utils/config/__init__.py:98`(call)
- `source_values`（`utils/config/_models.py:110`）：`bot/_managers/_settings.py:101`(call)、`ui/_dialogs/_settings/__init__.py:286`(call)、`utils/check/_diagnose.py:52`(call)
- `PendingConfig`（`utils/config/_pending.py:16`）：`utils/config/__init__.py:115`(call)
- `read_pending`（`utils/config/_pending.py:23`）：`utils/config/__init__.py:105`(call)
- `write_pending`（`utils/config/_pending.py:48`）：`utils/config/__init__.py:115`(call)
- `clear_pending`（`utils/config/_pending.py:69`）：`utils/config/__init__.py:120`(call)
- `build_schema`（`utils/config/_schema.py:13`）：`utils/config/__init__.py:202`(call)
- `ProbeRecord`（`utils/config/_source.py:17`）：`bot/_managers/_settings.py:205`(call)、`bot/_managers/_settings.py:231`(call)、`ui/_windows/_controllers/_settings.py:111`(ref)、`ui/_windows/_controllers/_source_probe.py:197`(call)
- `SourceSaveRequest`（`utils/config/_source.py:25`）：`ui/_windows/_controllers/_save.py:211`(call)
- `changed_sources`（`utils/config/_source.py:35`）：`ui/_dialogs/_settings/__init__.py:169`(call)
- `changed_sections`（`utils/config/_source.py:51`）：`ui/_dialogs/_settings/__init__.py:170`(call)
- `merge_source_config`（`utils/config/_source.py:80`）：`bot/_managers/_apply.py:205`(call)、`ui/_dialogs/_settings/__init__.py:180`(call)、`ui/_windows/_controllers/_save.py:101`(call)
- `SourceKind`（`utils/config/_sources.py:21`）：`bot/_managers/_apply.py:53`(ref)、`bot/_managers/_apply.py:160`(ref)、`bot/_managers/_config_sources.py:38`(ref)、`bot/_managers/_config_sources.py:74`(ref)、`bot/_managers/_settings.py:141`(ref)、`bot/_managers/_settings.py:189`(ref)、`utils/check/_diagnose.py:50`(ref)、`utils/plugin/_register.py:134`(ref)
- `SourceEntry`（`utils/config/_sources.py:32`）：`bot/_managers/_config_sources.py:37`(call)、`bot/_managers/_config_sources.py:73`(call)
- `SectionTable`（`utils/config/_sources.py:50`）：`utils/config/__init__.py:171`(call)
- `assemble`（`utils/config/_sources.py:93`）：`utils/config/__init__.py:181`(call)
- `use_plan`（`utils/config/_sources.py:124`）：`utils/config/__init__.py:182`(call)
- `current_plan`（`utils/config/_sources.py:130`）：`ui/_dialogs/_settings/_chrome.py:211`(call)、`ui/_dialogs/_settings/__init__.py:280`(call)、`utils/config_state.py:36`(call)、`utils/config/__init__.py:171`(call)
- `source_identity`（`utils/config/_sources.py:138`）：`bot/_managers/_apply.py:53`(call)、`bot/_managers/_apply.py:158`(call)、`bot/_managers/_initialization.py:90`(call)、`bot/_managers/_settings.py:87`(call)、`bot/_managers/_settings.py:94`(call)、`bot/_managers/_settings.py:144`(call)、`bot/_managers/_settings.py:187`(call)、`utils/check/_diagnose.py:50`(call)、`utils/config/_schema.py:25`(call)、`utils/config/__init__.py:192`(call)、`utils/plugin/_register.py:134`(call)
- `validate_types`（`utils/config/_validator.py:27`）：`bot/_managers/_settings.py:134`(call)、`ui/_windows/_controllers/_save.py:96`(call)、`ui/_windows/_controllers/_settings.py:146`(call)、`utils/check/_verify.py:222`(call)
- `is_filled`（`utils/config/__init__.py:91`）：`ui/_dialogs/_settings/_field.py:127`(call)、`ui/_dialogs/_settings/_field.py:158`(call)、`ui/_dialogs/_settings/_field.py:160`(call)、`ui/_dialogs/_settings/_field.py:200`(call)、`utils/config_state.py:102`(call)
- `group_tabs_by_source`（`utils/config/__init__.py:96`）：`ui/_dialogs/_settings/_chrome.py:133`(call)、`ui/_dialogs/_settings/__init__.py:100`(call)
- `load_pending`（`utils/config/__init__.py:101`）：`bot/_managers/_apply.py:86`(call)、`bot/_managers/_apply.py:236`(call)、`bot/_managers/_pending_flow.py:29`(call)
- `save_pending`（`utils/config/__init__.py:111`）：`bot/_managers/_pending_flow.py:40`(call)、`bot/_managers/_pending_flow.py:51`(call)
- `discard_pending`（`utils/config/__init__.py:118`）：`bot/_managers/_pending_flow.py:44`(call)、`bot/_managers/_pending_flow.py:49`(call)
- `read_template_stamp`（`utils/config/__init__.py:123`）：`bot/_managers/_initialization.py:110`(call)
- `write_template_stamp`（`utils/config/__init__.py:134`）：`utils/_config_body.py:101`(call)
- `read_applied_text`（`utils/config/__init__.py:139`）：`utils/_config_body.py:63`(call)
- `write_config_text`（`utils/config/__init__.py:150`）：`utils/_config_body.py:92`(call)、`utils/_config_body.py:115`(call)、`utils/_config_body.py:117`(call)
- `main_config_path`（`utils/config/__init__.py:158`）：`utils/_config_body.py:139`(call)
- `ensure_config`（`utils/config/__init__.py:174`）：`bot/_managers/_settings.py:78`(call)
- `ensure_source_files`（`utils/config/__init__.py:187`）：`bot/_managers/_apply.py:228`(call)、`bot/_managers/_settings.py:80`(call)
- `get_schema`（`utils/config/__init__.py:200`）：`bot/_managers/_settings.py:132`(call)、`utils/config_state.py:40`(call)
- `load_config`（`utils/config/__init__.py:205`）：`bot/_managers/_apply.py:206`(call)、`bot/_managers/_settings.py:79`(call)、`bot/_managers/_signal.py:75`(call)
- `save_config`（`utils/config/__init__.py:210`）：`bot/_managers/_apply.py:212`(call)

### PATH 类

- `PROFILE_DIR`（`utils/paths.py:17`）：`utils/plugin/_manifest.py:219`(ref)
- `PLATFORM`（`utils/paths.py:24`）：`bot/_main.py:83`(ref)、`bot/_managers/_apply.py:51`(ref)、`bot/_managers/_apply.py:53`(ref)、`bot/_managers/_config_sources.py:36`(ref)、`bot/_managers/_config_sources.py:39`(ref)、`bot/_managers/_service.py:126`(ref)、`utils/check/_diagnose.py:50`(ref)
- `CONFIG_DIR`（`utils/paths.py:26`）：`utils/config/_files.py:30`(ref)、`utils/config/_files.py:41`(ref)、`utils/config/_pending.py:12`(ref)
- `CONFIG_FILE`（`utils/paths.py:27`）：`utils/config/__init__.py:88`(ref)、`utils/config/__init__.py:183`(ref)
- `HELP_IMAGE`（`utils/paths.py:30`）：`bot/_paths_host.py:13`(ref)、`bot/_paths_host.py:15`(ref)
- `AI_SESSION_DB`（`utils/paths.py:33`）：`bot/_managers/_initialization.py:152`(ref)
- `DB_DIR`（`utils/paths.py:36`）：`utils/init_files.py:11`(ref)
- `DB_FILE`（`utils/paths.py:37`）：`bot/_access_host.py:22`(ref)、`bot/_managers/_initialization.py:144`(ref)、`bot/_managers/_initialization.py:146`(ref)、`bot/_managers/_service.py:83`(ref)
- `DB_BACKUP_DIR`（`utils/paths.py:38`）：`bot/_managers/_initialization.py:146`(ref)、`utils/init_files.py:11`(ref)
- `LOGS_DIR`（`utils/paths.py:41`）：`ui/_windows/_controllers/_system.py:28`(ref)
- `BOT_LOG`（`utils/paths.py:42`）：`utils/logger/__init__.py:80`(ref)
- `DEBUG_LOG`（`utils/paths.py:43`）：`utils/logger/__init__.py:82`(ref)
- `CHECKING`（`utils/network/_probe.py:14`）：`ui/_dialogs/_table.py:31`(ref)、`ui/_dialogs/_table.py:92`(ref)、`ui/_dialogs/_table.py:108`(ref)、`ui/_dialogs/_table.py:114`(ref)、`ui/_dialogs/_table.py:132`(ref)、`ui/_dialogs/_table.py:149`(ref)、`utils/check/_verify.py:103`(ref)
- `RowId`（`utils/network/_probe.py:17`）：`utils/check/_verify.py:224`(ref)
- `FrameKey`（`utils/network/_probe.py:27`）：`bot/_managers/_settings.py:242`(ref)、`bot/_managers/_settings.py:244`(ref)、`ui/_dialogs/_check.py:240`(ref)、`ui/_dialogs/_check.py:241`(ref)、`ui/_dialogs/_table.py:104`(ref)、`ui/_dialogs/_table.py:105`(ref)、`ui/_windows/_controllers/_diagnose.py:145`(ref)、`ui/_windows/_controllers/_source_probe.py:68`(ref)、`ui/_windows/_controllers/_source_probe.py:69`(ref)、`utils/check/_diagnose.py:89`(ref)、`utils/check/_diagnose.py:96`(ref)、`utils/check/_diagnose.py:97`(ref)、`utils/check/_diagnose.py:113`(ref)

### TASK 类

- `start_warmup`（`bootstrap/_warmup.py:39`）：`bootstrap/_slot.py:280`(call)
- `register_lifecycle`（`utils/lifecycle.py:32`）：`bot/_service.py:76`(call)、`bot/_service.py:137`(call)、`bot/_managers/_initialization.py:145`(call)
- `unregister_lifecycle`（`utils/lifecycle.py:42`）：`bot/_service.py:157`(call)、`bot/_service.py:158`(call)
- `shutdown_all`（`utils/lifecycle.py:48`）：`bot/_main.py:270`(call)
- `link_report`（`utils/network/_link.py:137`）：`bot/_service.py:95`(ref)、`bot/_service.py:124`(ref)、`bot/_managers/_apply.py:260`(ref)、`bot/_managers/_settings.py:202`(ref)、`ui/_windows/_link_watcher.py:52`(ref)

### PLUGIN 类

- `plugin_code_dir`（`utils/plugin/_manifest.py:172`）：`bot/_managers/_config_sources.py:63`(call)、`utils/plugin/_register.py:135`(call)
- `instance_enabled_manifests`（`utils/plugin/_manifest.py:214`）：`bot/_catalog_host.py:9`(ref)、`bot/_managers/_apply.py:180`(call)、`bot/_managers/_config_sources.py:55`(call)、`utils/plugin/_register.py:277`(call)
- `register_plugins`（`utils/plugin/_register.py:54`）：`bot/_adapter_host/_assembly.py:23`(call)
- `bind_plugin_config`（`utils/plugin/_register.py:127`）：`bot/_managers/_apply.py:182`(call)、`bot/_managers/_config_sources.py:57`(call)

### OTHER 类

- `main`（`bootstrap/_slot.py:225`）：`bootstrap/__main__.py:11`(call)

## 四、重复候选

先做规范化精确比对（去 docstring、去注解），再人工看近似。

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | TOOL | `_never_stop` src/utils/check/_diagnose.py:32 | `_never_stop` src/utils/check/_verify.py:32 | 函数体均为 return False，规范化后完全相同 | D0 | src/utils/check/_verify.py | 高 |
| C-02 | TOOL | `_quoted_str` src/utils/config/_io.py:168 | `_str` src/system/migrations/_toml.py:90 | 逐行相同：TOML basic string 转义加引号 | D0 | src/system（跨包需分层核验） | 高 |
| C-03 | TOOL | `_quoted_key` src/utils/config/_io.py:163 | `_key` src/system/migrations/_toml.py:86 | BARE_KEY 判定后转义，仅被调函数名不同 | D1 | src/system（跨包） | 中 |
| C-04 | OTHER | `__getattr__` src/utils/network/__init__.py:47 | `__getattr__` src/ui/__init__.py:51 | 逐行相同：查表 importlib 懒代发 | D2 | 抽公共助手（跨包） | 中 |
| C-05 | TYPE | `T` src/utils/config_state.py:22 | `T` src/utils/error_guard.py:15 | 同名 TypeVar，用途不同 | D4 | 不并 | — |

### D3 边界副本（单列）


本体与 SDK/TG 两侧各留一份，跨打包边界，只记数不计可合并。已逐字核验：

- **C-06**（D3）：A=`_text_of` src/utils/error_guard.py:24；B=`_text_of` finshin/sdk/src/_error_guard.py:24。证据：函数体完全相同（stage(*args) if callable(stage) else stage）。建议：各自打包内保留，不并。
- **C-07**（D3）：A=`write_text_atomic` src/system/atomic_write.py:13；B=`write_text_atomic` finshin/sdk/src/_atomic_write.py:13。证据：函数体与 docstring 完全相同；本体定义属 05 块。建议：各自打包内保留，不并。
- **C-08**（D3）：A=`write_bytes_atomic` src/system/atomic_write.py:21；B=`write_bytes_atomic` finshin/sdk/src/_atomic_write.py:21。证据：函数体与 docstring 完全相同；本体定义属 05 块。建议：各自打包内保留，不并。
- **C-09**（D3）：A=`_discard` src/system/atomic_write.py:47；B=`_discard` finshin/sdk/src/_atomic_write.py:47。证据：函数体与 docstring 完全相同；本体定义属 05 块。建议：各自打包内保留，不并。
- **C-10**（D3）：A=`lines_digest` src/system/digest.py:36；B=`lines_digest` finshin/sdk/src/_digest.py:19。证据：函数体完全相同；本体定义属 05 块。建议：各自打包内保留，不并。
- **C-11**（D3）：A=`describe_error` src/exceptions/_describe.py:31；B=`_describe` finshin/adapter/tg/src/_probe.py:63。证据：沿 MRO 查 _TEXTS 加 format 回退，逻辑逐行相同。建议：各自打包内保留，不并。

### D4 同字面不同义（单列）

- **C-12**：异常空类 src/exceptions/_adapter.py:9 等对 src/exceptions/_config.py:14 等；30 余个空类去 docstring 后规范化同体，属去 docstring 造成的假重复，语义为不同异常族。
- **C-13**：`RemoteVersionError` src/exceptions/_version.py:13 对 `LocalVersionError` src/exceptions/_version.py:21；两者 __init__(self,msg) 体相同，远程与本地语义不同。
- **C-14**：`_text_of` src/utils/error_guard.py:24 对 `_text_of` src/services/adapter_catalog.py:79；同名但签名 (dict,_RowKey)，语义不同。
- **C-15**：`RowId.LOCAL="local"` src/utils/network/_probe.py:23 对 `LOCAL="local"` src/services/env_setup/platform_rows.py:55、platform_state.py:47；同字面 local，分属进度行 id 与组件档位/版本来源两套协议。
- **C-16**：`_CONNECT_TIMEOUT=10.0` src/utils/network/_client.py:23 对 `_CONNECT_TIMEOUT=2.0` src/utils/network/_github.py:18；同名不同值不同用途，通用读超时与 GitHub 建连超时。
- **C-17**：config.toml 于 src/utils/paths.py:27 对 `_CONFIG_NAME="config.toml"` src/system/migrations/_runner.py:26；一处为实例路径常量，一处为迁移脚本自读名，跨层。
- **C-18**：`AI_SESSION_DB` src/utils/paths.py:33 对 data_dir/db/sessions.db src/bundled/ai/_config.py:329；注释写明宿主与插件各拼同一条路径，刻意双拼。

## 五、孤儿候选

生产码（含 devtools/_style_checks 与顶层闸门脚本）与 SDK/TG 均无引用；逐条核完 **无真孤儿**。

边界观察项（类型注解/协议入口不计消费，单列不硬判）：

| 对象 | 文件:行 | 为何不判孤儿 |
| :--- | :--- | :--- |
| `_ConfigStore` | src/utils/_config_body.py:26 | Protocol，仅以字符串注解 _manager 使用 |
| `_EmitCallback` | src/utils/check/_verify.py:28 | 类型别名，仅函数注解 |
| `_StopCheckCallback` | src/utils/check/_verify.py:29 | 类型别名，仅函数注解 |
| `_LType` | src/utils/config/_differ.py:10 | 类型别名，仅局部变量注解 |
| `AppConfigData`/`AppSchema`/`NotesBySection`/`SectionNotes` | src/utils/config/_models.py:15-24 | 类型别名，注解消费 |
| `P`/`T`/`_Report`/`_Stage` | src/utils/error_guard.py:14-21 | 泛型参数与注解别名 |
| `_LifecycleType`/`_TargetType` | src/utils/lifecycle.py:13-14 | 类型别名，仅注解 |
| `_PluginRoot`/`_PluginReport` | src/utils/plugin/_manifest.py:42、_register.py:49 | 类型别名，仅注解 |
| `__getattr__` | src/utils/network/__init__.py:47 | PEP562 模块钩子，解释器按属性访问调用 |

## 六、本块计数

### 定义数按类别

| 类别 | 定义数 |
| :--- | :--- |
| EX | 38 |
| LOG | 36 |
| MSG | 9 |
| TOOL | 69 |
| TYPE | 22 |
| CFG | 81 |
| PATH | 21 |
| TASK | 25 |
| PLUGIN | 30 |
| OTHER | 8 |
| 合计 | 339 |

### 调用点数按类别

| 类别 | 调用点 |
| :--- | :--- |
| EX | 68 |
| LOG | 35 |
| TOOL | 45 |
| TYPE | 4 |
| CFG | 125 |
| PATH | 47 |
| TASK | 12 |
| PLUGIN | 9 |
| OTHER | 1 |
| 合计 | 346 |

### 候选数

- D0：2（C-01、C-02）
- D1：1（C-03）
- D2：1（C-04）
- D3：6（C-06 至 C-11）
- D4：7（C-05、C-12 至 C-18）
- 可合并（D0-D2 且同层同包）：仅 C-01；C-02/C-03 同体但跨 system 包，不列可合并。

### 观察

- 异常文案映射 7 张表（ADAPTER/CONFIG/CONNECTIVITY/GUI/NETWORK/PLUGINS/VERSION）结构一致，键均为异常类；_describe.py 已合成单张 _TEXTS，属单源设计非重复。
- 异常空类规范化同体为去 docstring 假重复（C-12），按语义分族不动。
- `_CAUSE_LIMITED`/`_CAUSE_MISSING`（src/utils/network/_client.py:31-32）是用户可见中文句，嵌在 TOOL 内未归 MSG，属口径边界观察。
- LinkStatus 的 timer_text/span_text 与 _timer_of/_span_of 生成界面短串，方法不进账；文案重复另需从方法层扫。
- 消费最密：get_logger 28、config_manager 18、describe_error 12、source_identity 11、config_view 8。
- C-07 至 C-10 的 src/system 本体定义不属本块账，按任务要求核验后记 D3，汇总勿重复计。
- MSG 9 个均为 src/utils/middleware.py 内部标签常量，无跨文件消费，故第三节无 MSG 段；BTN/UI/MIGRATE 本块定义数为 0。
