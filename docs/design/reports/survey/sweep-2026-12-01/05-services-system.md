状态：待施工

# 05 服务层与系统层

> 调查窗 05，只读。范围：`src/services`、`src/system` 下全部 `.py` 生产文件，排除 `__pycache__`、测试、生成物。计数口径、类别代号、D0-D4 判定照 `00-统计方案.md`。

## 一、范围与基数

| 文件 | 行数 | 定义 |
| :--- | ---: | ---: |
| `src/services/__init__.py` | 1 | 0 |
| `src/services/adapter_catalog.py` | 249 | 22 |
| `src/services/adapter_credential.py` | 30 | 1 |
| `src/services/adapter_manifest.py` | 258 | 17 |
| `src/services/env_setup/__init__.py` | 4 | 0 |
| `src/services/env_setup/_wheel_fetch.py` | 160 | 11 |
| `src/services/env_setup/_wheel_install.py` | 147 | 4 |
| `src/services/env_setup/assets.py` | 87 | 5 |
| `src/services/env_setup/deps_install.py` | 188 | 8 |
| `src/services/env_setup/deps_keep.py` | 111 | 8 |
| `src/services/env_setup/deps_manifest.py` | 173 | 11 |
| `src/services/env_setup/deps_startup.py` | 83 | 3 |
| `src/services/env_setup/platform_apply.py` | 109 | 4 |
| `src/services/env_setup/platform_rows.py` | 254 | 16 |
| `src/services/env_setup/platform_state.py` | 182 | 10 |
| `src/services/env_setup/subprocess_ops.py` | 243 | 18 |
| `src/services/env_setup/toolchain.py` | 91 | 19 |
| `src/services/profile_store.py` | 138 | 10 |
| `src/services/release_feed.py` | 285 | 30 |
| `src/services/tasks/__init__.py` | 7 | 0 |
| `src/services/tasks/_ledger.py` | 140 | 1 |
| `src/services/tasks/_queue.py` | 64 | 1 |
| `src/services/tasks/_service.py` | 158 | 5 |
| `src/system/__init__.py` | 7 | 0 |
| `src/system/app_identity.py` | 23 | 3 |
| `src/system/atomic_write.py` | 55 | 3 |
| `src/system/digest.py` | 41 | 5 |
| `src/system/distributions.py` | 82 | 10 |
| `src/system/instance_lock.py` | 109 | 17 |
| `src/system/links.py` | 48 | 5 |
| `src/system/migrations/_0001_old_layout.py` | 208 | 17 |
| `src/system/migrations/_0002_ai_layout.py` | 339 | 31 |
| `src/system/migrations/_0003_data_layout.py` | 139 | 17 |
| `src/system/migrations/__init__.py` | 9 | 0 |
| `src/system/migrations/_runner.py` | 151 | 13 |
| `src/system/migrations/_toml.py` | 100 | 7 |
| `src/system/module_mount.py` | 39 | 2 |
| `src/system/native_dialog.py` | 29 | 4 |
| `src/system/plugin_declaration.py` | 313 | 14 |
| `src/system/plugin_roster.py` | 83 | 7 |
| `src/system/plugin_state.py` | 83 | 7 |
| `src/system/proc.py` | 44 | 3 |
| `src/system/profile_env.py` | 139 | 22 |
| `src/system/registry.py` | 39 | 5 |
| `src/system/shell.py` | 100 | 12 |
| `src/system/startup_guard.py` | 24 | 3 |
| `src/system/toml_read.py` | 21 | 1 |
| `src/system/toml_syntax.py` | 21 | 2 |
| `src/system/tool_settings.py` | 70 | 8 |
| `src/system/versions.py` | 57 | 4 |
| **合计** | **5535** | **426** |

- 文件 50 只、行 5535、顶层定义 426 条；枚举成员计入所在行，方法不进定义账。
- 跨文件使用点 466 条（调用 274、引用 120、实例化 3、类型注解 69）；被用对象 158 只，其中 153 只有非注解使用点。
- 方向一：本块定义被块外消费 206 点、101 只对象，集中在 `src/ui`、`src/utils`、`src/bot`、`src/bootstrap`；`get_profile` 11、`ComponentRow` 11、`GITHUB` 7、`BUNDLED_PLUGINS_PKG` 7 最多。
- 方向二：本块代码外引块外对象 68 点、8 只：`CatalogMessage` 19、`PlatformMessage` 13、`PluginMessage` 13、`VersionMessage` 9（作异常构造参数引用）、`RemoteVersionError` 8（抛出）、`LocalVersionError` 3（抛出）、`describe_error` 2（raise 表达式中调用）、`NewVersionError` 1；这些定义不在本块，只记调用。
- 未覆盖项见第六段末尾。

## 二、定义账

字段：类别 / 对象 / 文件:行 / 类型 / 公开度 / 同文件·跨文件引用数 / 备注。`自引` 是同一文件内的业务调用或引用，不含定义行本身。

| # | 类别 | 对象 | 文件:行 | 类型 | 公开度 | 自引/跨文件 | 备注 |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | CFG | `_TIMEOUT` | `src/services/adapter_catalog.py:18` | const | 模块级私 | 1 / 0 |  |
| 2 | CFG | `_SHA256_LENGTH` | `src/services/adapter_catalog.py:19` | const | 模块级私 | 1 / 0 |  |
| 3 | CFG | `_HEX_DIGITS` | `src/services/adapter_catalog.py:20` | const | 模块级私 | 1 / 0 |  |
| 4 | CFG | `_SECTION_SDK` | `src/services/adapter_catalog.py:23` | const | 模块级私 | 1 / 0 |  |
| 5 | CFG | `_SECTION_ADAPTER` | `src/services/adapter_catalog.py:24` | const | 模块级私 | 1 / 0 |  |
| 6 | TYPE | `_RowKey` | `src/services/adapter_catalog.py:27` | class | 私有 | 25 / 0 | enum，7 成员 |
| 7 | CFG | `_RELEASE_KEYS` | `src/services/adapter_catalog.py:43` | const | 模块级私 | 2 / 0 |  |
| 8 | CFG | `_ADAPTER_KEYS` | `src/services/adapter_catalog.py:44` | const | 模块级私 | 1 / 0 |  |
| 9 | CFG | `_VERSION_KEYS` | `src/services/adapter_catalog.py:45` | const | 模块级私 | 1 / 0 |  |
| 10 | TYPE | `ReleaseRow` | `src/services/adapter_catalog.py:49` | class | 公开 | 12 / 18 | dataclass |
| 11 | TYPE | `Catalog` | `src/services/adapter_catalog.py:67` | class | 公开 | 4 / 5 | dataclass |
| 12 | OTHER | `_text_of` | `src/services/adapter_catalog.py:79` | def | 私有 | 14 / 0 |  |
| 13 | TOOL | `_is_sha` | `src/services/adapter_catalog.py:88` | def | 私有 | 1 / 0 |  |
| 14 | MSG | `_row_note` | `src/services/adapter_catalog.py:93` | def | 私有 | 3 / 0 | 行备注文案 |
| 15 | TOOL | `_build_row` | `src/services/adapter_catalog.py:115` | def | 私有 | 2 / 0 |  |
| 16 | TOOL | `_older_rows` | `src/services/adapter_catalog.py:131` | def | 私有 | 1 / 0 |  |
| 17 | TOOL | `_version_row` | `src/services/adapter_catalog.py:152` | def | 私有 | 1 / 0 |  |
| 18 | TOOL | `_platform_of` | `src/services/adapter_catalog.py:169` | def | 私有 | 1 / 0 |  |
| 19 | TOOL | `_read_sdk` | `src/services/adapter_catalog.py:177` | def | 私有 | 1 / 0 |  |
| 20 | TOOL | `_read_adapters` | `src/services/adapter_catalog.py:189` | def | 私有 | 1 / 0 |  |
| 21 | TOOL | `_parse` | `src/services/adapter_catalog.py:226` | def | 私有 | 1 / 0 |  |
| 22 | TOOL | `load_catalog` | `src/services/adapter_catalog.py:242` | async def | 公开 | 0 / 1 |  |
| 23 | TOOL | `credential_of` | `src/services/adapter_credential.py:15` | def | 公开 | 0 / 2 |  |
| 24 | PATH | `_ADAPTERS_DIR` | `src/services/adapter_manifest.py:28` | const | 模块级私 | 1 / 0 |  |
| 25 | CFG | `_ENTRY_SEP` | `src/services/adapter_manifest.py:31` | const | 模块级私 | 1 / 0 |  |
| 26 | TOOL | `load_adapter_manifests` | `src/services/adapter_manifest.py:34` | def | 公开 | 1 / 5 |  |
| 27 | TOOL | `tree_distributions` | `src/services/adapter_manifest.py:49` | def | 公开 | 0 / 1 |  |
| 28 | TOOL | `adapter_deps_union` | `src/services/adapter_manifest.py:58` | def | 公开 | 0 / 1 |  |
| 29 | TOOL | `installed_adapter_pins` | `src/services/adapter_manifest.py:72` | def | 公开 | 0 / 1 |  |
| 30 | TOOL | `_excluded` | `src/services/adapter_manifest.py:89` | def | 私有 | 1 / 0 |  |
| 31 | PATH | `_adapters_dir` | `src/services/adapter_manifest.py:97` | def | 私有 | 1 / 0 |  |
| 32 | TOOL | `_scan_dirs` | `src/services/adapter_manifest.py:106` | def | 私有 | 2 / 0 |  |
| 33 | TOOL | `_read_dir` | `src/services/adapter_manifest.py:121` | def | 私有 | 1 / 0 |  |
| 34 | TOOL | `_project_name` | `src/services/adapter_manifest.py:159` | def | 私有 | 1 / 0 |  |
| 35 | TOOL | `_entry_module` | `src/services/adapter_manifest.py:169` | def | 私有 | 1 / 0 |  |
| 36 | TOOL | `_from_installed` | `src/services/adapter_manifest.py:192` | def | 私有 | 1 / 0 |  |
| 37 | TYPE | `InstalledAdapter` | `src/services/adapter_manifest.py:211` | class | 公开 | 3 / 2 | dataclass |
| 38 | TOOL | `installed_adapters` | `src/services/adapter_manifest.py:224` | def | 公开 | 1 / 2 |  |
| 39 | TOOL | `_installed_points` | `src/services/adapter_manifest.py:248` | def | 私有 | 2 / 0 |  |
| 40 | TOOL | `_platform_of` | `src/services/adapter_manifest.py:253` | def | 私有 | 2 / 0 |  |
| 41 | PATH | `_WHEEL_SUFFIX` | `src/services/env_setup/_wheel_fetch.py:25` | const | 模块级私 | 1 / 0 |  |
| 42 | PATH | `_PART_SUFFIX` | `src/services/env_setup/_wheel_fetch.py:26` | const | 模块级私 | 1 / 0 |  |
| 43 | CFG | `_TIMEOUT_DOWNLOAD` | `src/services/env_setup/_wheel_fetch.py:28` | const | 模块级私 | 1 / 0 |  |
| 44 | PATH | `_INDEX_NAME` | `src/services/env_setup/_wheel_fetch.py:31` | const | 模块级私 | 2 / 0 |  |
| 45 | TYPE | `_DownloadOutcome` | `src/services/env_setup/_wheel_fetch.py:35` | class | 私有 | 5 / 0 | dataclass |
| 46 | TOOL | `_file_name_of` | `src/services/env_setup/_wheel_fetch.py:47` | def | 私有 | 2 / 0 |  |
| 47 | TOOL | `_recorded_digests` | `src/services/env_setup/_wheel_fetch.py:58` | def | 私有 | 1 / 0 |  |
| 48 | TOOL | `_record_digest` | `src/services/env_setup/_wheel_fetch.py:80` | def | 私有 | 2 / 0 |  |
| 49 | TOOL | `is_cached` | `src/services/env_setup/_wheel_fetch.py:99` | def | 公开 | 1 / 2 |  |
| 50 | TOOL | `_reject` | `src/services/env_setup/_wheel_fetch.py:109` | def | 私有 | 2 / 0 |  |
| 51 | TOOL | `download_release` | `src/services/env_setup/_wheel_fetch.py:118` | async def | 公开 | 0 / 1 |  |
| 52 | TYPE | `WheelFile` | `src/services/env_setup/_wheel_install.py:24` | class | 公开 | 2 / 2 | dataclass |
| 53 | TOOL | `_install_flags` | `src/services/env_setup/_wheel_install.py:35` | def | 私有 | 2 / 0 |  |
| 54 | TOOL | `install_releases` | `src/services/env_setup/_wheel_install.py:53` | def | 公开 | 0 / 1 |  |
| 55 | TOOL | `sdk_requires` | `src/services/env_setup/_wheel_install.py:120` | def | 公开 | 0 / 1 |  |
| 56 | CFG | `_LOCATION_MARK` | `src/services/env_setup/assets.py:23` | const | 模块级私 | 2 / 0 |  |
| 57 | TOOL | `_install_dirs` | `src/services/env_setup/assets.py:26` | def | 私有 | 1 / 0 |  |
| 58 | TOOL | `is_asset_installed` | `src/services/env_setup/assets.py:39` | def | 公开 | 0 / 1 |  |
| 59 | TOOL | `install_assets` | `src/services/env_setup/assets.py:52` | def | 公开 | 0 / 1 |  |
| 60 | TOOL | `_install_argv` | `src/services/env_setup/assets.py:78` | def | 私有 | 1 / 0 |  |
| 61 | CFG | `_REQUIREMENTS_IN` | `src/services/env_setup/deps_install.py:28` | const | 模块级私 | 1 / 0 |  |
| 62 | CFG | `_REQUIREMENTS_LOCK` | `src/services/env_setup/deps_install.py:29` | const | 模块级私 | 1 / 0 |  |
| 63 | TOOL | `remove_distributions` | `src/services/env_setup/deps_install.py:32` | def | 公开 | 0 / 1 |  |
| 64 | TOOL | `install_deps` | `src/services/env_setup/deps_install.py:61` | def | 公开 | 0 / 2 |  |
| 65 | TOOL | `_installed_dev_pins` | `src/services/env_setup/deps_install.py:94` | def | 私有 | 1 / 0 |  |
| 66 | TOOL | `_interpreter_pins` | `src/services/env_setup/deps_install.py:102` | def | 私有 | 1 / 0 |  |
| 67 | TOOL | `_editable_project_pin` | `src/services/env_setup/deps_install.py:117` | def | 私有 | 1 / 0 |  |
| 68 | TOOL | `sync_env` | `src/services/env_setup/deps_install.py:133` | def | 公开 | 0 / 1 |  |
| 69 | TOOL | `keep_plan` | `src/services/env_setup/deps_keep.py:19` | def | 公开 | 1 / 1 |  |
| 70 | TOOL | `keep_union` | `src/services/env_setup/deps_keep.py:30` | def | 公开 | 0 / 2 |  |
| 71 | TOOL | `dev_dependencies` | `src/services/env_setup/deps_keep.py:35` | def | 公开 | 0 / 1 |  |
| 72 | TOOL | `_keep_sources` | `src/services/env_setup/deps_keep.py:46` | def | 私有 | 1 / 0 |  |
| 73 | TOOL | `_installed_sdk_pin` | `src/services/env_setup/deps_keep.py:57` | def | 私有 | 1 / 0 |  |
| 74 | TOOL | `_core_dependencies` | `src/services/env_setup/deps_keep.py:66` | def | 私有 | 1 / 0 |  |
| 75 | TOOL | `_merge_keep` | `src/services/env_setup/deps_keep.py:75` | def | 私有 | 1 / 0 |  |
| 76 | TOOL | `_enabled_deps_union` | `src/services/env_setup/deps_keep.py:94` | def | 私有 | 1 / 0 |  |
| 77 | CFG | `_PIN_SPLIT` | `src/services/env_setup/deps_manifest.py:28` | const | 模块级私 | 1 / 0 |  |
| 78 | TYPE | `_PluginRoot` | `src/services/env_setup/deps_manifest.py:31` | const | 模块级私 | 2 / 0 |  |
| 79 | TOOL | `plugins_roots` | `src/services/env_setup/deps_manifest.py:34` | def | 公开 | 1 / 5 |  |
| 80 | TOOL | `_scan_rows` | `src/services/env_setup/deps_manifest.py:55` | def | 私有 | 2 / 0 |  |
| 81 | TOOL | `load_manifests` | `src/services/env_setup/deps_manifest.py:84` | def | 公开 | 1 / 5 |  |
| 82 | TOOL | `shadowed_manifests` | `src/services/env_setup/deps_manifest.py:97` | def | 公开 | 0 / 1 |  |
| 83 | TOOL | `catalog_digest` | `src/services/env_setup/deps_manifest.py:116` | def | 公开 | 1 / 2 |  |
| 84 | TOOL | `_sort_key` | `src/services/env_setup/deps_manifest.py:131` | def | 私有 | 1 / 0 |  |
| 85 | TOOL | `_pinyin_key` | `src/services/env_setup/deps_manifest.py:147` | def | 私有 | 1 / 0 |  |
| 86 | TOOL | `panel_needed` | `src/services/env_setup/deps_manifest.py:157` | def | 公开 | 0 / 1 |  |
| 87 | TOOL | `top_package_name` | `src/services/env_setup/deps_manifest.py:171` | def | 公开 | 0 / 6 |  |
| 88 | TOOL | `missing_global` | `src/services/env_setup/deps_startup.py:26` | def | 公开 | 0 / 1 |  |
| 89 | TOOL | `target_manifests` | `src/services/env_setup/deps_startup.py:34` | def | 公开 | 0 / 1 |  |
| 90 | TOOL | `disable_failed` | `src/services/env_setup/deps_startup.py:51` | def | 公开 | 0 / 1 |  |
| 91 | TOOL | `instances_of` | `src/services/env_setup/platform_apply.py:28` | def | 公开 | 0 / 1 |  |
| 92 | TOOL | `uninstall_names` | `src/services/env_setup/platform_apply.py:40` | def | 公开 | 0 / 1 |  |
| 93 | TOOL | `apply_updates` | `src/services/env_setup/platform_apply.py:59` | async def | 公开 | 0 / 1 |  |
| 94 | TOOL | `_sdk_gap` | `src/services/env_setup/platform_apply.py:85` | def | 私有 | 1 / 0 |  |
| 95 | CFG | `_SDK_CODE` | `src/services/env_setup/platform_rows.py:26` | const | 模块级私 | 4 / 0 |  |
| 96 | PATH | `_SDK_TREE_DIR` | `src/services/env_setup/platform_rows.py:29` | const | 模块级私 | 1 / 0 |  |
| 97 | TYPE | `ComponentSource` | `src/services/env_setup/platform_rows.py:32` | class | 公开 | 9 / 8 | enum，4 成员 |
| 98 | TYPE | `ComponentBucket` | `src/services/env_setup/platform_rows.py:47` | class | 公开 | 8 / 5 | enum，3 成员 |
| 99 | TYPE | `ComponentRow` | `src/services/env_setup/platform_rows.py:61` | class | 公开 | 4 / 21 | dataclass |
| 100 | TOOL | `component_rows` | `src/services/env_setup/platform_rows.py:78` | def | 公开 | 0 / 1 |  |
| 101 | TOOL | `present_platforms` | `src/services/env_setup/platform_rows.py:86` | def | 公开 | 0 / 1 |  |
| 102 | TOOL | `_rows` | `src/services/env_setup/platform_rows.py:97` | def | 私有 | 2 / 0 |  |
| 103 | TOOL | `_sdk_tree_name` | `src/services/env_setup/platform_rows.py:139` | def | 私有 | 1 / 0 |  |
| 104 | TOOL | `_distribution_name` | `src/services/env_setup/platform_rows.py:147` | def | 私有 | 1 / 0 |  |
| 105 | TOOL | `_row` | `src/services/env_setup/platform_rows.py:162` | def | 私有 | 2 / 0 |  |
| 106 | TOOL | `_bucket_of` | `src/services/env_setup/platform_rows.py:185` | def | 私有 | 1 / 0 |  |
| 107 | TOOL | `_source_of` | `src/services/env_setup/platform_rows.py:213` | def | 私有 | 2 / 0 |  |
| 108 | TOOL | `_releases_by_code` | `src/services/env_setup/platform_rows.py:228` | def | 私有 | 1 / 0 |  |
| 109 | TOOL | `_installed_by_platform` | `src/services/env_setup/platform_rows.py:242` | def | 私有 | 1 / 0 |  |
| 110 | TOOL | `_declared_requires` | `src/services/env_setup/platform_rows.py:247` | def | 私有 | 1 / 0 |  |
| 111 | TYPE | `InstallOrigin` | `src/services/env_setup/platform_state.py:23` | class | 公开 | 5 / 4 | enum，4 成员 |
| 112 | TYPE | `VersionState` | `src/services/env_setup/platform_state.py:38` | class | 公开 | 5 / 5 | enum，3 成员 |
| 113 | TYPE | `VersionEntry` | `src/services/env_setup/platform_state.py:52` | class | 公开 | 2 / 2 | dataclass |
| 114 | TOOL | `update_targets` | `src/services/env_setup/platform_state.py:62` | def | 公开 | 0 / 2 |  |
| 115 | TOOL | `update_target` | `src/services/env_setup/platform_state.py:80` | def | 公开 | 2 / 1 |  |
| 116 | TOOL | `release_blocked` | `src/services/env_setup/platform_state.py:92` | def | 公开 | 1 / 1 |  |
| 117 | TOOL | `source_origin` | `src/services/env_setup/platform_state.py:114` | def | 公开 | 0 / 1 |  |
| 118 | TOOL | `version_entries` | `src/services/env_setup/platform_state.py:133` | def | 公开 | 0 / 1 |  |
| 119 | TOOL | `_version_state` | `src/services/env_setup/platform_state.py:148` | def | 私有 | 1 / 0 |  |
| 120 | MSG | `deps_text` | `src/services/env_setup/platform_state.py:161` | def | 公开 | 0 / 1 | 依赖行拼界面文案 |
| 121 | TYPE | `ProgressCallback` | `src/services/env_setup/subprocess_ops.py:23` | const | 模块级公开 | 7 / 9 |  |
| 122 | PATH | `_INSTALL_LOG` | `src/services/env_setup/subprocess_ops.py:26` | const | 模块级私 | 2 / 0 |  |
| 123 | CFG | `_NOISE_PREFIXES` | `src/services/env_setup/subprocess_ops.py:29` | const | 模块级私 | 1 / 0 |  |
| 124 | CFG | `_NO_SOLUTION` | `src/services/env_setup/subprocess_ops.py:32` | const | 模块级私 | 1 / 0 |  |
| 125 | CFG | `_HEARTBEAT_INTERVAL` | `src/services/env_setup/subprocess_ops.py:35` | const | 模块级私 | 2 / 0 |  |
| 126 | CFG | `_HEARTBEAT_JOIN_TIMEOUT` | `src/services/env_setup/subprocess_ops.py:38` | const | 模块级私 | 1 / 0 |  |
| 127 | TOOL | `emit` | `src/services/env_setup/subprocess_ops.py:41` | def | 公开 | 8 / 6 |  |
| 128 | TOOL | `is_pin_installed` | `src/services/env_setup/subprocess_ops.py:47` | def | 公开 | 0 / 5 |  |
| 129 | TOOL | `degraded` | `src/services/env_setup/subprocess_ops.py:59` | def | 公开 | 1 / 4 |  |
| 130 | TOOL | `clean_cache` | `src/services/env_setup/subprocess_ops.py:64` | def | 公开 | 0 / 1 |  |
| 131 | TOOL | `with_index_retry` | `src/services/env_setup/subprocess_ops.py:78` | def | 公开 | 0 / 6 |  |
| 132 | TOOL | `run_uv_once` | `src/services/env_setup/subprocess_ops.py:108` | def | 公开 | 2 / 2 |  |
| 133 | TOOL | `_is_noise` | `src/services/env_setup/subprocess_ops.py:123` | def | 私有 | 2 / 0 |  |
| 134 | TOOL | `_Heartbeat` | `src/services/env_setup/subprocess_ops.py:128` | class | 私有 | 2 / 0 |  |
| 135 | TOOL | `_join_heartbeat` | `src/services/env_setup/subprocess_ops.py:161` | def | 私有 | 1 / 0 |  |
| 136 | LOG | `log_ops` | `src/services/env_setup/subprocess_ops.py:169` | def | 公开 | 1 / 5 | 块内唯一日志出口，写 _INSTALL_LOG |
| 137 | TOOL | `run_process` | `src/services/env_setup/subprocess_ops.py:181` | def | 公开 | 1 / 1 |  |
| 138 | TOOL | `capture_output` | `src/services/env_setup/subprocess_ops.py:234` | def | 公开 | 0 / 1 |  |
| 139 | PATH | `_RUNTIME_DIR_NAME` | `src/services/env_setup/toolchain.py:15` | const | 模块级私 | 1 / 0 |  |
| 140 | PATH | `_PYTHON_EXE_NAME` | `src/services/env_setup/toolchain.py:16` | const | 模块级私 | 1 / 0 |  |
| 141 | CFG | `_UV_TOOL_NAME` | `src/services/env_setup/toolchain.py:17` | const | 模块级私 | 1 / 0 |  |
| 142 | PATH | `_UV_EXE_NAME` | `src/services/env_setup/toolchain.py:18` | const | 模块级私 | 2 / 0 |  |
| 143 | PATH | `RUNTIME_DIR` | `src/services/env_setup/toolchain.py:20` | const | 模块级公开 | 4 / 2 |  |
| 144 | PATH | `_PY_EXE` | `src/services/env_setup/toolchain.py:21` | const | 模块级私 | 2 / 0 |  |
| 145 | PATH | `_VENV_DIRS` | `src/services/env_setup/toolchain.py:24` | const | 模块级私 | 1 / 0 |  |
| 146 | CFG | `_UV_NAMES` | `src/services/env_setup/toolchain.py:27` | const | 模块级私 | 1 / 0 |  |
| 147 | PATH | `UV_INDEX_URLS` | `src/services/env_setup/toolchain.py:31` | const | 模块级公开 | 0 / 1 |  |
| 148 | PATH | `PLAYWRIGHT_CDN` | `src/services/env_setup/toolchain.py:34` | const | 模块级公开 | 0 / 1 |  |
| 149 | PATH | `GITHUB_MIRRORS` | `src/services/env_setup/toolchain.py:37` | const | 模块级公开 | 0 / 1 |  |
| 150 | PATH | `UV_CACHE_DIR` | `src/services/env_setup/toolchain.py:39` | const | 模块级公开 | 1 / 2 |  |
| 151 | PATH | `WHEELS_DIR` | `src/services/env_setup/toolchain.py:42` | const | 模块级公开 | 0 / 5 |  |
| 152 | TOOL | `find_uv` | `src/services/env_setup/toolchain.py:45` | def | 公开 | 1 / 1 |  |
| 153 | TOOL | `python_target` | `src/services/env_setup/toolchain.py:62` | def | 公开 | 1 / 2 |  |
| 154 | CFG | `PIP_FLAGS` | `src/services/env_setup/toolchain.py:70` | const | 模块级公开 | 0 / 5 |  |
| 155 | TOOL | `dev_mode` | `src/services/env_setup/toolchain.py:73` | def | 公开 | 0 / 9 |  |
| 156 | TOOL | `uv_cmd` | `src/services/env_setup/toolchain.py:81` | def | 公开 | 0 / 4 |  |
| 157 | TOOL | `py_cmd` | `src/services/env_setup/toolchain.py:86` | def | 公开 | 0 / 1 |  |
| 158 | PATH | `_INSTANCE_MARK` | `src/services/profile_store.py:26` | const | 模块级私 | 1 / 0 |  |
| 159 | CFG | `_REMARK_KEY` | `src/services/profile_store.py:29` | const | 模块级私 | 3 / 0 |  |
| 160 | CFG | `_LAST_USED_KEY` | `src/services/profile_store.py:32` | const | 模块级私 | 3 / 0 |  |
| 161 | TOOL | `list_profiles` | `src/services/profile_store.py:35` | def | 公开 | 0 / 2 |  |
| 162 | TOOL | `touch_profile` | `src/services/profile_store.py:64` | def | 公开 | 0 / 1 |  |
| 163 | TOOL | `remark_of` | `src/services/profile_store.py:79` | def | 公开 | 0 / 1 |  |
| 164 | TOOL | `create_profile` | `src/services/profile_store.py:84` | def | 公开 | 0 / 1 |  |
| 165 | TOOL | `update_profile` | `src/services/profile_store.py:105` | def | 公开 | 0 / 1 |  |
| 166 | TOOL | `delete_profile` | `src/services/profile_store.py:118` | def | 公开 | 0 / 1 |  |
| 167 | TOOL | `_remark_of` | `src/services/profile_store.py:133` | def | 私有 | 2 / 0 |  |
| 168 | CFG | `_TIMEOUT_RELEASE` | `src/services/release_feed.py:31` | const | 模块级私 | 1 / 0 |  |
| 169 | CFG | `_TAG_PREFIX` | `src/services/release_feed.py:34` | const | 模块级私 | 1 / 0 |  |
| 170 | CFG | `_RELEASE_PAGE_SIZE` | `src/services/release_feed.py:37` | const | 模块级私 | 2 / 0 |  |
| 171 | CFG | `_RELEASE_MAX_PAGES` | `src/services/release_feed.py:40` | const | 模块级私 | 1 / 0 |  |
| 172 | CFG | `_DOWNLOAD_MARK` | `src/services/release_feed.py:42` | const | 模块级私 | 1 / 0 |  |
| 173 | CFG | `_BARE_URL` | `src/services/release_feed.py:45` | const | 模块级私 | 1 / 0 |  |
| 174 | CFG | `_REPO_URL` | `src/services/release_feed.py:48` | const | 模块级私 | 1 / 0 |  |
| 175 | PATH | `_NOTES_DIR_NAME` | `src/services/release_feed.py:53` | const | 模块级私 | 1 / 0 |  |
| 176 | CFG | `_CACHE_DATE` | `src/services/release_feed.py:54` | const | 模块级私 | 2 / 0 |  |
| 177 | CFG | `_CACHE_NOTES` | `src/services/release_feed.py:55` | const | 模块级私 | 2 / 0 |  |
| 178 | CFG | `_CACHE_TAG` | `src/services/release_feed.py:56` | const | 模块级私 | 2 / 0 |  |
| 179 | CFG | `_CACHE_BODY` | `src/services/release_feed.py:57` | const | 模块级私 | 2 / 0 |  |
| 180 | TYPE | `_Repo` | `src/services/release_feed.py:61` | class | 私有 | 7 / 0 | dataclass |
| 181 | TYPE | `ReleaseNote` | `src/services/release_feed.py:72` | class | 公开 | 11 / 3 | dataclass |
| 182 | CFG | `_MAIN` | `src/services/release_feed.py:82` | const | 模块级私 | 1 / 0 |  |
| 183 | TOOL | `_repo_of` | `src/services/release_feed.py:85` | def | 私有 | 1 / 0 |  |
| 184 | TOOL | `_get_local_version` | `src/services/release_feed.py:98` | def | 私有 | 1 / 0 |  |
| 185 | TOOL | `_fetch` | `src/services/release_feed.py:113` | async def | 私有 | 1 / 0 |  |
| 186 | TOOL | `_drop_download_lines` | `src/services/release_feed.py:125` | def | 私有 | 1 / 0 |  |
| 187 | TOOL | `_autolink_bare_urls` | `src/services/release_feed.py:132` | def | 私有 | 1 / 0 |  |
| 188 | OTHER | `_to_note` | `src/services/release_feed.py:137` | def | 私有 | 1 / 0 |  |
| 189 | TOOL | `_is_formal` | `src/services/release_feed.py:145` | def | 私有 | 1 / 0 |  |
| 190 | TOOL | `_repo_notes` | `src/services/release_feed.py:150` | async def | 私有 | 2 / 0 |  |
| 191 | PATH | `_notes_path` | `src/services/release_feed.py:184` | def | 私有 | 2 / 0 |  |
| 192 | TOOL | `_read_cache` | `src/services/release_feed.py:189` | def | 私有 | 1 / 0 |  |
| 193 | TOOL | `_write_cache` | `src/services/release_feed.py:215` | def | 私有 | 1 / 0 |  |
| 194 | TOOL | `release_history` | `src/services/release_feed.py:236` | async def | 公开 | 0 / 1 |  |
| 195 | TOOL | `component_notes` | `src/services/release_feed.py:241` | async def | 公开 | 0 / 1 |  |
| 196 | OTHER | `version_of_tag` | `src/services/release_feed.py:265` | def | 公开 | 1 / 1 |  |
| 197 | TOOL | `check_latest` | `src/services/release_feed.py:270` | def | 公开 | 0 / 1 |  |
| 198 | TASK | `TaskLedger` | `src/services/tasks/_ledger.py:25` | class | 公开 | 0 / 3 |  |
| 199 | TASK | `HotQueue` | `src/services/tasks/_queue.py:10` | class | 公开 | 0 / 1 |  |
| 200 | TASK | `_MAX_CONCURRENT` | `src/services/tasks/_service.py:17` | const | 模块级私 | 1 / 0 |  |
| 201 | TASK | `_TaskService` | `src/services/tasks/_service.py:20` | class | 私有 | 4 / 0 |  |
| 202 | TASK | `_service` | `src/services/tasks/_service.py:133` | const | 模块级私 | 3 / 0 |  |
| 203 | TASK | `configure_task_service` | `src/services/tasks/_service.py:136` | def | 公开 | 0 / 1 |  |
| 204 | TASK | `get_task_service` | `src/services/tasks/_service.py:151` | def | 公开 | 0 / 5 | 未装配时 raise RuntimeError（任务服务尚未装配） |
| 205 | PATH | `APP_ICON_PATH` | `src/system/app_identity.py:15` | const | 模块级公开 | 0 / 2 |  |
| 206 | CFG | `_AUMID_ANCHOR_VAR` | `src/system/app_identity.py:18` | const | 模块级私 | 1 / 0 |  |
| 207 | CFG | `_anchor` | `src/system/app_identity.py:21` | const | 模块级私 | 3 / 0 |  |
| 208 | TOOL | `write_text_atomic` | `src/system/atomic_write.py:13` | def | 公开 | 0 / 7 |  |
| 209 | TOOL | `write_bytes_atomic` | `src/system/atomic_write.py:21` | def | 公开 | 1 / 1 |  |
| 210 | TOOL | `_discard` | `src/system/atomic_write.py:47` | def | 私有 | 1 / 0 |  |
| 211 | CFG | `_LINES_JOIN` | `src/system/digest.py:12` | const | 模块级私 | 1 / 0 |  |
| 212 | TOOL | `file_digest` | `src/system/digest.py:15` | def | 公开 | 0 / 2 |  |
| 213 | TOOL | `bytes_digest` | `src/system/digest.py:26` | def | 公开 | 2 / 0 |  |
| 214 | TOOL | `text_digest` | `src/system/digest.py:31` | def | 公开 | 1 / 5 |  |
| 215 | TOOL | `lines_digest` | `src/system/digest.py:36` | def | 公开 | 0 / 1 |  |
| 216 | CFG | `_SEPARATOR_RUN` | `src/system/distributions.py:14` | const | 模块级私 | 1 / 0 |  |
| 217 | CFG | `_PIN` | `src/system/distributions.py:17` | const | 模块级私 | 1 / 0 |  |
| 218 | CFG | `_SPEC_START` | `src/system/distributions.py:22` | const | 模块级私 | 1 / 0 |  |
| 219 | CFG | `_CLAUSE_OPS` | `src/system/distributions.py:25` | const | 模块级私 | 2 / 0 |  |
| 220 | CFG | `_MARKER_SEP` | `src/system/distributions.py:28` | const | 模块级私 | 1 / 0 |  |
| 221 | TOOL | `_normalized` | `src/system/distributions.py:31` | def | 私有 | 2 / 0 |  |
| 222 | TOOL | `installed_version` | `src/system/distributions.py:36` | def | 公开 | 0 / 5 |  |
| 223 | TOOL | `requires_of` | `src/system/distributions.py:47` | def | 公开 | 0 / 4 |  |
| 224 | TOOL | `_ordered` | `src/system/distributions.py:66` | def | 私有 | 1 / 0 |  |
| 225 | TOOL | `_clause_rank` | `src/system/distributions.py:74` | def | 私有 | 1 / 0 |  |
| 226 | CFG | `_ERROR_FILE_NOT_FOUND` | `src/system/instance_lock.py:12` | const | 模块级私 | 1 / 0 |  |
| 227 | CFG | `_ERROR_ALREADY_EXISTS` | `src/system/instance_lock.py:13` | const | 模块级私 | 1 / 0 |  |
| 228 | CFG | `_MUTEX_SYNCHRONIZE` | `src/system/instance_lock.py:14` | const | 模块级私 | 1 / 0 |  |
| 229 | OTHER | `_CloseHandle` | `src/system/instance_lock.py:15` | const | 模块级私 | 3 / 0 |  |
| 230 | OTHER | `_CreateMutexW` | `src/system/instance_lock.py:16` | const | 模块级私 | 2 / 0 |  |
| 231 | OTHER | `_OpenMutexW` | `src/system/instance_lock.py:17` | const | 模块级私 | 2 / 0 |  |
| 232 | PATH | `_MUTEX_PREFIX` | `src/system/instance_lock.py:23` | const | 模块级私 | 2 / 0 |  |
| 233 | PATH | `_BOOTSTRAP_MUTEX_NAME` | `src/system/instance_lock.py:26` | const | 模块级私 | 1 / 0 |  |
| 234 | OTHER | `_instance_handle` | `src/system/instance_lock.py:28` | const | 模块级私 | 0 / 0 | 只写不读（:65 global、:70 赋值），持有句柄至进程退出；零自引零跨引 |
| 235 | OTHER | `_bootstrap_handle` | `src/system/instance_lock.py:29` | const | 模块级私 | 2 / 0 | release_bootstrap_lock 读写 |
| 236 | TOOL | `_mutex_name` | `src/system/instance_lock.py:32` | def | 私有 | 2 / 0 |  |
| 237 | TOOL | `_instance_mutex_name` | `src/system/instance_lock.py:37` | def | 私有 | 1 / 0 |  |
| 238 | TOOL | `_create` | `src/system/instance_lock.py:45` | def | 私有 | 2 / 0 |  |
| 239 | TOOL | `acquire_instance_lock` | `src/system/instance_lock.py:60` | def | 公开 | 0 / 2 |  |
| 240 | TOOL | `is_instance_running` | `src/system/instance_lock.py:74` | def | 公开 | 0 / 2 |  |
| 241 | TOOL | `acquire_bootstrap_lock` | `src/system/instance_lock.py:88` | def | 公开 | 0 / 1 |  |
| 242 | TOOL | `release_bootstrap_lock` | `src/system/instance_lock.py:99` | def | 公开 | 0 / 1 |  |
| 243 | PATH | `HTTP_SCHEME` | `src/system/links.py:10` | const | 模块级公开 | 0 / 1 |  |
| 244 | PATH | `HTTPS_SCHEME` | `src/system/links.py:11` | const | 模块级公开 | 0 / 1 |  |
| 245 | TYPE | `_GitHub` | `src/system/links.py:15` | class | 私有 | 1 / 0 | dataclass |
| 246 | PATH | `GITHUB` | `src/system/links.py:43` | const | 模块级公开 | 0 / 7 |  |
| 247 | TOOL | `mirror_sources` | `src/system/links.py:46` | def | 公开 | 0 / 1 |  |
| 248 | MIGRATE | `_AI_DATA` | `src/system/migrations/_0001_old_layout.py:19` | const | 模块级私 | 3 / 0 |  |
| 249 | MIGRATE | `_CORE_DATA` | `src/system/migrations/_0001_old_layout.py:20` | const | 模块级私 | 5 / 0 |  |
| 250 | MIGRATE | `_MAPPING` | `src/system/migrations/_0001_old_layout.py:23` | const | 模块级私 | 2 / 0 |  |
| 251 | CFG | `_OLD_SECTIONS` | `src/system/migrations/_0001_old_layout.py:31` | const | 模块级私 | 1 / 0 |  |
| 252 | MIGRATE | `_OLD_STATE_NAME` | `src/system/migrations/_0001_old_layout.py:34` | const | 模块级私 | 3 / 0 |  |
| 253 | MIGRATE | `_BACKUP_SUFFIX` | `src/system/migrations/_0001_old_layout.py:35` | const | 模块级私 | 2 / 0 |  |
| 254 | MIGRATE | `matches` | `src/system/migrations/_0001_old_layout.py:38` | def | 公开 | 0 / 0 | 零自引零跨引 |
| 255 | MIGRATE | `apply` | `src/system/migrations/_0001_old_layout.py:47` | def | 公开 | 0 / 0 | 零自引零跨引 |
| 256 | MIGRATE | `_has_bare_sections` | `src/system/migrations/_0001_old_layout.py:56` | def | 私有 | 2 / 0 |  |
| 257 | MIGRATE | `_has_core_data` | `src/system/migrations/_0001_old_layout.py:63` | def | 私有 | 1 / 0 |  |
| 258 | MIGRATE | `_move_core_data` | `src/system/migrations/_0001_old_layout.py:76` | def | 私有 | 1 / 0 |  |
| 259 | MIGRATE | `_move_bare_sections` | `src/system/migrations/_0001_old_layout.py:96` | def | 私有 | 1 / 0 |  |
| 260 | MIGRATE | `_merge_section` | `src/system/migrations/_0001_old_layout.py:112` | def | 私有 | 2 / 0 |  |
| 261 | MIGRATE | `_find_block` | `src/system/migrations/_0001_old_layout.py:131` | def | 私有 | 1 / 0 |  |
| 262 | MIGRATE | `_merge_missing` | `src/system/migrations/_0001_old_layout.py:139` | def | 私有 | 2 / 0 |  |
| 263 | MIGRATE | `_move_plugin_state` | `src/system/migrations/_0001_old_layout.py:155` | def | 私有 | 1 / 0 |  |
| 264 | MIGRATE | `_retired` | `src/system/migrations/_0001_old_layout.py:199` | def | 私有 | 2 / 0 |  |
| 265 | MIGRATE | `_OLD_SOURCE` | `src/system/migrations/_0002_ai_layout.py:25` | const | 模块级私 | 4 / 0 |  |
| 266 | MIGRATE | `_NEW_SOURCE` | `src/system/migrations/_0002_ai_layout.py:26` | const | 模块级私 | 15 / 0 |  |
| 267 | CFG | `_OLD_SECTIONS` | `src/system/migrations/_0002_ai_layout.py:27` | const | 模块级私 | 1 / 0 |  |
| 268 | MIGRATE | `_KEYS` | `src/system/migrations/_0002_ai_layout.py:28` | const | 模块级私 | 2 / 0 |  |
| 269 | MIGRATE | `_DROP_KEYS` | `src/system/migrations/_0002_ai_layout.py:35` | const | 模块级私 | 2 / 0 |  |
| 270 | MIGRATE | `_LEGACY_AI_DEFAULTS` | `src/system/migrations/_0002_ai_layout.py:38` | const | 模块级私 | 1 / 0 |  |
| 271 | MIGRATE | `_PROXY_SOURCE` | `src/system/migrations/_0002_ai_layout.py:42` | const | 模块级私 | 3 / 0 |  |
| 272 | MIGRATE | `_PROXY_SECTION` | `src/system/migrations/_0002_ai_layout.py:43` | const | 模块级私 | 3 / 0 |  |
| 273 | MIGRATE | `_PROXY_KEYS` | `src/system/migrations/_0002_ai_layout.py:44` | const | 模块级私 | 4 / 0 |  |
| 274 | MIGRATE | `_OLD_PERSONA` | `src/system/migrations/_0002_ai_layout.py:45` | const | 模块级私 | 2 / 0 |  |
| 275 | MIGRATE | `_NEW_PERSONA` | `src/system/migrations/_0002_ai_layout.py:46` | const | 模块级私 | 3 / 0 |  |
| 276 | MIGRATE | `_MAIN_NAME` | `src/system/migrations/_0002_ai_layout.py:47` | const | 模块级私 | 1 / 0 |  |
| 277 | MIGRATE | `_LEGACY_FILES` | `src/system/migrations/_0002_ai_layout.py:48` | const | 模块级私 | 2 / 0 |  |
| 278 | MIGRATE | `_BACKUP_SUFFIX` | `src/system/migrations/_0002_ai_layout.py:53` | const | 模块级私 | 1 / 0 |  |
| 279 | MIGRATE | `matches` | `src/system/migrations/_0002_ai_layout.py:56` | def | 公开 | 0 / 0 | 零自引零跨引 |
| 280 | MIGRATE | `apply` | `src/system/migrations/_0002_ai_layout.py:66` | def | 公开 | 0 / 0 | 零自引零跨引 |
| 281 | MIGRATE | `_has_old_source` | `src/system/migrations/_0002_ai_layout.py:76` | def | 私有 | 1 / 0 |  |
| 282 | MIGRATE | `_move_source` | `src/system/migrations/_0002_ai_layout.py:83` | def | 私有 | 1 / 0 |  |
| 283 | MIGRATE | `_has_old_proxy_keys` | `src/system/migrations/_0002_ai_layout.py:107` | def | 私有 | 1 / 0 |  |
| 284 | MIGRATE | `_move_proxy_keys` | `src/system/migrations/_0002_ai_layout.py:127` | def | 私有 | 1 / 0 |  |
| 285 | MIGRATE | `_rename_key_map` | `src/system/migrations/_0002_ai_layout.py:150` | def | 私有 | 2 / 0 |  |
| 286 | MIGRATE | `_dev8_ai_block` | `src/system/migrations/_0002_ai_layout.py:168` | def | 私有 | 1 / 0 |  |
| 287 | MIGRATE | `_backfill_ai_defaults` | `src/system/migrations/_0002_ai_layout.py:176` | def | 私有 | 1 / 0 |  |
| 288 | MIGRATE | `_find_block` | `src/system/migrations/_0002_ai_layout.py:188` | def | 私有 | 1 / 0 |  |
| 289 | MIGRATE | `_target_section` | `src/system/migrations/_0002_ai_layout.py:195` | def | 私有 | 1 / 0 |  |
| 290 | MIGRATE | `_merge` | `src/system/migrations/_0002_ai_layout.py:202` | def | 私有 | 1 / 0 |  |
| 291 | MIGRATE | `_merge_notes` | `src/system/migrations/_0002_ai_layout.py:230` | def | 私有 | 1 / 0 |  |
| 292 | MIGRATE | `_move_owner` | `src/system/migrations/_0002_ai_layout.py:252` | def | 私有 | 1 / 0 |  |
| 293 | MIGRATE | `_owner_locations` | `src/system/migrations/_0002_ai_layout.py:287` | def | 私有 | 2 / 0 |  |
| 294 | MIGRATE | `_has_persona_move` | `src/system/migrations/_0002_ai_layout.py:307` | def | 私有 | 1 / 0 |  |
| 295 | MIGRATE | `_move_persona` | `src/system/migrations/_0002_ai_layout.py:315` | def | 私有 | 1 / 0 |  |
| 296 | MIGRATE | `_OLD_RECORDS` | `src/system/migrations/_0003_data_layout.py:16` | const | 模块级私 | 3 / 0 |  |
| 297 | MIGRATE | `_OLD_CACHE` | `src/system/migrations/_0003_data_layout.py:17` | const | 模块级私 | 4 / 0 |  |
| 298 | MIGRATE | `_OLD_HELP` | `src/system/migrations/_0003_data_layout.py:18` | const | 模块级私 | 3 / 0 |  |
| 299 | MIGRATE | `_DATA` | `src/system/migrations/_0003_data_layout.py:21` | const | 模块级私 | 6 / 0 |  |
| 300 | MIGRATE | `_AI` | `src/system/migrations/_0003_data_layout.py:22` | const | 模块级私 | 4 / 0 |  |
| 301 | MIGRATE | `_HELP` | `src/system/migrations/_0003_data_layout.py:23` | const | 模块级私 | 2 / 0 |  |
| 302 | MIGRATE | `_RECORDS` | `src/system/migrations/_0003_data_layout.py:24` | const | 模块级私 | 2 / 0 |  |
| 303 | PATH | `_CACHE` | `src/system/migrations/_0003_data_layout.py:25` | const | 模块级私 | 2 / 0 | 新目录名 cache（与 tool_settings._CACHE 同字面不同义） |
| 304 | MIGRATE | `matches` | `src/system/migrations/_0003_data_layout.py:28` | def | 公开 | 0 / 0 | 零自引零跨引 |
| 305 | MIGRATE | `apply` | `src/system/migrations/_0003_data_layout.py:38` | def | 公开 | 0 / 0 | 零自引零跨引 |
| 306 | MIGRATE | `_tree_has_movable` | `src/system/migrations/_0003_data_layout.py:58` | def | 私有 | 2 / 0 |  |
| 307 | MIGRATE | `_movable` | `src/system/migrations/_0003_data_layout.py:67` | def | 私有 | 2 / 0 |  |
| 308 | MIGRATE | `_move_tree` | `src/system/migrations/_0003_data_layout.py:81` | def | 私有 | 2 / 0 |  |
| 309 | MIGRATE | `_move_file` | `src/system/migrations/_0003_data_layout.py:92` | def | 私有 | 2 / 0 |  |
| 310 | MIGRATE | `_same_bytes` | `src/system/migrations/_0003_data_layout.py:125` | def | 私有 | 3 / 0 |  |
| 311 | MIGRATE | `_remove_empty` | `src/system/migrations/_0003_data_layout.py:129` | def | 私有 | 2 / 0 |  |
| 312 | MIGRATE | `_rel` | `src/system/migrations/_0003_data_layout.py:138` | def | 私有 | 7 / 0 |  |
| 313 | MIGRATE | `_CONFIG_NAME` | `src/system/migrations/_runner.py:26` | const | 模块级私 | 2 / 0 |  |
| 314 | MIGRATE | `_CONFIG_DIR_NAME` | `src/system/migrations/_runner.py:27` | const | 模块级私 | 1 / 0 |  |
| 315 | MIGRATE | `_BACKUP_SUFFIX` | `src/system/migrations/_runner.py:28` | const | 模块级私 | 2 / 0 |  |
| 316 | MIGRATE | `_SCRIPT_GLOB` | `src/system/migrations/_runner.py:29` | const | 模块级私 | 1 / 0 |  |
| 317 | TYPE | `MigrationInstance` | `src/system/migrations/_runner.py:33` | class | 公开 | 3 / 7 | dataclass |
| 318 | TYPE | `_MigrationScript` | `src/system/migrations/_runner.py:44` | class | 私有 | 2 / 0 | Protocol；Protocol；_scripts 动态分派 matches/apply |
| 319 | MIGRATE | `_report_line` | `src/system/migrations/_runner.py:54` | def | 私有 | 2 / 0 |  |
| 320 | MIGRATE | `run_all` | `src/system/migrations/_runner.py:60` | def | 公开 | 0 / 0 | 生产消费在 packaging/launcher.py:55-58（块外）；零自引零跨引 |
| 321 | MIGRATE | `run_instance` | `src/system/migrations/_runner.py:71` | def | 公开 | 1 / 1 | 块内唯一迁移入口，bootstrap 调 |
| 322 | MIGRATE | `_config_target` | `src/system/migrations/_runner.py:127` | def | 私有 | 2 / 0 |  |
| 323 | MIGRATE | `_current_config` | `src/system/migrations/_runner.py:132` | def | 私有 | 1 / 0 |  |
| 324 | MIGRATE | `_scripts` | `src/system/migrations/_runner.py:141` | def | 私有 | 1 / 0 |  |
| 325 | MIGRATE | `_import` | `src/system/migrations/_runner.py:150` | def | 私有 | 1 / 0 |  |
| 326 | TOOL | `render` | `src/system/migrations/_toml.py:13` | def | 公开 | 0 / 1 |  |
| 327 | TOOL | `_emit_table` | `src/system/migrations/_toml.py:30` | def | 私有 | 4 / 0 |  |
| 328 | TOOL | `_header` | `src/system/migrations/_toml.py:49` | def | 私有 | 2 / 0 |  |
| 329 | TOOL | `_is_table` | `src/system/migrations/_toml.py:53` | def | 私有 | 2 / 0 |  |
| 330 | TOOL | `_value` | `src/system/migrations/_toml.py:63` | def | 私有 | 4 / 0 |  |
| 331 | TOOL | `_key` | `src/system/migrations/_toml.py:86` | def | 私有 | 4 / 0 |  |
| 332 | TOOL | `_str` | `src/system/migrations/_toml.py:90` | def | 私有 | 2 / 0 |  |
| 333 | TOOL | `mount_package` | `src/system/module_mount.py:12` | def | 公开 | 0 / 1 |  |
| 334 | TOOL | `mount_module` | `src/system/module_mount.py:26` | def | 公开 | 0 / 1 |  |
| 335 | CFG | `_MB_ICON_ERROR` | `src/system/native_dialog.py:8` | const | 模块级私 | 1 / 0 |  |
| 336 | CFG | `_DETAIL_LIMIT` | `src/system/native_dialog.py:11` | const | 模块级私 | 2 / 0 |  |
| 337 | MSG | `describe` | `src/system/native_dialog.py:14` | def | 公开 | 0 / 6 | 类名+消息压一行，超 120 字截断 |
| 338 | UI | `show_error` | `src/system/native_dialog.py:24` | def | 公开 | 0 / 2 | ctypes MessageBoxW 阻塞弹窗 |
| 339 | EX | `PluginDeclarationError` | `src/system/plugin_declaration.py:36` | class | 公开 | 10 / 2 | 继承 finshin_sdk.exceptions.BotError；同文件抛出点 10 |
| 340 | EX | `PluginSdkError` | `src/system/plugin_declaration.py:40` | class | 公开 | 2 / 1 | 继承 PluginDeclarationError；同文件抛出点 2 |
| 341 | PLUGIN | `read_plugin_manifest` | `src/system/plugin_declaration.py:44` | def | 公开 | 0 / 2 | 内部 raise PluginSdkError 3 处 |
| 342 | PLUGIN | `_project_identity` | `src/system/plugin_declaration.py:70` | def | 私有 | 1 / 0 |  |
| 343 | PLUGIN | `_read_code_declaration` | `src/system/plugin_declaration.py:98` | def | 私有 | 1 / 0 |  |
| 344 | PLUGIN | `_sdk_import` | `src/system/plugin_declaration.py:130` | def | 私有 | 1 / 0 |  |
| 345 | PLUGIN | `_check_tree` | `src/system/plugin_declaration.py:143` | def | 私有 | 1 / 0 |  |
| 346 | PLUGIN | `_check_expr` | `src/system/plugin_declaration.py:203` | def | 私有 | 3 / 0 |  |
| 347 | PLUGIN | `_check_call` | `src/system/plugin_declaration.py:222` | def | 私有 | 2 / 0 |  |
| 348 | PLUGIN | `_sdk_module` | `src/system/plugin_declaration.py:239` | def | 私有 | 2 / 0 |  |
| 349 | PLUGIN | `_check_declaration` | `src/system/plugin_declaration.py:244` | def | 私有 | 1 / 0 |  |
| 350 | PLUGIN | `_check_command` | `src/system/plugin_declaration.py:267` | def | 私有 | 1 / 0 |  |
| 351 | PLUGIN | `_error_line` | `src/system/plugin_declaration.py:301` | def | 私有 | 1 / 0 |  |
| 352 | EX | `_fail` | `src/system/plugin_declaration.py:310` | def | 私有 | 28 / 0 | NoReturn；_check_* 抛错出口，同文件调用 28 |
| 353 | PATH | `BUNDLED_PLUGINS_PKG` | `src/system/plugin_roster.py:13` | const | 模块级公开 | 0 / 10 |  |
| 354 | PATH | `INSTALLED_PLUGINS_DIR` | `src/system/plugin_roster.py:14` | const | 模块级公开 | 0 / 2 |  |
| 355 | PATH | `INSTALLED_PLUGINS_PKG` | `src/system/plugin_roster.py:15` | const | 模块级公开 | 0 / 3 |  |
| 356 | CFG | `BUNDLED_PLUGINS` | `src/system/plugin_roster.py:18` | const | 模块级公开 | 3 / 6 |  |
| 357 | CFG | `BUNDLED_PRIORITY_TABLE` | `src/system/plugin_roster.py:20` | const | 模块级公开 | 0 / 1 |  |
| 358 | PLUGIN | `is_plugin_enabled` | `src/system/plugin_roster.py:26` | def | 公开 | 2 / 4 |  |
| 359 | PLUGIN | `resolve_claims` | `src/system/plugin_roster.py:35` | def | 公开 | 0 / 3 |  |
| 360 | CFG | `PLUGINS_BLOCK_KEY` | `src/system/plugin_state.py:18` | const | 模块级公开 | 2 / 1 |  |
| 361 | PLUGIN | `StateKeys` | `src/system/plugin_state.py:21` | class | 公开 | 2 / 8 | enum，2 成员 |
| 362 | PATH | `state_path_of` | `src/system/plugin_state.py:31` | def | 公开 | 0 / 6 |  |
| 363 | PLUGIN | `load_instance_enabled` | `src/system/plugin_state.py:36` | def | 公开 | 0 / 5 |  |
| 364 | PLUGIN | `load_instance_catalog` | `src/system/plugin_state.py:51` | def | 公开 | 0 / 1 |  |
| 365 | PLUGIN | `save_state` | `src/system/plugin_state.py:62` | def | 公开 | 0 / 3 |  |
| 366 | PLUGIN | `_state_block` | `src/system/plugin_state.py:77` | def | 私有 | 2 / 0 |  |
| 367 | CFG | `_CREATE_NO_WINDOW` | `src/system/proc.py:10` | const | 模块级私 | 2 / 0 |  |
| 368 | TOOL | `popen_hidden` | `src/system/proc.py:13` | def | 公开 | 0 / 1 |  |
| 369 | TOOL | `run_hidden` | `src/system/proc.py:32` | def | 公开 | 0 / 1 |  |
| 370 | CFG | `_PROFILE_ENV` | `src/system/profile_env.py:18` | const | 模块级私 | 2 / 0 |  |
| 371 | CFG | `_CODE_PATTERN` | `src/system/profile_env.py:21` | const | 模块级私 | 1 / 0 |  |
| 372 | CFG | `_ROOT_MARKERS` | `src/system/profile_env.py:24` | const | 模块级私 | 1 / 0 |  |
| 373 | PATH | `INSTANCE_PROFILE_NAME` | `src/system/profile_env.py:27` | const | 模块级公开 | 2 / 11 |  |
| 374 | PATH | `ASSET_FONT_NAME` | `src/system/profile_env.py:28` | const | 模块级公开 | 0 / 2 |  |
| 375 | PATH | `ASSET_EMOJI_FONT_NAME` | `src/system/profile_env.py:29` | const | 模块级公开 | 0 / 1 |  |
| 376 | CFG | `TOKEN_KEY` | `src/system/profile_env.py:30` | const | 模块级公开 | 1 / 2 |  |
| 377 | CFG | `OWNER_KEY` | `src/system/profile_env.py:31` | const | 模块级公开 | 1 / 6 |  |
| 378 | TOOL | `_find_root` | `src/system/profile_env.py:34` | def | 私有 | 1 / 0 |  |
| 379 | PATH | `ROOT_DIR` | `src/system/profile_env.py:47` | const | 模块级公开 | 2 / 10 |  |
| 380 | PATH | `INSTANCES_DIR` | `src/system/profile_env.py:48` | const | 模块级公开 | 1 / 4 |  |
| 381 | PATH | `ASSETS_DIR` | `src/system/profile_env.py:49` | const | 模块级公开 | 0 / 4 |  |
| 382 | TOOL | `_sanitize_profile` | `src/system/profile_env.py:52` | def | 私有 | 3 / 0 |  |
| 383 | CFG | `get_profile` | `src/system/profile_env.py:62` | def | 公开 | 0 / 12 |  |
| 384 | CFG | `set_profile` | `src/system/profile_env.py:70` | def | 公开 | 0 / 1 |  |
| 385 | PATH | `profile_dir` | `src/system/profile_env.py:80` | def | 公开 | 2 / 6 |  |
| 386 | TOOL | `read_profile_file` | `src/system/profile_env.py:92` | def | 公开 | 1 / 4 |  |
| 387 | TOOL | `write_profile_file` | `src/system/profile_env.py:106` | def | 公开 | 1 / 2 |  |
| 388 | CFG | `read_profile_data` | `src/system/profile_env.py:115` | def | 公开 | 2 / 4 |  |
| 389 | CFG | `write_profile_data` | `src/system/profile_env.py:120` | def | 公开 | 0 / 3 |  |
| 390 | CFG | `read_token` | `src/system/profile_env.py:125` | def | 公开 | 0 / 4 |  |
| 391 | CFG | `read_owner` | `src/system/profile_env.py:135` | def | 公开 | 0 / 3 |  |
| 392 | CFG | `_PROXY_KEY` | `src/system/registry.py:8` | const | 模块级私 | 1 / 0 |  |
| 393 | CFG | `_PROXY_ENABLE_VALUE` | `src/system/registry.py:11` | const | 模块级私 | 1 / 0 |  |
| 394 | CFG | `_PROXY_SERVER_VALUE` | `src/system/registry.py:12` | const | 模块级私 | 1 / 0 |  |
| 395 | CFG | `_PROXY_PRI_VALUE` | `src/system/registry.py:13` | const | 模块级私 | 1 / 0 |  |
| 396 | TOOL | `read_proxy_registry` | `src/system/registry.py:16` | def | 公开 | 0 / 1 |  |
| 397 | CFG | `_EXPLORER_CLASSES` | `src/system/shell.py:16` | const | 模块级私 | 1 / 0 |  |
| 398 | CFG | `_SW_RESTORE` | `src/system/shell.py:17` | const | 模块级私 | 1 / 0 |  |
| 399 | CFG | `_WINDOW_TEXT_LEN` | `src/system/shell.py:18` | const | 模块级私 | 4 / 0 |  |
| 400 | CFG | `_HWND_NOTOPMOST` | `src/system/shell.py:21` | const | 模块级私 | 1 / 0 |  |
| 401 | CFG | `_SWP_NOMOVE` | `src/system/shell.py:22` | const | 模块级私 | 1 / 0 |  |
| 402 | CFG | `_SWP_NOSIZE` | `src/system/shell.py:23` | const | 模块级私 | 1 / 0 |  |
| 403 | CFG | `_SWP_NOACTIVATE` | `src/system/shell.py:24` | const | 模块级私 | 1 / 0 |  |
| 404 | CFG | `_SWP_NOOWNERZORDER` | `src/system/shell.py:27` | const | 模块级私 | 1 / 0 |  |
| 405 | UI | `_open_path` | `src/system/shell.py:30` | def | 私有 | 1 / 0 |  |
| 406 | UI | `open_directory` | `src/system/shell.py:37` | def | 公开 | 0 / 2 |  |
| 407 | UI | `_activate_explorer` | `src/system/shell.py:43` | def | 私有 | 1 / 0 |  |
| 408 | UI | `drop_topmost` | `src/system/shell.py:80` | def | 公开 | 0 / 1 |  |
| 409 | MSG | `_GUARD_TITLE` | `src/system/startup_guard.py:8` | const | 模块级私 | 1 / 0 |  |
| 410 | MSG | `_GUARD_HEAD` | `src/system/startup_guard.py:10` | const | 模块级私 | 1 / 0 |  |
| 411 | TOOL | `startup_guard` | `src/system/startup_guard.py:14` | def | 公开 | 0 / 0 | 生产消费在 packaging/build.py:60-62（块外）；零自引零跨引 |
| 412 | TOOL | `read_toml` | `src/system/toml_read.py:11` | def | 公开 | 0 / 4 |  |
| 413 | CFG | `BARE_KEY` | `src/system/toml_syntax.py:10` | const | 模块级公开 | 0 / 2 |  |
| 414 | CFG | `STRING_ESCAPES` | `src/system/toml_syntax.py:13` | const | 模块级公开 | 0 / 2 |  |
| 415 | PATH | `_ROOT_DECLARATION` | `src/system/tool_settings.py:16` | const | 模块级私 | 2 / 0 |  |
| 416 | PATH | `_DEVTOOLS_DIR` | `src/system/tool_settings.py:17` | const | 模块级私 | 1 / 0 |  |
| 417 | PATH | `DEVTOOLS_DECLARATION` | `src/system/tool_settings.py:18` | const | 模块级公开 | 0 / 1 |  |
| 418 | CFG | `_CACHE` | `src/system/tool_settings.py:21` | const | 模块级私 | 3 / 0 | 解析结果缓存 dict（与迁移目录名同字面不同义） |
| 419 | CFG | `declaration` | `src/system/tool_settings.py:24` | def | 公开 | 2 / 3 |  |
| 420 | CFG | `project_value` | `src/system/tool_settings.py:35` | def | 公开 | 2 / 2 |  |
| 421 | CFG | `tool_setting` | `src/system/tool_settings.py:45` | def | 公开 | 0 / 4 | 缺键 raise RuntimeError |
| 422 | CFG | `declared_dependencies` | `src/system/tool_settings.py:57` | def | 公开 | 0 / 2 |  |
| 423 | CFG | `_CEILING_OPS` | `src/system/versions.py:10` | const | 模块级私 | 1 / 0 |  |
| 424 | OTHER | `is_upgrade` | `src/system/versions.py:13` | def | 公开 | 0 / 2 |  |
| 425 | OTHER | `requires_met` | `src/system/versions.py:24` | def | 公开 | 0 / 5 |  |
| 426 | OTHER | `over_ceiling` | `src/system/versions.py:36` | def | 公开 | 0 / 1 |  |

## 三、调用账

字段：类别 / 被用对象 / 使用点 / 形态 / 侧。共 466 条，按定义顺序分组。

| 类别 | 被用对象 | 使用点 | 形态 | 侧 |
| :--- | :--- | :--- | :--- | :--- |
| TYPE | `ReleaseRow` | `src/services/env_setup/_wheel_fetch.py:99` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/_wheel_fetch.py:119` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_apply.py:85` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_apply.py:60` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_rows.py:74` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_rows.py:228` | 引用 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_rows.py:148` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_rows.py:168` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_rows.py:189` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_state.py:58` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_state.py:62` | 引用 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_state.py:80` | 引用 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_state.py:69` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_state.py:93` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/services/env_setup/platform_state.py:148` | 类型注解 | 块内 |
| TYPE | `ReleaseRow` | `src/ui/_guide/_platform_block.py:150` | 类型注解 | 块外 |
| TYPE | `ReleaseRow` | `src/ui/_guide/_platform_flow.py:27` | 类型注解 | 块外 |
| TYPE | `ReleaseRow` | `src/ui/_guide/_platform_text.py:92` | 类型注解 | 块外 |
| TYPE | `Catalog` | `src/services/env_setup/platform_rows.py:78` | 类型注解 | 块内 |
| TYPE | `Catalog` | `src/services/env_setup/platform_rows.py:97` | 类型注解 | 块内 |
| TYPE | `Catalog` | `src/services/env_setup/platform_rows.py:228` | 类型注解 | 块内 |
| TYPE | `Catalog` | `src/ui/_guide/_platform.py:58` | 类型注解 | 块外 |
| TYPE | `Catalog` | `src/ui/_guide/_platform.py:112` | 引用 | 块外 |
| TOOL | `load_catalog` | `src/ui/_guide/_catalog_task.py:30` | 调用 | 块外 |
| TOOL | `credential_of` | `src/ui/_guide/_form.py:210` | 调用 | 块外 |
| TOOL | `credential_of` | `src/ui/_guide/_form.py:265` | 调用 | 块外 |
| TOOL | `load_adapter_manifests` | `src/bootstrap/_slot.py:181` | 调用 | 块外 |
| TOOL | `load_adapter_manifests` | `src/bot/_adapter_host/_parts.py:34` | 调用 | 块外 |
| TOOL | `load_adapter_manifests` | `src/services/adapter_credential.py:20` | 调用 | 块内 |
| TOOL | `load_adapter_manifests` | `src/services/env_setup/platform_rows.py:253` | 调用 | 块内 |
| TOOL | `load_adapter_manifests` | `src/services/profile_store.py:43` | 调用 | 块内 |
| TOOL | `tree_distributions` | `src/services/env_setup/platform_rows.py:104` | 调用 | 块内 |
| TOOL | `adapter_deps_union` | `src/services/env_setup/deps_keep.py:51` | 调用 | 块内 |
| TOOL | `installed_adapter_pins` | `src/services/env_setup/deps_keep.py:52` | 调用 | 块内 |
| TYPE | `InstalledAdapter` | `src/services/env_setup/platform_rows.py:242` | 引用 | 块内 |
| TYPE | `InstalledAdapter` | `src/services/env_setup/platform_rows.py:148` | 类型注解 | 块内 |
| TOOL | `installed_adapters` | `src/services/env_setup/platform_apply.py:48` | 调用 | 块内 |
| TOOL | `installed_adapters` | `src/services/env_setup/platform_rows.py:244` | 调用 | 块内 |
| TOOL | `is_cached` | `src/services/env_setup/platform_state.py:127` | 调用 | 块内 |
| TOOL | `is_cached` | `src/services/env_setup/platform_state.py:155` | 调用 | 块内 |
| TOOL | `download_release` | `src/services/env_setup/platform_apply.py:69` | 调用 | 块内 |
| TYPE | `WheelFile` | `src/services/env_setup/platform_apply.py:66` | 类型注解 | 块内 |
| TYPE | `WheelFile` | `src/services/env_setup/platform_apply.py:77` | 实例化 | 块内 |
| TOOL | `install_releases` | `src/services/env_setup/platform_apply.py:80` | 调用 | 块内 |
| TOOL | `sdk_requires` | `src/services/env_setup/platform_apply.py:91` | 调用 | 块内 |
| TOOL | `is_asset_installed` | `src/ui/_guide/_startup.py:36` | 调用 | 块外 |
| TOOL | `install_assets` | `src/ui/_guide/_startup.py:53` | 调用 | 块外 |
| TOOL | `remove_distributions` | `src/ui/_guide/_platform_flow.py:87` | 调用 | 块外 |
| TOOL | `install_deps` | `src/ui/_guide/_panel.py:293` | 调用 | 块外 |
| TOOL | `install_deps` | `src/ui/_guide/_startup.py:52` | 调用 | 块外 |
| TOOL | `sync_env` | `src/ui/_guide/_maintain.py:32` | 调用 | 块外 |
| TOOL | `keep_plan` | `src/ui/_guide/_maintain.py:31` | 调用 | 块外 |
| TOOL | `keep_union` | `src/services/env_setup/deps_startup.py:31` | 调用 | 块内 |
| TOOL | `keep_union` | `src/services/env_setup/platform_apply.py:53` | 调用 | 块内 |
| TOOL | `dev_dependencies` | `src/services/env_setup/deps_install.py:99` | 调用 | 块内 |
| TOOL | `plugins_roots` | `src/services/env_setup/deps_keep.py:103` | 调用 | 块内 |
| TOOL | `plugins_roots` | `src/services/env_setup/deps_startup.py:40` | 调用 | 块内 |
| TOOL | `plugins_roots` | `src/services/env_setup/deps_startup.py:58` | 调用 | 块内 |
| TOOL | `plugins_roots` | `src/ui/_guide/_panel.py:137` | 调用 | 块外 |
| TOOL | `plugins_roots` | `src/ui/_guide/_panel.py:285` | 调用 | 块外 |
| TOOL | `load_manifests` | `src/services/env_setup/deps_keep.py:103` | 调用 | 块内 |
| TOOL | `load_manifests` | `src/services/env_setup/deps_startup.py:65` | 调用 | 块内 |
| TOOL | `load_manifests` | `src/services/env_setup/deps_startup.py:46` | 调用 | 块内 |
| TOOL | `load_manifests` | `src/ui/_guide/_panel.py:142` | 调用 | 块外 |
| TOOL | `load_manifests` | `src/ui/_guide/_panel.py:286` | 调用 | 块外 |
| TOOL | `shadowed_manifests` | `src/ui/_guide/_panel.py:153` | 调用 | 块外 |
| TOOL | `catalog_digest` | `src/services/env_setup/deps_startup.py:82` | 调用 | 块内 |
| TOOL | `catalog_digest` | `src/ui/_guide/_panel.py:286` | 调用 | 块外 |
| TOOL | `panel_needed` | `src/bootstrap/_slot.py:102` | 调用 | 块外 |
| TOOL | `top_package_name` | `src/services/env_setup/deps_keep.py:82` | 调用 | 块内 |
| TOOL | `top_package_name` | `src/services/env_setup/deps_startup.py:66` | 调用 | 块内 |
| TOOL | `top_package_name` | `src/services/env_setup/deps_startup.py:74` | 调用 | 块内 |
| TOOL | `top_package_name` | `src/services/env_setup/platform_apply.py:53` | 调用 | 块内 |
| TOOL | `top_package_name` | `src/services/env_setup/platform_apply.py:54` | 引用 | 块内 |
| TOOL | `top_package_name` | `src/services/env_setup/subprocess_ops.py:53` | 调用 | 块内 |
| TOOL | `missing_global` | `src/ui/_guide/_panel.py:289` | 调用 | 块外 |
| TOOL | `target_manifests` | `src/ui/_guide/_startup.py:31` | 调用 | 块外 |
| TOOL | `disable_failed` | `src/ui/_guide/_startup.py:72` | 调用 | 块外 |
| TOOL | `instances_of` | `src/ui/_guide/_platform_flow.py:67` | 调用 | 块外 |
| TOOL | `uninstall_names` | `src/ui/_guide/_platform_flow.py:75` | 调用 | 块外 |
| TOOL | `apply_updates` | `src/ui/_guide/_platform_flow.py:40` | 调用 | 块外 |
| TYPE | `ComponentSource` | `src/services/env_setup/platform_state.py:167` | 引用 | 块内 |
| TYPE | `ComponentSource` | `src/services/env_setup/platform_state.py:123` | 引用 | 块内 |
| TYPE | `ComponentSource` | `src/services/env_setup/platform_state.py:124` | 引用 | 块内 |
| TYPE | `ComponentSource` | `src/ui/_guide/_platform_block.py:117` | 引用 | 块外 |
| TYPE | `ComponentSource` | `src/ui/_guide/_platform_text.py:21` | 引用 | 块外 |
| TYPE | `ComponentSource` | `src/ui/_guide/_platform_text.py:22` | 引用 | 块外 |
| TYPE | `ComponentSource` | `src/ui/_guide/_platform_text.py:23` | 引用 | 块外 |
| TYPE | `ComponentSource` | `src/ui/_guide/_platform_text.py:24` | 引用 | 块外 |
| TYPE | `ComponentBucket` | `src/services/env_setup/platform_state.py:71` | 引用 | 块内 |
| TYPE | `ComponentBucket` | `src/ui/_guide/_platform.py:39` | 引用 | 块外 |
| TYPE | `ComponentBucket` | `src/ui/_guide/_platform.py:40` | 引用 | 块外 |
| TYPE | `ComponentBucket` | `src/ui/_guide/_platform.py:41` | 引用 | 块外 |
| TYPE | `ComponentBucket` | `src/ui/_guide/_platform_block.py:110` | 引用 | 块外 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:80` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:93` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:114` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:133` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:148` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:161` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:62` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:80` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:93` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/services/env_setup/platform_state.py:114` | 类型注解 | 块内 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform.py:118` | 引用 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform_block.py:58` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform_block.py:59` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform_text.py:35` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform_text.py:46` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform_text.py:63` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform_text.py:92` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform_text.py:105` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_platform_text.py:92` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_versions_dialog.py:52` | 类型注解 | 块外 |
| TYPE | `ComponentRow` | `src/ui/_guide/_versions_dialog.py:53` | 类型注解 | 块外 |
| TOOL | `component_rows` | `src/ui/_guide/_platform.py:120` | 调用 | 块外 |
| TOOL | `present_platforms` | `src/ui/_guide/_form.py:38` | 调用 | 块外 |
| TYPE | `InstallOrigin` | `src/ui/_guide/_platform_text.py:29` | 引用 | 块外 |
| TYPE | `InstallOrigin` | `src/ui/_guide/_platform_text.py:30` | 引用 | 块外 |
| TYPE | `InstallOrigin` | `src/ui/_guide/_platform_text.py:31` | 引用 | 块外 |
| TYPE | `InstallOrigin` | `src/ui/_guide/_platform_text.py:54` | 类型注解 | 块外 |
| TYPE | `VersionState` | `src/ui/_guide/_platform_text.py:85` | 引用 | 块外 |
| TYPE | `VersionState` | `src/ui/_guide/_platform_text.py:86` | 引用 | 块外 |
| TYPE | `VersionState` | `src/ui/_guide/_platform_text.py:87` | 引用 | 块外 |
| TYPE | `VersionState` | `src/ui/_guide/_versions_dialog.py:149` | 引用 | 块外 |
| TYPE | `VersionState` | `src/ui/_guide/_versions_dialog.py:132` | 引用 | 块外 |
| TYPE | `VersionEntry` | `src/ui/_guide/_platform_text.py:79` | 类型注解 | 块外 |
| TYPE | `VersionEntry` | `src/ui/_guide/_versions_dialog.py:61` | 类型注解 | 块外 |
| TOOL | `update_targets` | `src/ui/_guide/_platform.py:167` | 调用 | 块外 |
| TOOL | `update_targets` | `src/ui/_guide/_platform.py:77` | 调用 | 块外 |
| TOOL | `update_target` | `src/ui/_guide/_platform_block.py:66` | 调用 | 块外 |
| TOOL | `release_blocked` | `src/ui/_guide/_platform_text.py:102` | 调用 | 块外 |
| TOOL | `source_origin` | `src/ui/_guide/_platform_block.py:91` | 调用 | 块外 |
| TOOL | `version_entries` | `src/ui/_guide/_versions_dialog.py:123` | 调用 | 块外 |
| MSG | `deps_text` | `src/ui/_guide/_platform_block.py:96` | 调用 | 块外 |
| TYPE | `ProgressCallback` | `src/services/env_setup/_wheel_install.py:54` | 类型注解 | 块内 |
| TYPE | `ProgressCallback` | `src/services/env_setup/assets.py:53` | 类型注解 | 块内 |
| TYPE | `ProgressCallback` | `src/services/env_setup/deps_install.py:33` | 类型注解 | 块内 |
| TYPE | `ProgressCallback` | `src/services/env_setup/deps_install.py:61` | 类型注解 | 块内 |
| TYPE | `ProgressCallback` | `src/services/env_setup/deps_install.py:135` | 类型注解 | 块内 |
| TYPE | `ProgressCallback` | `src/services/env_setup/platform_apply.py:60` | 类型注解 | 块内 |
| TYPE | `ProgressCallback` | `src/ui/_guide/_maintain.py:26` | 类型注解 | 块外 |
| TYPE | `ProgressCallback` | `src/ui/_guide/_maintain.py:44` | 类型注解 | 块外 |
| TYPE | `ProgressCallback` | `src/ui/_guide/_startup.py:44` | 类型注解 | 块外 |
| TOOL | `emit` | `src/services/env_setup/assets.py:64` | 调用 | 块内 |
| TOOL | `emit` | `src/services/env_setup/deps_install.py:147` | 调用 | 块内 |
| TOOL | `emit` | `src/services/env_setup/deps_install.py:149` | 调用 | 块内 |
| TOOL | `emit` | `src/services/env_setup/deps_install.py:173` | 调用 | 块内 |
| TOOL | `emit` | `src/services/env_setup/deps_install.py:184` | 调用 | 块内 |
| TOOL | `emit` | `src/ui/_guide/_startup.py:49` | 调用 | 块外 |
| TOOL | `is_pin_installed` | `src/services/env_setup/deps_install.py:126` | 调用 | 块内 |
| TOOL | `is_pin_installed` | `src/services/env_setup/deps_install.py:99` | 调用 | 块内 |
| TOOL | `is_pin_installed` | `src/services/env_setup/deps_startup.py:31` | 调用 | 块内 |
| TOOL | `is_pin_installed` | `src/ui/_guide/_panel.py:75` | 调用 | 块外 |
| TOOL | `is_pin_installed` | `src/ui/_guide/_startup.py:32` | 调用 | 块外 |
| TOOL | `degraded` | `src/services/env_setup/_wheel_install.py:70` | 调用 | 块内 |
| TOOL | `degraded` | `src/services/env_setup/assets.py:68` | 调用 | 块内 |
| TOOL | `degraded` | `src/services/env_setup/deps_install.py:45` | 调用 | 块内 |
| TOOL | `degraded` | `src/services/env_setup/deps_install.py:71` | 调用 | 块内 |
| TOOL | `clean_cache` | `src/ui/_guide/_maintain.py:46` | 调用 | 块外 |
| TOOL | `with_index_retry` | `src/services/env_setup/_wheel_install.py:84` | 调用 | 块内 |
| TOOL | `with_index_retry` | `src/services/env_setup/_wheel_install.py:96` | 调用 | 块内 |
| TOOL | `with_index_retry` | `src/services/env_setup/deps_install.py:82` | 调用 | 块内 |
| TOOL | `with_index_retry` | `src/services/env_setup/deps_install.py:185` | 调用 | 块内 |
| TOOL | `with_index_retry` | `src/services/env_setup/deps_install.py:89` | 调用 | 块内 |
| TOOL | `with_index_retry` | `src/services/env_setup/deps_install.py:174` | 调用 | 块内 |
| TOOL | `run_uv_once` | `src/services/env_setup/deps_install.py:50` | 调用 | 块内 |
| TOOL | `run_uv_once` | `src/services/env_setup/deps_install.py:55` | 调用 | 块内 |
| LOG | `log_ops` | `src/ui/_guide/_catalog_task.py:32` | 调用 | 块外 |
| LOG | `log_ops` | `src/ui/_guide/_catalog_task.py:37` | 调用 | 块外 |
| LOG | `log_ops` | `src/ui/_guide/_progress.py:72` | 调用 | 块外 |
| LOG | `log_ops` | `src/ui/_guide/_versions_task.py:35` | 调用 | 块外 |
| LOG | `log_ops` | `src/ui/_guide/_versions_task.py:41` | 调用 | 块外 |
| TOOL | `run_process` | `src/services/env_setup/assets.py:73` | 调用 | 块内 |
| TOOL | `capture_output` | `src/services/env_setup/assets.py:32` | 调用 | 块内 |
| PATH | `RUNTIME_DIR` | `src/services/env_setup/subprocess_ops.py:26` | 引用 | 块内 |
| PATH | `RUNTIME_DIR` | `src/services/release_feed.py:186` | 引用 | 块内 |
| PATH | `UV_INDEX_URLS` | `src/services/env_setup/subprocess_ops.py:95` | 引用 | 块内 |
| PATH | `PLAYWRIGHT_CDN` | `src/services/env_setup/assets.py:72` | 引用 | 块内 |
| PATH | `GITHUB_MIRRORS` | `src/services/env_setup/platform_apply.py:69` | 引用 | 块内 |
| PATH | `UV_CACHE_DIR` | `src/services/env_setup/subprocess_ops.py:75` | 引用 | 块内 |
| PATH | `UV_CACHE_DIR` | `src/services/env_setup/subprocess_ops.py:71` | 引用 | 块内 |
| PATH | `WHEELS_DIR` | `src/services/env_setup/_wheel_install.py:45` | 引用 | 块内 |
| PATH | `WHEELS_DIR` | `src/services/env_setup/_wheel_install.py:71` | 引用 | 块内 |
| PATH | `WHEELS_DIR` | `src/services/env_setup/platform_apply.py:69` | 引用 | 块内 |
| PATH | `WHEELS_DIR` | `src/services/env_setup/platform_state.py:127` | 引用 | 块内 |
| PATH | `WHEELS_DIR` | `src/services/env_setup/platform_state.py:155` | 引用 | 块内 |
| TOOL | `find_uv` | `src/services/env_setup/subprocess_ops.py:117` | 调用 | 块内 |
| TOOL | `python_target` | `src/services/env_setup/assets.py:30` | 调用 | 块内 |
| TOOL | `python_target` | `src/services/env_setup/assets.py:87` | 调用 | 块内 |
| CFG | `PIP_FLAGS` | `src/services/env_setup/_wheel_install.py:43` | 引用 | 块内 |
| CFG | `PIP_FLAGS` | `src/services/env_setup/deps_install.py:49` | 引用 | 块内 |
| CFG | `PIP_FLAGS` | `src/services/env_setup/deps_install.py:76` | 引用 | 块内 |
| CFG | `PIP_FLAGS` | `src/services/env_setup/deps_install.py:167` | 引用 | 块内 |
| CFG | `PIP_FLAGS` | `src/services/env_setup/deps_install.py:179` | 引用 | 块内 |
| TOOL | `dev_mode` | `src/services/env_setup/_wheel_install.py:69` | 调用 | 块内 |
| TOOL | `dev_mode` | `src/services/env_setup/assets.py:67` | 调用 | 块内 |
| TOOL | `dev_mode` | `src/services/env_setup/deps_install.py:44` | 调用 | 块内 |
| TOOL | `dev_mode` | `src/services/env_setup/deps_install.py:70` | 调用 | 块内 |
| TOOL | `dev_mode` | `src/services/env_setup/deps_install.py:148` | 调用 | 块内 |
| TOOL | `dev_mode` | `src/services/env_setup/subprocess_ops.py:70` | 调用 | 块内 |
| TOOL | `dev_mode` | `src/ui/_guide/_panel.py:78` | 调用 | 块外 |
| TOOL | `dev_mode` | `src/ui/_guide/_panel.py:288` | 调用 | 块外 |
| TOOL | `dev_mode` | `src/ui/_guide/_startup.py:64` | 调用 | 块外 |
| TOOL | `uv_cmd` | `src/services/env_setup/_wheel_install.py:71` | 调用 | 块内 |
| TOOL | `uv_cmd` | `src/services/env_setup/deps_install.py:45` | 调用 | 块内 |
| TOOL | `uv_cmd` | `src/services/env_setup/deps_install.py:71` | 调用 | 块内 |
| TOOL | `uv_cmd` | `src/services/env_setup/subprocess_ops.py:71` | 调用 | 块内 |
| TOOL | `py_cmd` | `src/services/env_setup/assets.py:68` | 调用 | 块内 |
| TOOL | `list_profiles` | `src/services/env_setup/platform_apply.py:35` | 调用 | 块内 |
| TOOL | `list_profiles` | `src/ui/_guide/_picker.py:127` | 调用 | 块外 |
| TOOL | `touch_profile` | `src/ui/_guide/_picker.py:169` | 调用 | 块外 |
| TOOL | `remark_of` | `src/ui/_guide/_launch.py:36` | 调用 | 块外 |
| TOOL | `create_profile` | `src/ui/_guide/_form.py:241` | 调用 | 块外 |
| TOOL | `update_profile` | `src/ui/_guide/_form.py:297` | 调用 | 块外 |
| TOOL | `delete_profile` | `src/ui/_guide/_picker.py:223` | 调用 | 块外 |
| TYPE | `ReleaseNote` | `src/ui/_dialogs/_release_notes.py:32` | 类型注解 | 块外 |
| TYPE | `ReleaseNote` | `src/ui/_dialogs/_release_notes.py:63` | 类型注解 | 块外 |
| TYPE | `ReleaseNote` | `src/ui/_guide/_versions_dialog.py:116` | 类型注解 | 块外 |
| TOOL | `release_history` | `src/ui/_windows/_controllers/_release_notes.py:36` | 调用 | 块外 |
| TOOL | `component_notes` | `src/ui/_guide/_versions_task.py:33` | 调用 | 块外 |
| OTHER | `version_of_tag` | `src/ui/_guide/_versions_dialog.py:122` | 调用 | 块外 |
| TOOL | `check_latest` | `src/ui/_windows/_controllers/_release_notes.py:48` | 调用 | 块外 |
| TASK | `TaskLedger` | `src/bot/_managers/_service.py:83` | 实例化 | 块外 |
| TASK | `TaskLedger` | `src/services/tasks/_service.py:139` | 类型注解 | 块内 |
| TASK | `TaskLedger` | `src/services/tasks/_service.py:31` | 类型注解 | 块内 |
| TASK | `HotQueue` | `src/services/tasks/_service.py:40` | 实例化 | 块内 |
| TASK | `configure_task_service` | `src/bot/_managers/_service.py:81` | 调用 | 块外 |
| TASK | `get_task_service` | `src/bot/_task_queue_host.py:19` | 调用 | 块外 |
| TASK | `get_task_service` | `src/bot/_task_queue_host.py:15` | 调用 | 块外 |
| TASK | `get_task_service` | `src/bot/_task_queue_host.py:23` | 调用 | 块外 |
| TASK | `get_task_service` | `src/bot/_task_queue_host.py:27` | 调用 | 块外 |
| TASK | `get_task_service` | `src/bot/_task_queue_host.py:34` | 调用 | 块外 |
| PATH | `APP_ICON_PATH` | `src/ui/_lifecycle/_app.py:19` | 调用 | 块外 |
| PATH | `APP_ICON_PATH` | `src/ui/_lifecycle/_app.py:20` | 引用 | 块外 |
| TOOL | `write_text_atomic` | `src/system/migrations/_runner.py:116` | 调用 | 块内 |
| TOOL | `write_text_atomic` | `src/system/profile_env.py:112` | 调用 | 块内 |
| TOOL | `write_text_atomic` | `src/utils/config/__init__.py:136` | 调用 | 块外 |
| TOOL | `write_text_atomic` | `src/utils/config/_files.py:69` | 调用 | 块外 |
| TOOL | `write_text_atomic` | `src/utils/config/_files.py:70` | 调用 | 块外 |
| TOOL | `write_text_atomic` | `src/utils/config/_io.py:50` | 调用 | 块外 |
| TOOL | `write_text_atomic` | `src/utils/config/_pending.py:53` | 调用 | 块外 |
| TOOL | `write_bytes_atomic` | `src/utils/config/_files.py:74` | 调用 | 块外 |
| TOOL | `file_digest` | `src/services/env_setup/_wheel_fetch.py:106` | 调用 | 块内 |
| TOOL | `file_digest` | `src/services/env_setup/_wheel_fetch.py:152` | 调用 | 块内 |
| TOOL | `text_digest` | `src/bot/_managers/_initialization.py:109` | 调用 | 块外 |
| TOOL | `text_digest` | `src/bot/_managers/_initialization.py:136` | 调用 | 块外 |
| TOOL | `text_digest` | `src/data/_migrations/_runner.py:143` | 调用 | 块外 |
| TOOL | `text_digest` | `src/utils/_config_body.py:99` | 调用 | 块外 |
| TOOL | `text_digest` | `src/utils/_config_body.py:119` | 调用 | 块外 |
| TOOL | `lines_digest` | `src/services/env_setup/deps_manifest.py:128` | 调用 | 块内 |
| TOOL | `installed_version` | `src/services/env_setup/_wheel_install.py:109` | 调用 | 块内 |
| TOOL | `installed_version` | `src/services/env_setup/deps_keep.py:62` | 调用 | 块内 |
| TOOL | `installed_version` | `src/services/env_setup/platform_apply.py:95` | 调用 | 块内 |
| TOOL | `installed_version` | `src/services/env_setup/platform_rows.py:107` | 调用 | 块内 |
| TOOL | `installed_version` | `src/services/env_setup/platform_state.py:172` | 调用 | 块内 |
| TOOL | `requires_of` | `src/services/adapter_manifest.py:152` | 调用 | 块内 |
| TOOL | `requires_of` | `src/services/adapter_manifest.py:203` | 调用 | 块内 |
| TOOL | `requires_of` | `src/services/env_setup/_wheel_install.py:147` | 调用 | 块内 |
| TOOL | `requires_of` | `src/system/plugin_declaration.py:54` | 调用 | 块内 |
| TOOL | `acquire_instance_lock` | `src/bootstrap/_slot.py:69` | 调用 | 块外 |
| TOOL | `acquire_instance_lock` | `src/bootstrap/_slot.py:93` | 调用 | 块外 |
| TOOL | `is_instance_running` | `src/ui/_guide/_picker.py:149` | 调用 | 块外 |
| TOOL | `is_instance_running` | `src/ui/_guide/_picker.py:159` | 调用 | 块外 |
| TOOL | `acquire_bootstrap_lock` | `src/bootstrap/_slot.py:78` | 调用 | 块外 |
| TOOL | `release_bootstrap_lock` | `src/bootstrap/_slot.py:110` | 调用 | 块外 |
| PATH | `HTTP_SCHEME` | `src/utils/network/_proxy.py:44` | 引用 | 块外 |
| PATH | `HTTPS_SCHEME` | `src/services/adapter_catalog.py:107` | 引用 | 块内 |
| PATH | `GITHUB` | `src/services/adapter_catalog.py:247` | 引用 | 块内 |
| PATH | `GITHUB` | `src/services/release_feed.py:82` | 引用 | 块内 |
| PATH | `GITHUB` | `src/services/release_feed.py:82` | 引用 | 块内 |
| PATH | `GITHUB` | `src/services/release_feed.py:161` | 调用 | 块内 |
| PATH | `GITHUB` | `src/utils/network/_github.py:15` | 引用 | 块外 |
| PATH | `GITHUB` | `src/utils/network/_github.py:31` | 引用 | 块外 |
| PATH | `GITHUB` | `src/utils/network/_github.py:40` | 引用 | 块外 |
| TOOL | `mirror_sources` | `src/services/env_setup/_wheel_fetch.py:138` | 调用 | 块内 |
| TYPE | `MigrationInstance` | `src/system/migrations/_0001_old_layout.py:38` | 类型注解 | 块内 |
| TYPE | `MigrationInstance` | `src/system/migrations/_0001_old_layout.py:47` | 类型注解 | 块内 |
| TYPE | `MigrationInstance` | `src/system/migrations/_0002_ai_layout.py:56` | 类型注解 | 块内 |
| TYPE | `MigrationInstance` | `src/system/migrations/_0002_ai_layout.py:66` | 类型注解 | 块内 |
| TYPE | `MigrationInstance` | `src/system/migrations/_0002_ai_layout.py:252` | 类型注解 | 块内 |
| TYPE | `MigrationInstance` | `src/system/migrations/_0003_data_layout.py:28` | 类型注解 | 块内 |
| TYPE | `MigrationInstance` | `src/system/migrations/_0003_data_layout.py:38` | 类型注解 | 块内 |
| MIGRATE | `run_instance` | `src/bootstrap/_slot.py:54` | 调用 | 块外 |
| TOOL | `render` | `src/system/migrations/_runner.py:109` | 调用 | 块内 |
| TOOL | `mount_package` | `src/utils/plugin/_manifest.py:80` | 调用 | 块外 |
| TOOL | `mount_module` | `src/utils/plugin/_manifest.py:115` | 调用 | 块外 |
| MSG | `describe` | `src/bootstrap/_slot.py:247` | 调用 | 块外 |
| MSG | `describe` | `src/bootstrap/_slot.py:175` | 调用 | 块外 |
| MSG | `describe` | `src/bootstrap/_slot.py:190` | 调用 | 块外 |
| MSG | `describe` | `src/bootstrap/_slot.py:187` | 调用 | 块外 |
| MSG | `describe` | `src/bot/_main.py:120` | 调用 | 块外 |
| MSG | `describe` | `src/system/startup_guard.py:23` | 调用 | 块内 |
| UI | `show_error` | `src/bootstrap/_slot.py:247` | 调用 | 块外 |
| UI | `show_error` | `src/system/startup_guard.py:23` | 调用 | 块内 |
| EX | `PluginDeclarationError` | `src/services/env_setup/deps_manifest.py:78` | 引用 | 块内 |
| EX | `PluginDeclarationError` | `src/utils/plugin/_manifest.py:135` | 引用 | 块外 |
| EX | `PluginSdkError` | `src/utils/plugin/_manifest.py:133` | 引用 | 块外 |
| PLUGIN | `read_plugin_manifest` | `src/services/env_setup/deps_manifest.py:71` | 调用 | 块内 |
| PLUGIN | `read_plugin_manifest` | `src/utils/plugin/_manifest.py:130` | 调用 | 块外 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/services/env_setup/deps_manifest.py:42` | 引用 | 块内 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/services/env_setup/deps_manifest.py:45` | 引用 | 块内 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/services/env_setup/deps_manifest.py:75` | 引用 | 块内 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/utils/external_scope.py:24` | 引用 | 块外 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/utils/plugin/_manifest.py:54` | 引用 | 块外 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/utils/plugin/_manifest.py:76` | 引用 | 块外 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/utils/plugin/_manifest.py:131` | 引用 | 块外 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/utils/plugin/_manifest.py:196` | 引用 | 块外 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/utils/plugin/_manifest.py:194` | 引用 | 块外 |
| PATH | `BUNDLED_PLUGINS_PKG` | `src/utils/plugin/_register.py:149` | 引用 | 块外 |
| PATH | `INSTALLED_PLUGINS_DIR` | `src/services/env_setup/deps_manifest.py:48` | 引用 | 块内 |
| PATH | `INSTALLED_PLUGINS_DIR` | `src/utils/plugin/_manifest.py:62` | 引用 | 块外 |
| PATH | `INSTALLED_PLUGINS_PKG` | `src/services/env_setup/deps_manifest.py:50` | 引用 | 块内 |
| PATH | `INSTALLED_PLUGINS_PKG` | `src/utils/plugin/_manifest.py:80` | 引用 | 块外 |
| PATH | `INSTALLED_PLUGINS_PKG` | `src/utils/plugin/_manifest.py:81` | 引用 | 块外 |
| CFG | `BUNDLED_PLUGINS` | `src/services/env_setup/deps_manifest.py:140` | 引用 | 块内 |
| CFG | `BUNDLED_PLUGINS` | `src/ui/_guide/_panel.py:190` | 引用 | 块外 |
| CFG | `BUNDLED_PLUGINS` | `src/ui/_guide/_panel.py:246` | 引用 | 块外 |
| CFG | `BUNDLED_PLUGINS` | `src/ui/_guide/_panel.py:271` | 引用 | 块外 |
| CFG | `BUNDLED_PLUGINS` | `src/utils/plugin/_manifest.py:196` | 引用 | 块外 |
| CFG | `BUNDLED_PLUGINS` | `src/utils/plugin/_register.py:78` | 引用 | 块外 |
| CFG | `BUNDLED_PRIORITY_TABLE` | `src/utils/plugin/_manifest.py:157` | 调用 | 块外 |
| PLUGIN | `is_plugin_enabled` | `src/services/env_setup/deps_keep.py:109` | 调用 | 块内 |
| PLUGIN | `is_plugin_enabled` | `src/services/env_setup/deps_startup.py:47` | 调用 | 块内 |
| PLUGIN | `is_plugin_enabled` | `src/ui/_guide/_panel.py:152` | 调用 | 块外 |
| PLUGIN | `is_plugin_enabled` | `src/utils/plugin/_manifest.py:152` | 调用 | 块外 |
| PLUGIN | `resolve_claims` | `src/ui/_guide/_panel.py:148` | 调用 | 块外 |
| PLUGIN | `resolve_claims` | `src/ui/_guide/_panel.py:239` | 调用 | 块外 |
| PLUGIN | `resolve_claims` | `src/utils/plugin/_manifest.py:205` | 调用 | 块外 |
| CFG | `PLUGINS_BLOCK_KEY` | `src/system/migrations/_0001_old_layout.py:170` | 引用 | 块内 |
| PLUGIN | `StateKeys` | `src/services/env_setup/deps_keep.py:107` | 引用 | 块内 |
| PLUGIN | `StateKeys` | `src/services/env_setup/deps_manifest.py:162` | 引用 | 块内 |
| PLUGIN | `StateKeys` | `src/services/env_setup/deps_startup.py:43` | 引用 | 块内 |
| PLUGIN | `StateKeys` | `src/services/env_setup/deps_startup.py:61` | 引用 | 块内 |
| PLUGIN | `StateKeys` | `src/system/migrations/_0001_old_layout.py:180` | 引用 | 块内 |
| PLUGIN | `StateKeys` | `src/system/migrations/_0001_old_layout.py:182` | 引用 | 块内 |
| PLUGIN | `StateKeys` | `src/ui/_guide/_panel.py:141` | 引用 | 块外 |
| PLUGIN | `StateKeys` | `src/utils/plugin/_manifest.py:200` | 引用 | 块外 |
| PATH | `state_path_of` | `src/services/env_setup/deps_manifest.py:162` | 调用 | 块内 |
| PATH | `state_path_of` | `src/services/env_setup/deps_startup.py:43` | 调用 | 块内 |
| PATH | `state_path_of` | `src/services/env_setup/deps_startup.py:61` | 调用 | 块内 |
| PATH | `state_path_of` | `src/services/env_setup/deps_startup.py:82` | 调用 | 块内 |
| PATH | `state_path_of` | `src/ui/_guide/_panel.py:141` | 调用 | 块外 |
| PATH | `state_path_of` | `src/ui/_guide/_panel.py:287` | 调用 | 块外 |
| PLUGIN | `load_instance_enabled` | `src/services/env_setup/deps_keep.py:107` | 调用 | 块内 |
| PLUGIN | `load_instance_enabled` | `src/services/env_setup/deps_startup.py:43` | 调用 | 块内 |
| PLUGIN | `load_instance_enabled` | `src/services/env_setup/deps_startup.py:61` | 调用 | 块内 |
| PLUGIN | `load_instance_enabled` | `src/ui/_guide/_panel.py:141` | 调用 | 块外 |
| PLUGIN | `load_instance_enabled` | `src/utils/plugin/_manifest.py:200` | 调用 | 块外 |
| PLUGIN | `load_instance_catalog` | `src/services/env_setup/deps_manifest.py:162` | 调用 | 块内 |
| PLUGIN | `save_state` | `src/services/env_setup/deps_startup.py:82` | 调用 | 块内 |
| PLUGIN | `save_state` | `src/system/migrations/_0001_old_layout.py:188` | 调用 | 块内 |
| PLUGIN | `save_state` | `src/ui/_guide/_panel.py:287` | 调用 | 块外 |
| TOOL | `popen_hidden` | `src/services/env_setup/subprocess_ops.py:195` | 调用 | 块内 |
| TOOL | `run_hidden` | `src/services/env_setup/subprocess_ops.py:240` | 调用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/services/env_setup/deps_keep.py:107` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/services/profile_store.py:26` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/system/migrations/_0001_old_layout.py:164` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/system/migrations/_0001_old_layout.py:167` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/system/migrations/_0001_old_layout.py:194` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/system/migrations/_0002_ai_layout.py:256` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/system/migrations/_0002_ai_layout.py:259` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/system/migrations/_0002_ai_layout.py:271` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/system/migrations/_0002_ai_layout.py:273` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/system/plugin_state.py:33` | 引用 | 块内 |
| PATH | `INSTANCE_PROFILE_NAME` | `src/utils/plugin/_manifest.py:219` | 引用 | 块外 |
| PATH | `ASSET_FONT_NAME` | `src/bot/_paths_host.py:17` | 引用 | 块外 |
| PATH | `ASSET_FONT_NAME` | `src/skin/theme/_global.py:43` | 类型注解 | 块外 |
| PATH | `ASSET_EMOJI_FONT_NAME` | `src/skin/theme/_global.py:44` | 类型注解 | 块外 |
| CFG | `TOKEN_KEY` | `src/services/profile_store.py:112` | 引用 | 块内 |
| CFG | `TOKEN_KEY` | `src/services/profile_store.py:97` | 引用 | 块内 |
| CFG | `OWNER_KEY` | `src/services/profile_store.py:114` | 引用 | 块内 |
| CFG | `OWNER_KEY` | `src/services/profile_store.py:99` | 引用 | 块内 |
| CFG | `OWNER_KEY` | `src/system/migrations/_0002_ai_layout.py:261` | 引用 | 块内 |
| CFG | `OWNER_KEY` | `src/system/migrations/_0002_ai_layout.py:265` | 引用 | 块内 |
| CFG | `OWNER_KEY` | `src/system/migrations/_0002_ai_layout.py:271` | 引用 | 块内 |
| CFG | `OWNER_KEY` | `src/system/migrations/_0002_ai_layout.py:273` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/bootstrap/_warmup.py:24` | 引用 | 块外 |
| PATH | `ROOT_DIR` | `src/services/adapter_manifest.py:102` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/services/env_setup/deps_install.py:130` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/services/env_setup/deps_manifest.py:48` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/services/env_setup/platform_rows.py:144` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/services/env_setup/toolchain.py:20` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/services/env_setup/toolchain.py:56` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/system/tool_settings.py:16` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/system/tool_settings.py:18` | 引用 | 块内 |
| PATH | `ROOT_DIR` | `src/utils/plugin/_manifest.py:62` | 引用 | 块外 |
| PATH | `INSTANCES_DIR` | `src/services/env_setup/deps_keep.py:100` | 调用 | 块内 |
| PATH | `INSTANCES_DIR` | `src/services/env_setup/deps_keep.py:104` | 调用 | 块内 |
| PATH | `INSTANCES_DIR` | `src/services/profile_store.py:46` | 调用 | 块内 |
| PATH | `INSTANCES_DIR` | `src/services/profile_store.py:49` | 调用 | 块内 |
| PATH | `ASSETS_DIR` | `src/bot/_paths_host.py:17` | 引用 | 块外 |
| PATH | `ASSETS_DIR` | `src/skin/theme/_global.py:43` | 类型注解 | 块外 |
| PATH | `ASSETS_DIR` | `src/skin/theme/_global.py:44` | 类型注解 | 块外 |
| PATH | `ASSETS_DIR` | `src/system/app_identity.py:15` | 引用 | 块内 |
| CFG | `get_profile` | `src/bootstrap/_slot.py:66` | 调用 | 块外 |
| CFG | `get_profile` | `src/bootstrap/_slot.py:268` | 调用 | 块外 |
| CFG | `get_profile` | `src/bot/_access_host.py:55` | 调用 | 块外 |
| CFG | `get_profile` | `src/bot/_main.py:92` | 调用 | 块外 |
| CFG | `get_profile` | `src/bot/_managers/_apply.py:43` | 调用 | 块外 |
| CFG | `get_profile` | `src/system/instance_lock.py:42` | 调用 | 块内 |
| CFG | `get_profile` | `src/ui/_dialogs/_settings/__init__.py:288` | 调用 | 块外 |
| CFG | `get_profile` | `src/ui/_primitives/_dialog.py:36` | 调用 | 块外 |
| CFG | `get_profile` | `src/ui/_windows/_controllers/_diagnose.py:114` | 调用 | 块外 |
| CFG | `get_profile` | `src/utils/config_state.py:84` | 调用 | 块外 |
| CFG | `get_profile` | `src/utils/config_state.py:92` | 调用 | 块外 |
| CFG | `get_profile` | `src/utils/paths.py:12` | 调用 | 块外 |
| CFG | `set_profile` | `src/bootstrap/_slot.py:90` | 调用 | 块外 |
| PATH | `profile_dir` | `src/bootstrap/_slot.py:54` | 调用 | 块外 |
| PATH | `profile_dir` | `src/services/profile_store.py:91` | 调用 | 块内 |
| PATH | `profile_dir` | `src/services/profile_store.py:124` | 调用 | 块内 |
| PATH | `profile_dir` | `src/system/plugin_state.py:33` | 调用 | 块内 |
| PATH | `profile_dir` | `src/utils/config_state.py:92` | 调用 | 块外 |
| PATH | `profile_dir` | `src/utils/paths.py:17` | 调用 | 块外 |
| TOOL | `read_profile_file` | `src/system/migrations/_0001_old_layout.py:165` | 调用 | 块内 |
| TOOL | `read_profile_file` | `src/system/migrations/_0002_ai_layout.py:257` | 调用 | 块内 |
| TOOL | `read_profile_file` | `src/system/plugin_state.py:69` | 调用 | 块内 |
| TOOL | `read_profile_file` | `src/system/plugin_state.py:82` | 调用 | 块内 |
| TOOL | `write_profile_file` | `src/system/migrations/_0002_ai_layout.py:267` | 调用 | 块内 |
| TOOL | `write_profile_file` | `src/system/plugin_state.py:74` | 调用 | 块内 |
| CFG | `read_profile_data` | `src/services/profile_store.py:69` | 调用 | 块内 |
| CFG | `read_profile_data` | `src/services/profile_store.py:111` | 调用 | 块内 |
| CFG | `read_profile_data` | `src/services/profile_store.py:54` | 调用 | 块内 |
| CFG | `read_profile_data` | `src/services/profile_store.py:81` | 调用 | 块内 |
| CFG | `write_profile_data` | `src/services/profile_store.py:94` | 调用 | 块内 |
| CFG | `write_profile_data` | `src/services/profile_store.py:115` | 调用 | 块内 |
| CFG | `write_profile_data` | `src/services/profile_store.py:74` | 调用 | 块内 |
| CFG | `read_token` | `src/bot/_managers/_apply.py:43` | 调用 | 块外 |
| CFG | `read_token` | `src/ui/_dialogs/_settings/__init__.py:288` | 调用 | 块外 |
| CFG | `read_token` | `src/ui/_guide/_form.py:261` | 调用 | 块外 |
| CFG | `read_token` | `src/ui/_windows/_controllers/_diagnose.py:114` | 调用 | 块外 |
| CFG | `read_owner` | `src/bot/_access_host.py:55` | 调用 | 块外 |
| CFG | `read_owner` | `src/ui/_guide/_form.py:262` | 调用 | 块外 |
| CFG | `read_owner` | `src/utils/config_state.py:84` | 调用 | 块外 |
| TOOL | `read_proxy_registry` | `src/utils/network/_proxy.py:52` | 调用 | 块外 |
| UI | `open_directory` | `src/ui/_dialogs/_file_row.py:139` | 调用 | 块外 |
| UI | `open_directory` | `src/ui/_windows/_controllers/_system.py:28` | 调用 | 块外 |
| UI | `drop_topmost` | `src/ui/_primitives/_dialog.py:104` | 调用 | 块外 |
| TOOL | `read_toml` | `src/services/adapter_manifest.py:130` | 调用 | 块内 |
| TOOL | `read_toml` | `src/system/plugin_declaration.py:78` | 调用 | 块内 |
| TOOL | `read_toml` | `src/system/tool_settings.py:62` | 调用 | 块内 |
| TOOL | `read_toml` | `src/system/tool_settings.py:31` | 调用 | 块内 |
| CFG | `BARE_KEY` | `src/system/migrations/_toml.py:87` | 调用 | 块内 |
| CFG | `BARE_KEY` | `src/utils/config/_io.py:165` | 调用 | 块外 |
| CFG | `STRING_ESCAPES` | `src/system/migrations/_toml.py:93` | 调用 | 块内 |
| CFG | `STRING_ESCAPES` | `src/utils/config/_io.py:176` | 调用 | 块外 |
| PATH | `DEVTOOLS_DECLARATION` | `src/services/env_setup/deps_keep.py:40` | 引用 | 块内 |
| CFG | `declaration` | `src/services/env_setup/deps_keep.py:40` | 调用 | 块内 |
| CFG | `declaration` | `src/services/env_setup/deps_keep.py:71` | 调用 | 块内 |
| CFG | `declaration` | `src/services/release_feed.py:101` | 调用 | 块内 |
| CFG | `project_value` | `src/services/env_setup/deps_install.py:123` | 调用 | 块内 |
| CFG | `project_value` | `src/services/env_setup/platform_rows.py:144` | 调用 | 块内 |
| CFG | `tool_setting` | `src/services/env_setup/toolchain.py:31` | 调用 | 块内 |
| CFG | `tool_setting` | `src/services/env_setup/toolchain.py:34` | 调用 | 块内 |
| CFG | `tool_setting` | `src/services/env_setup/toolchain.py:37` | 调用 | 块内 |
| CFG | `tool_setting` | `src/services/env_setup/toolchain.py:39` | 调用 | 块内 |
| CFG | `declared_dependencies` | `src/services/adapter_manifest.py:144` | 调用 | 块内 |
| CFG | `declared_dependencies` | `src/system/plugin_declaration.py:92` | 调用 | 块内 |
| OTHER | `is_upgrade` | `src/services/env_setup/platform_rows.py:207` | 调用 | 块内 |
| OTHER | `is_upgrade` | `src/services/release_feed.py:279` | 调用 | 块内 |
| OTHER | `requires_met` | `src/bot/_adapter_host/_parts.py:58` | 调用 | 块外 |
| OTHER | `requires_met` | `src/services/env_setup/platform_apply.py:96` | 调用 | 块内 |
| OTHER | `requires_met` | `src/services/env_setup/platform_state.py:106` | 调用 | 块内 |
| OTHER | `requires_met` | `src/services/env_setup/platform_state.py:176` | 调用 | 块内 |
| OTHER | `requires_met` | `src/system/plugin_declaration.py:57` | 调用 | 块内 |
| OTHER | `over_ceiling` | `src/services/env_setup/platform_state.py:108` | 调用 | 块内 |


## 四、重复候选

两类比较都做了：先按 `ast.unparse` 规范化函数体、类体与常量值逐对比，再人工看同用途。D0-D2 为「可合并/可评估合并」，D3 边界副本单列，D4 同字面不同义单列。

### 4.1 D0-D2 候选

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C-01 | MIGRATE | `_BACKUP_SUFFIX` `src/system/migrations/_0001_old_layout.py:35` | `src/system/migrations/_0002_ai_layout.py:53`、`src/system/migrations/_runner.py:28` | 三处 `.bak` 同值同义，都用于写回前改名留底（`_0001:184`、`_0001:201`、`_0002:262`、`_runner:113`、`_runner:123`）；规范化值完全相同 | D0 | `src/system/migrations/_runner.py`（迁移公共常量） | 高 |
| C-02 | MIGRATE | `_find_block` `src/system/migrations/_0001_old_layout.py:131` | `_find_block` `src/system/migrations/_0002_ai_layout.py:188` | 同一「按 id 在来源块数组里找块」循环；前者对 id 取 `str(element.get("id",""))` 比较并带 docstring，后者直接 `block.get("id") == source`，返回值契约一致 | D1 | `src/system/migrations/_runner.py` 或迁移公共模块 | 高 |
| C-03 | TOOL | `_platform_of` `src/services/adapter_catalog.py:169` | `_platform_of` `src/services/adapter_manifest.py:253` | 同角色「自报串转 `PlatformCode`，空值交出 `None`」；A 先判 `isinstance(raw, str)` 且拒空串，B 只判假值，参数类型 `Any` 对 `str` | D1 | `src/services/adapter_catalog.py` | 中 |
| C-04 | MIGRATE | `_CONFIG_NAME`/`_CONFIG_DIR_NAME` `src/system/migrations/_runner.py:26-27` | `CONFIG_DIR`/`CONFIG_FILE` `src/utils/paths.py:26-27` | 同义「实例 `config/` 目录与 `config.toml`」；迁移侧另认旧根位置 `_runner:132-139`，路径按 `ROOT` 拼而 utils 侧导入期冻结 | D1 | 真源留在 `src/utils/paths.py`，迁移侧只补旧位置分支 | 中 |
| C-05 | MSG | `_GUARD_HEAD` `src/system/startup_guard.py:10` | `STARTUP_CRASH` `src/skin/messages/_misc.py:34` | 同为引导期兜底弹窗正文，措辞已漂移（「包文件可能不完整」对「运行库或包文件可能不完整」）；同目录另有 `STARTUP_FAIL_HINT` `_misc.py:31` 用于第二弹窗 | D1 | `src/skin/messages/_misc.py`（分层禁引，实际按 D3-06 记） | 中 |
| C-06 | MSG | `describe` `src/system/native_dialog.py:14` | `describe_error` `src/exceptions/_describe.py:31` | 同为「把异常压成给人看的一句话」；A 取 `类名: 消息` 并截 120 字，B 沿 `type(exc).__mro__` 查七族文案表并做 `format(**vars(exc))`；`system` 在 `.importlinter` 顶层层序里低于 `exceptions`，两侧互不能引 | D2 | `src/exceptions/_describe.py` 提供无依赖短描述，原生弹窗薄封装 | 中 |
| C-07 | TYPE | `VersionState` `src/services/env_setup/platform_state.py:38` | `ComponentBucket` `src/services/env_setup/platform_rows.py:47` | 同层同包的三态枚举：`current/local/network` 对 `local/upgradable/online`，语义角色都是「一版/一件在本机的可得状态」 | D2 | `src/services/env_setup/platform_rows.py` | 中 |
| C-08 | TOOL | `sdk_requires` `src/services/env_setup/_wheel_install.py:120` | `requires_of` `src/system/distributions.py:47` | 同为「取某发行件声明的 Requires-Dist」；A 从 wheel zip 的 `*.dist-info/METADATA` 读未安装件，B 走 `importlib.metadata` 读已安装件；解析与排序逻辑 `distributions.py:66-80` 只 B 有 | D2 | `src/system/distributions.py` 增 wheel 元数据源分支 | 中高 |
| C-09 | TOOL | `_scan_dirs` `src/services/adapter_manifest.py:106` | `_scan_rows` `src/services/env_setup/deps_manifest.py:55` | 同为「按目录序遍历子目录、读声明、坏行跳过」；A 产出 `tuple[AdapterManifestDTO, str]`，B 产出 `PluginManifestDTO`，根表与声明文件不同，跳过条件也不同 | D2 | 各自保留；若合并需先统一声明 DTO | 低 |

### 4.2 D3 边界副本（只记数，不计可合并）

| 编号 | 两侧 | 证据 | 处理建议 | 置信度 |
| :--- | :--- | :--- | :--- | :--- |
| D3-01 | `write_text_atomic` `src/system/atomic_write.py:13` ／ `finshin/sdk/src/_atomic_write.py:13` | 两文件当前逐字相同（`diff` 无差：临时件同目录→`fsync`→`os.replace`，失败清临时件）；同组还有 `write_bytes_atomic`（`21`／`21`）与 `_discard`（`47`／`47`） | SDK 零三方依赖自带一份，本体侧服务 `src`；两侧禁止互引，保持两份但统一测试向量 | 高 |
| D3-02 | `write_bytes_atomic` `src/system/atomic_write.py:21` ／ `finshin/sdk/src/_atomic_write.py:21` | 同 D3-01 组，字节写入同一实现 | 同上 | 高 |
| D3-03 | `_discard` `src/system/atomic_write.py:47` ／ `finshin/sdk/src/_atomic_write.py:47` | 同 D3-01 组，临时件清理 | 同上 | 高 |
| D3-04 | `lines_digest` `src/system/digest.py:36` ／ `finshin/sdk/src/_digest.py:19` | 实现相同；分隔常量 `_LINES_JOIN`（`digest.py:12`／`_digest.py:11`）同为 `"\n"`；SDK 另多 `text_digest` | 同 D3-01，摘要算法两份须同步 | 高 |
| D3-05 | `PluginDeclarationError`/`PluginSdkError` `src/system/plugin_declaration.py:36`、`:40` ／ `PluginsError` 族 `src/exceptions/_plugins.py:10`、`:14`、`:35`、`:39` | 已核验：两侧都继承 `finshin_sdk.exceptions.BotError`（system 侧 `from finshin_sdk.exceptions import BotError` 合法）；`system` 在顶层层序里低于 `exceptions`，不能 `import exceptions`；语义上 `PluginSdkError`「接口包区间缺失或不满足」与 `PluginDependencyError`/`PluginMissingError` 同域，但措辞与承载字段不同 | 插件声明读取失败留在 system；插件装载/注册失败归 exceptions；若并族需在 SDK 层统一，勿跨层引 | 中 |
| D3-06 | `_GUARD_TITLE`/`_GUARD_HEAD` `src/system/startup_guard.py:8`、`:10` ／ 窗口标题 `src/skin/theme/_global.py:19`、引导文案 `src/skin/messages/_misc.py:31`、`:34` | 同为「Finshin Impact」标题与启动失败正文；引导期样式层可能正是坏件，`startup_guard.py:21` 注释明写只走标准库与系统消息框 | 两份保留；正文漂移须人工对齐（见 C-05） | 高 |
| D3-07 | `_AUMID_ANCHOR_VAR` `src/system/app_identity.py:18` ／ `packaging/pack_spec.py:113` | 同值 `FINSHINIMPACT_EXE_PATH`；`app_identity.py:17` 注释明写两处改名必须同步；`devtools/tests/test_shared_literals.py:100-101` 断言同值 | 发布契约串，packaging 不在本窗范围，仅记 | 高 |
| D3-08 | `_CREATE_NO_WINDOW` `src/system/proc.py:10` ／ `packaging/pack_spec.py:117` | 同值 `0x08000000`；测试 `test_shared_literals.py:103` 断言同值 | 同上 | 高 |
| D3-09 | `GITHUB.account`/`main_repo`/`api_base_url` `src/system/links.py:22-24` ／ `packaging/pack_spec.py:36-37`、`:39` | `FinshinLabs`／`FinshinImpact`／`https://api.github.com` 三串同值；Pages 基址与目录路径两侧都按账号仓名拼（`links.py:30-35`、`pack_spec.py:41-44`） | 远地址真源在 packaging，本体侧 `src/system/links.py` 只能复制 | 高 |
| D3-10 | `_RUNTIME_DIR_NAME` `src/services/env_setup/toolchain.py:15` ／ `packaging/pack_spec.py:51` | 同值 `"runtime"`；本体按 `ROOT_DIR / "runtime"` 拼（`toolchain.py:20`），包内布局同名 | 包内布局名，随发布契约同步 | 中高 |

### 4.3 D4 同字面不同义（不算重复）

| 编号 | 对象 | 两侧 | 说明 |
| :--- | :--- | :--- | :--- |
| D4-01 | `_OLD_SECTIONS` | `src/system/migrations/_0001_old_layout.py:31` ／ `src/system/migrations/_0002_ai_layout.py:27` | A 是由 `_MAPPING`（`:23`）派生的旧裸段名元组（`proxy/model/ai/chore/data`）；B 是旧 AI 段到新段的映射 `{"model": "api", "chore": "chat"}`。同名不同结构与用途 |
| D4-02 | `_CACHE` | `src/system/tool_settings.py:21` ／ `src/system/migrations/_0003_data_layout.py:25`（另 `:17` `_OLD_CACHE`） | A 是 `pyproject` 解析结果的内存缓存 dict；B 是目标数据目录名 `"cache"`；`_OLD_CACHE` 是旧文件名 `"ai_no_reasoning.json"`。三处同族名，语义互不相干 |
| D4-03 | `_HELP` | `src/system/migrations/_0003_data_layout.py:23` ／ 同文件 `:18` `_OLD_HELP` | 同为字面 `"help"`，一处是旧根目录、一处是迁移后数据区目录，层级不同，不能互相替换 |

## 五、孤儿候选

按口径（除定义文件外无生产消费者，测试引用不算）本块**没有真孤儿**。零自引零跨引的 9 条逐条给出例外：

| 对象 | 文件:行 | 为何判无生产消费者 | 例外可能 |
| :--- | :--- | :--- | :--- |
| `matches` / `apply`（三份） | `src/system/migrations/_0001_old_layout.py:38`、`:47`；`_0002_ai_layout.py:56`、`:66`；`_0003_data_layout.py:28`、`:38` | 静态扫不到跨文件调用 | `_runner.py:141-149` 用 `_MigrationScript` 协议 `cast` 后，`_runner.py:91-93` 动态分派 `script.matches(instance)` / `script.apply(instance)`；按插件式协议承诺，非孤儿 |
| `run_all` | `src/system/migrations/_runner.py:60` | 块内与 `src/` 内无消费者，只有 `devtools/tests/test_config_migration.py` 引用 | 生产消费在 `packaging/launcher.py:55-58`（块外构建脚本，启动前跑全部实例迁移）；不是孤儿，计入跨块 |
| `startup_guard` | `src/system/startup_guard.py:14` | `src/` 内无消费者，测试 `devtools/tests/test_bootstrap_guard.py` 引用 | 生产消费在 `packaging/build.py:60-62`（块外）；同上 |
| `_instance_handle` | `src/system/instance_lock.py:28` | 无读取者（`:65` `global`、`:70` 赋值后不再读） | 设计为持有互斥体句柄至进程退出，写入即用途；**观察项**，不是孤儿 |

## 六、本块计数

### 定义数按类别

| 类别 | 定义 | 说明 |
| :--- | ---: | :--- |
| TOOL | 156 | 安装/依赖/进程/摘要/配置读取等跨文件共享函数与工具类 |
| CFG | 86 | 键名、上限、标志位、映射表、配置读写 |
| MIGRATE | 73 | 三份迁移脚本与 `_runner` 的全部内部助手与表 |
| PATH | 42 | 目录、文件名、后缀、地址、互斥体名 |
| TYPE | 19 | 5 枚举（`_RowKey` 7 成员、`ComponentSource` 4、`ComponentBucket` 3、`InstallOrigin` 4、`VersionState` 3）＋ 11 个 frozen dataclass（`ReleaseRow`、`Catalog`、`InstalledAdapter`、`_DownloadOutcome`、`WheelFile`、`ComponentRow`、`VersionEntry`、`_Repo`、`ReleaseNote`、`_GitHub`、`MigrationInstance`，仅 `ReleaseNote` 未带 slots）＋ 1 Protocol（`_MigrationScript`）＋ 2 类型别名（`_PluginRoot`、`ProgressCallback`） |
| PLUGIN | 18 | 声明读取、插件菜单/状态 |
| OTHER | 11 | 版本比较、标签换算、ctypes API 绑定、只写句柄 |
| TASK | 7 | `TaskLedger`、`HotQueue`、`_TaskService`、并发上限、单例与装配入口 |
| MSG | 5 | `_GUARD_TITLE`、`_GUARD_HEAD`、`describe`、`deps_text`、`_row_note` |
| UI | 5 | `show_error`、`open_directory`、`drop_topmost` 及两个私有助手 |
| EX | 3 | 两个声明异常类 + 抛错出口 `_fail` |
| LOG | 1 | `log_ops` |
| BTN | 0 | 块内无按钮词、尺寸档、建钮调用 |
| **合计** | **426** | |

### 调用点按类别

| 类别 | 使用点 | 类别 | 使用点 |
| :--- | ---: | :--- | ---: |
| TOOL | 163 | PLUGIN | 26 |
| TYPE | 91 | TASK | 10 |
| PATH | 83 | OTHER | 9 |
| CFG | 63 | MSG | 7 |
| LOG | 5 | UI | 5 |
| EX | 3 | MIGRATE | 1 |
| **合计** | **466** | 其中类型注解 | 69 |

- 非注解使用点 397 条，按消费方：`src/services` 178、`src/ui` 97、`src/utils` 45、`src/system` 40、`src/bot` 19、`src/bootstrap` 17、`src/data` 1。
- 块外消费 68 点、8 只对象（见第一段）；块内互相消费是主体，`src/services` 与 `src/system` 之间的依赖占大头。

### 候选数按 D 档

| D 档 | 条数 | 备注 |
| :--- | ---: | :--- |
| D0 | 1 | `_BACKUP_SUFFIX` 三处同值同义 |
| D1 | 4 | 其中 C-05 与 D3-06 为同一对，跨列一次；唯一对象对 22 对 |
| D2 | 4 | C-06 受分层禁引约束，合并需两侧同时改 |
| D3 | 10 | 本体/SDK 4 组、本体/exceptions 1 组、本体/skin 1 组、本体/packaging 4 组 |
| D4 | 3 | 同字面不同义，不入可合并榜 |
| **合计** | **22** | |

### 孤儿

- 真孤儿 0；零引用条目 9 条均已给例外（迁移协议 6、块外生产消费 2、只写句柄 1）。

### 可疑但未判定（观察项）

1. `src/system/registry.py:1-8` 注释称「启动器另有一份拷贝」，在 `packaging/` 内未搜到 `_PROXY_KEY`/`ProxyEnable` 同名副本；注释可能过时，待汇总窗复核。
2. `requires_of` `src/system/distributions.py:47` 与 `declared_dependencies` `src/system/tool_settings.py:57` 都产出「依赖声明」，一读已装件元数据、一读 `pyproject`，未硬判 D2。
3. `src/services/release_feed.py` 12 处抛出全部消费块外异常（`RemoteVersionError` 8、`LocalVersionError` 3、`NewVersionError` 1），块内无异常类定义；抛出点按定义所在块记账，本块只记调用。
4. 块内错误文案多为 raise 内联串（`plugin_declaration.py` 6 处、`tool_settings.py:51`、`_service.py:156` 等），未抽成 MSG 成员，跨块不可复用。
5. `src/system/module_mount.py:12`、`:26` 只被 `src/utils/plugin/_manifest.py:80`、`:115` 单点调用，属插件装载协议，未判重复。
6. `_instance_handle` 只写不读，而同组 `_bootstrap_handle` 有读有写，二者语义不对等。
7. `src/system/instance_lock.py:15-17` 三个 `ctypes.windll.kernel32` API 绑定与 `src/system/shell.py` 的 user32 绑定写法相同，属平台绑定样板，未逐条比对每个调用参数。
8. 枚举成员值抽查：`StateKeys` 的 `ENABLED`/`CATALOG`、`_RowKey` 7 个键未发现跨类同值；`ComponentSource`/`InstallOrigin` 存在 `"wheel"`、`"tree"`、`"none"` 近义成员，按语义未判重复。

### 未覆盖项

- `packaging/**`（`pack_spec.py`、`launcher.py`、`build.py`）不在本窗范围，只作为 D3 对侧证据出现，未计入定义与调用。
- `devtools/tests/**` 引用不计生产消费，`run_all`、`startup_guard` 等条目因此按「块外生产消费」而非孤儿处理。
- `__pycache__` 与 `.pyc` 未扫；`__init__.py` 只作再导出面（`services.tasks` 3 个名字、`system.migrations` 2 个名字），不产生定义。
- 动态分派（迁移 `matches/apply`、插件入口类、`CommandRole` 路由）静态不可见，按协议承诺处理，未展开运行时验证。
- 长文案/长字符串只按常量名与行抽查，未做全量字符串相似度比对。
- 方法体不进定义账，类方法之间的跨类重复（如 `_MigrationScript` 各实现的同名方法）只按协议核对，未逐方法比对。
