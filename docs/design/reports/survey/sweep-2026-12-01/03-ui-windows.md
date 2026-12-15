状态：待施工

# 03 块调查报告：`src/ui/_windows` 与 `src/ui/_primitives`

> dev11 发布前普查分块调查，只读产出。行号在本次调查中现读；路径均为相对仓根路径。

## 一、范围与基数

- 块内文件：`src/ui/_windows` 20 个、`src/ui/_primitives` 10 个，共 30 个生产 `.py`，合计 2880 行；已排除 `__pycache__`，块内无测试文件与生成物。
- 手段：Python `ast` 顶层遍历（`class`/`def`/`async def`/模块级 `Assign`/`AnnAssign`）；相对导入按包边界归一，绝对导入去 `src.` 前缀；再沿各 `__init__.py` 的「同名再导出」链 chase 到定义模块，并手工处理惰性门面（`src/ui/__init__.py` 的 `_SYMBOL_MODULES` + `__getattr__`）。
- 口径（照 00-统计方案）：调用、实例化、常量引用、抛出、日志调用均计点；标准库、第三方、`import` 行、类型注解、同文件私有助手调用不计点。类成员引用（如 `CheckMessage.BUSY`、`ToolbarKey.SHUTDOWN`、`ClosePolicy.LOCK`）按点计入。
- 结果：定义 **74** 条；块内调用点 **293** 点（含 39 处日志调用点，其中 38 处单列于 3.2，`src/ui/_primitives/_dialog.py:40` 取用与落日志同行；另有 9 处 `get_logger` 取用点），覆盖 **141** 个目标、**23** 个块内消费文件（另 7 个块内文件本块内不发起调用：两个 `__init__.py` 门面与 `_layout.py`、`_marquee.py`、`_stack.py`、`_threads.py`、`_worker.py`）；块外消费点 **143** 点（135 条 AST 点 + 8 条「只经实例方法调用、无裸名可得」的手工点，全部落在 `src/bot/_main.py`），覆盖 **20** 个块内对象。
- 每条定义在主类归属上只计一次：EX/LOG/MSG/BTN/TOOL/TYPE/CFG/PATH/TASK/UI/PLUGIN/MIGRATE/OTHER。

## 二、定义账（74 条）

| # | 类别 | 对象 | 文件:行 | 类型 | 可见性 | 块内跨文件点 | 块外点 | 同文件消费者 | 备注 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | BTN | `ButtonSpec` | `src/ui/_primitives/_buttons.py:18` | 类 | 公开 | 0 | 10 | 有 |  |
| 2 | BTN | `ButtonBar` | `src/ui/_primitives/_buttons.py:28` | 类 | 公开 | 1 | 3 | 无 |  |
| 3 | UI | `_CHECK_POINTS` | `src/ui/_primitives/_check.py:21` | 绑定 | 私有 | 0 | 0 | 有 |  |
| 4 | UI | `_CHECK_STROKE` | `src/ui/_primitives/_check.py:24` | 常量 | 私有 | 0 | 0 | 有 |  |
| 5 | UI | `TickedCheckBox` | `src/ui/_primitives/_check.py:27` | 类 | 公开 | 0 | 1 | 无 |  |
| 6 | CFG | `_TOPMOST_BRIEF_MS` | `src/ui/_primitives/_dialog.py:23` | 常量 | 私有 | 0 | 0 | 有 |  |
| 7 | TYPE | `ClosePolicy` | `src/ui/_primitives/_dialog.py:26` | 类 | 公开 | 0 | 15 | 有 | 3 个成员 FREE/LOCK/HOOK |
| 8 | LOG | `_log_shown` | `src/ui/_primitives/_dialog.py:34` | 函数 | 私有 | 0 | 0 | 有 |  |
| 9 | UI | `BaseDialog` | `src/ui/_primitives/_dialog.py:43` | 类 | 公开 | 1 | 17 | 无 | 契约类，RESULT_WINDOW 由外部窗覆写 |
| 10 | BTN | `make_button` | `src/ui/_primitives/_factory.py:14` | 函数 | 公开 | 2 | 42 | 无 |  |
| 11 | UI | `fill_combo` | `src/ui/_primitives/_factory.py:33` | 函数 | 公开 | 0 | 1 | 有 |  |
| 12 | UI | `make_combo` | `src/ui/_primitives/_factory.py:43` | 函数 | 公开 | 0 | 3 | 无 |  |
| 13 | UI | `_EDGES` | `src/ui/_primitives/_layout.py:9` | 常量 | 私有 | 0 | 0 | 有 |  |
| 14 | UI | `set_margins` | `src/ui/_primitives/_layout.py:12` | 函数 | 公开 | 0 | 21 | 无 |  |
| 15 | UI | `clear_layout` | `src/ui/_primitives/_layout.py:23` | 函数 | 公开 | 0 | 4 | 无 |  |
| 16 | UI | `make_scroller` | `src/ui/_primitives/_layout.py:39` | 函数 | 公开 | 0 | 3 | 无 |  |
| 17 | UI | `ThemedList` | `src/ui/_primitives/_list.py:14` | 类 | 公开 | 1 | 4 | 无 |  |
| 18 | CFG | `_LOOP_GAP` | `src/ui/_primitives/_marquee.py:12` | 常量 | 私有 | 0 | 0 | 有 |  |
| 19 | CFG | `_ROLL_SPEED` | `src/ui/_primitives/_marquee.py:15` | 常量 | 私有 | 0 | 0 | 有 |  |
| 20 | UI | `MarqueeLabel` | `src/ui/_primitives/_marquee.py:18` | 类 | 公开 | 0 | 3 | 无 | 自绘走行标签 |
| 21 | TYPE | `PaneEntry` | `src/ui/_primitives/_release_panes.py:26` | 类 | 公开 | 0 | 2 | 有 |  |
| 22 | UI | `ReleasePanes` | `src/ui/_primitives/_release_panes.py:38` | 类 | 公开 | 0 | 2 | 无 |  |
| 23 | UI | `_lifts` | `src/ui/_primitives/_stack.py:14` | 带注解绑定 | 私有 | 0 | 0 | 有 |  |
| 24 | UI | `_LiftOnActivate` | `src/ui/_primitives/_stack.py:17` | 类 | 私有 | 0 | 0 | 有 |  |
| 25 | UI | `bring_front` | `src/ui/_primitives/_stack.py:34` | 函数 | 公开 | 0 | 1 | 有 |  |
| 26 | UI | `follow_above` | `src/ui/_primitives/_stack.py:52` | 函数 | 公开 | 1 | 0 | 无 |  |
| 27 | UI | `create_gui` | `src/ui/_windows/_assembly.py:20` | 函数 | 公开 | 0 | 1 | 无 |  |
| 28 | UI | `_LogSignal` | `src/ui/_windows/_dashboard.py:19` | 类 | 私有 | 0 | 0 | 有 |  |
| 29 | LOG | `TextHandler` | `src/ui/_windows/_dashboard.py:25` | 类 | 公开 | 1 | 0 | 无 | logging.Handler 子类，块内唯一 |
| 30 | UI | `DashboardWidget` | `src/ui/_windows/_dashboard.py:61` | 类 | 公开 | 1 | 0 | 无 |  |
| 31 | TYPE | `_TemplateReview` | `src/ui/_windows/_file_reviews.py:20` | 类 | 私有 | 0 | 0 | 有 |  |
| 32 | TYPE | `_ContentReview` | `src/ui/_windows/_file_reviews.py:27` | 类 | 私有 | 0 | 0 | 有 |  |
| 33 | UI | `FileReviewQueue` | `src/ui/_windows/_file_reviews.py:37` | 类 | 公开 | 1 | 0 | 无 |  |
| 34 | CFG | `_POLL_MS` | `src/ui/_windows/_link_watcher.py:18` | 常量 | 私有 | 0 | 0 | 有 |  |
| 35 | LOG | `_logger` | `src/ui/_windows/_link_watcher.py:23` | 绑定 | 私有 | 0 | 0 | 有 |  |
| 36 | UI | `LinkWatcher` | `src/ui/_windows/_link_watcher.py:26` | 类 | 公开 | 1 | 0 | 无 |  |
| 37 | CFG | `_NOTICE_RETRY_DELAY_MS` | `src/ui/_windows/_main_window.py:37` | 常量 | 私有 | 0 | 0 | 有 |  |
| 38 | BTN | `_DANGER_ACTIONS` | `src/ui/_windows/_main_window.py:40` | 绑定 | 私有 | 0 | 0 | 有 |  |
| 39 | UI | `_result_owner` | `src/ui/_windows/_main_window.py:43` | 函数 | 私有 | 0 | 0 | 有 |  |
| 40 | UI | `BotGUI` | `src/ui/_windows/_main_window.py:57` | 类 | 公开 | 1 | 5 | 无 | 另有 4 个实例方法调用点见 3.3 |
| 41 | UI | `BaseController` | `src/ui/_windows/_controllers/_base.py:18` | 类 | 公开 | 6 | 0 | 无 |  |
| 42 | UI | `DashboardController` | `src/ui/_windows/_controllers/_dashboard.py:11` | 类 | 公开 | 1 | 0 | 无 |  |
| 43 | LOG | `_logger` | `src/ui/_windows/_controllers/_decorator.py:13` | 绑定 | 私有 | 0 | 0 | 有 |  |
| 44 | TYPE | `P` | `src/ui/_windows/_controllers/_decorator.py:16` | 类型变量 | 公开 | 0 | 0 | 有 |  |
| 45 | TYPE | `T` | `src/ui/_windows/_controllers/_decorator.py:17` | 类型变量 | 公开 | 0 | 0 | 有 |  |
| 46 | LOG | `_report` | `src/ui/_windows/_controllers/_decorator.py:20` | 函数 | 私有 | 0 | 0 | 有 |  |
| 47 | EX | `gui_guard` | `src/ui/_windows/_controllers/_decorator.py:28` | 函数 | 公开 | 2 | 0 | 无 |  |
| 48 | LOG | `_logger` | `src/ui/_windows/_controllers/_diagnose.py:27` | 绑定 | 私有 | 0 | 0 | 有 |  |
| 49 | TYPE | `DiagnoseFlow` | `src/ui/_windows/_controllers/_diagnose.py:30` | 类型别名 | 公开 | 0 | 0 | 有 | 仅注解引用，按口径不计点，不算孤儿 |
| 50 | TASK | `_DiagnoseWorker` | `src/ui/_windows/_controllers/_diagnose.py:36` | 类 | 私有 | 0 | 0 | 有 |  |
| 51 | UI | `DiagnoseController` | `src/ui/_windows/_controllers/_diagnose.py:73` | 类 | 公开 | 1 | 0 | 无 |  |
| 52 | LOG | `_logger` | `src/ui/_windows/_controllers/_release_notes.py:22` | 绑定 | 私有 | 0 | 0 | 有 |  |
| 53 | TASK | `_ReleaseNotesWorker` | `src/ui/_windows/_controllers/_release_notes.py:25` | 类 | 私有 | 0 | 0 | 有 |  |
| 54 | UI | `ReleaseNotesController` | `src/ui/_windows/_controllers/_release_notes.py:59` | 类 | 公开 | 1 | 0 | 无 |  |
| 55 | LOG | `_log_changes` | `src/ui/_windows/_controllers/_save.py:31` | 函数 | 私有 | 0 | 0 | 有 |  |
| 56 | UI | `SaveCoordinator` | `src/ui/_windows/_controllers/_save.py:42` | 类 | 公开 | 1 | 0 | 无 |  |
| 57 | CFG | `_STARTUP_WAIT_DELAY` | `src/ui/_windows/_controllers/_settings.py:34` | 常量 | 私有 | 0 | 0 | 有 |  |
| 58 | UI | `SettingsController` | `src/ui/_windows/_controllers/_settings.py:37` | 类 | 公开 | 1 | 2 | 无 | 另有 1 个实例方法调用点见 3.3 |
| 59 | CFG | `_SHUTDOWN_POLL_MS` | `src/ui/_windows/_controllers/_shutdown.py:24` | 常量 | 私有 | 0 | 0 | 有 |  |
| 60 | CFG | `_SHUTDOWN_TIMEOUT_MS` | `src/ui/_windows/_controllers/_shutdown.py:25` | 常量 | 私有 | 0 | 0 | 有 |  |
| 61 | CFG | `_EXIT_DELAY_MS` | `src/ui/_windows/_controllers/_shutdown.py:26` | 常量 | 私有 | 0 | 0 | 有 |  |
| 62 | UI | `ShutdownController` | `src/ui/_windows/_controllers/_shutdown.py:29` | 类 | 公开 | 1 | 3 | 无 | 另有 2 个实例方法调用点见 3.3 |
| 63 | LOG | `_logger` | `src/ui/_windows/_controllers/_source_probe.py:32` | 绑定 | 私有 | 0 | 0 | 有 |  |
| 64 | UI | `_opening_rows` | `src/ui/_windows/_controllers/_source_probe.py:35` | 函数 | 私有 | 0 | 0 | 有 |  |
| 65 | TASK | `_ProbeWorker` | `src/ui/_windows/_controllers/_source_probe.py:42` | 类 | 私有 | 0 | 0 | 有 |  |
| 66 | UI | `SourceProbeCoordinator` | `src/ui/_windows/_controllers/_source_probe.py:86` | 类 | 公开 | 1 | 0 | 无 |  |
| 67 | UI | `LogsController` | `src/ui/_windows/_controllers/_system.py:16` | 类 | 公开 | 1 | 0 | 无 |  |
| 68 | TASK | `_ORPHANS` | `src/ui/_windows/_controllers/_threads.py:11` | 带注解绑定 | 私有 | 0 | 0 | 有 |  |
| 69 | TYPE | `_Worker` | `src/ui/_windows/_controllers/_threads.py:13` | 类型变量 | 私有 | 0 | 0 | 有 |  |
| 70 | TASK | `abandon` | `src/ui/_windows/_controllers/_threads.py:16` | 函数 | 公开 | 3 | 0 | 无 | 3 个块内调用点均在别的控制器 |
| 71 | UI | `VerifyCoordinator` | `src/ui/_windows/_controllers/_verify.py:27` | 类 | 公开 | 1 | 0 | 无 |  |
| 72 | TASK | `run_waiting_worker` | `src/ui/_windows/_controllers/_worker.py:10` | 函数 | 公开 | 1 | 0 | 无 |  |
| 73 | UI | `_CONTROLLER_CLASSES` | `src/ui/_windows/_controllers/__init__.py:25` | 绑定 | 私有 | 0 | 0 | 有 |  |
| 74 | UI | `build_controllers` | `src/ui/_windows/_controllers/__init__.py:34` | 函数 | 公开 | 1 | 0 | 无 | 装配入口，被 _assembly 调用 |

## 三、调用账

### 3.1 块内调用点（255 点，按类别→目标归拢；含块内对块内定义的 33 点）

**EX**（9 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `exceptions._describe::describe_error` | `src/ui/_windows/_controllers/_release_notes.py:38` | 调用 |
| `exceptions._describe::describe_error` | `src/ui/_windows/_controllers/_release_notes.py:50` | 调用 |
| `exceptions._describe::describe_error` | `src/ui/_windows/_controllers/_release_notes.py:52` | 调用 |
| `exceptions._gui::DashboardWriteError` | `src/ui/_windows/_dashboard.py:58` | 实例化 |
| `exceptions._version::NewVersionError` | `src/ui/_windows/_controllers/_release_notes.py:49` | 引用 |
| `exceptions._version::VersionError` | `src/ui/_windows/_controllers/_release_notes.py:37` | 引用 |
| `exceptions._version::VersionError` | `src/ui/_windows/_controllers/_release_notes.py:51` | 引用 |
| `ui._windows._controllers._decorator::gui_guard` | `src/ui/_windows/_controllers/_base.py:45` | 引用 |
| `ui._windows._controllers._decorator::gui_guard` | `src/ui/_windows/_controllers/_shutdown.py:46` | 引用 |

**LOG**（11 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `ui._windows._dashboard::TextHandler` | `src/ui/_windows/_main_window.py:92` | 实例化 |
| `utils.logger::GUI_FORMATTER` | `src/ui/_windows/_assembly.py:28` | 引用 |
| `utils.logger::get_logger` | `src/ui/_primitives/_dialog.py:40` | 调用 |
| `utils.logger::get_logger` | `src/ui/_windows/_controllers/_base.py:38` | 调用 |
| `utils.logger::get_logger` | `src/ui/_windows/_controllers/_decorator.py:13` | 调用 |
| `utils.logger::get_logger` | `src/ui/_windows/_controllers/_diagnose.py:27` | 调用 |
| `utils.logger::get_logger` | `src/ui/_windows/_controllers/_release_notes.py:22` | 调用 |
| `utils.logger::get_logger` | `src/ui/_windows/_controllers/_source_probe.py:32` | 调用 |
| `utils.logger::get_logger` | `src/ui/_windows/_link_watcher.py:23` | 调用 |
| `utils.logger::get_logger` | `src/ui/_windows/_main_window.py:78` | 调用 |
| `utils.logger::get_logger` | `src/ui/_windows/_main_window.py:174` | 调用 |

**MSG**（32 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `skin.messages._check::CheckMessage.BUSY` | `src/ui/_windows/_controllers/_diagnose.py:111` | 引用 |
| `skin.messages._check::CheckMessage.BUSY` | `src/ui/_windows/_controllers/_source_probe.py:115` | 引用 |
| `skin.messages._check::CheckMessage.BUSY` | `src/ui/_windows/_controllers/_verify.py:68` | 引用 |
| `skin.messages._check::CheckMessage.BUSY` | `src/ui/_windows/_controllers/_verify.py:70` | 引用 |
| `skin.messages._check::CheckMessage.CONFIG_APPLY_FAILED` | `src/ui/_windows/_controllers/_save.py:69` | 引用 |
| `skin.messages._check::CheckMessage.NOT_READY` | `src/ui/_windows/_controllers/_settings.py:134` | 引用 |
| `skin.messages._check::CheckMessage.REASON_SAVE` | `src/ui/_windows/_controllers/_save.py:110` | 引用 |
| `skin.messages._check::CheckMessage.REASON_STARTUP` | `src/ui/_windows/_controllers/_verify.py:199` | 引用 |
| `skin.messages._check::CheckMessage.RETRY_HEAD` | `src/ui/_windows/_controllers/_source_probe.py:69` | 引用 |
| `skin.messages._check::CheckMessage.SELF_CRASH` | `src/ui/_windows/_controllers/_diagnose.py:70` | 引用 |
| `skin.messages._check::CheckMessage.SELF_CRASH` | `src/ui/_windows/_controllers/_source_probe.py:80` | 引用 |
| `skin.messages._check::CheckMessage.STARTUP_BUSY` | `src/ui/_windows/_controllers/_diagnose.py:106` | 引用 |
| `skin.messages._check::CheckMessage.VERIFIED_OK` | `src/ui/_windows/_controllers/_diagnose.py:168` | 引用 |
| `skin.messages._check::CheckMessage.VERIFY_ABORTED` | `src/ui/_windows/_controllers/_verify.py:128` | 引用 |
| `skin.messages._check::CheckMessage.VERIFY_START` | `src/ui/_windows/_controllers/_save.py:110` | 引用 |
| `skin.messages._check::CheckMessage.VERIFY_START` | `src/ui/_windows/_controllers/_verify.py:199` | 引用 |
| `skin.messages._check::CheckMessage.VERIFY_STOPPED` | `src/ui/_windows/_controllers/_verify.py:138` | 引用 |
| `skin.messages._dialog::DialogMessage.BTN_DISCARD` | `src/ui/_windows/_controllers/_save.py:149` | 引用 |
| `skin.messages._dialog::DialogMessage.BTN_RETURN` | `src/ui/_windows/_controllers/_save.py:148` | 引用 |
| `skin.messages._dialog::DialogMessage.SETTINGS_SIGNAL_FINISH` | `src/ui/_windows/_controllers/_settings.py:67` | 引用 |
| `skin.messages._dialog::DialogMessage.SETTINGS_SIGNAL_SOURCE_DONE` | `src/ui/_windows/_controllers/_settings.py:64` | 引用 |
| `skin.messages._dialog::DialogMessage.SETUP_EXIT_UNFINISHED` | `src/ui/_windows/_controllers/_shutdown.py:78` | 引用 |
| `skin.messages._dialog::DialogMessage.SETUP_EXIT_UNSAVED` | `src/ui/_windows/_controllers/_shutdown.py:76` | 引用 |
| `skin.messages._dialog::DialogMessage.SETUP_NO_CHANGE` | `src/ui/_windows/_controllers/_save.py:83` | 引用 |
| `skin.messages._dialog::DialogMessage.SETUP_TITLE` | `src/ui/_windows/_controllers/_save.py:146` | 引用 |
| `skin.messages._dialog::DialogMessage.SETUP_UNSAVED` | `src/ui/_windows/_controllers/_save.py:142` | 引用 |
| `skin.messages._engine::EngineMessage.BLOCK_DISMISSED` | `src/ui/_windows/_link_watcher.py:78` | 引用 |
| `skin.messages._engine::EngineMessage.BLOCK_MUTED` | `src/ui/_windows/_link_watcher.py:76` | 引用 |
| `skin.messages._engine::EngineMessage.BLOCK_ROUND_OPEN` | `src/ui/_windows/_link_watcher.py:80` | 引用 |
| `skin.messages._misc::MiscMessage.GUARD_EXEC_ERROR` | `src/ui/_windows/_controllers/_decorator.py:35` | 引用 |
| `skin.messages._misc::MiscMessage.OPEN_LOGS_FAIL` | `src/ui/_windows/_controllers/_system.py:32` | 引用 |
| `skin.messages._misc::MiscMessage.TOOLBAR_BUTTONS` | `src/ui/_windows/_assembly.py:26` | 引用 |

**BTN**（19 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `skin.messages._misc::ToolbarKey.CLEAR` | `src/ui/_windows/_controllers/_dashboard.py:16` | 引用 |
| `skin.messages._misc::ToolbarKey.CLEAR` | `src/ui/_windows/_main_window.py:40` | 引用 |
| `skin.messages._misc::ToolbarKey.DIAGNOSE` | `src/ui/_windows/_controllers/_diagnose.py:77` | 引用 |
| `skin.messages._misc::ToolbarKey.LOG` | `src/ui/_windows/_controllers/_system.py:21` | 引用 |
| `skin.messages._misc::ToolbarKey.RELEASE_NOTES` | `src/ui/_windows/_controllers/_release_notes.py:64` | 引用 |
| `skin.messages._misc::ToolbarKey.SETTINGS` | `src/ui/_windows/_controllers/_settings.py:41` | 引用 |
| `skin.messages._misc::ToolbarKey.SHUTDOWN` | `src/ui/_windows/_controllers/_shutdown.py:34` | 引用 |
| `skin.messages._misc::ToolbarKey.SHUTDOWN` | `src/ui/_windows/_main_window.py:40` | 引用 |
| `skin.messages._misc::ToolbarKey.SHUTDOWN` | `src/ui/_windows/_main_window.py:77` | 引用 |
| `skin.messages._misc::ToolbarKey.SHUTDOWN` | `src/ui/_windows/_main_window.py:166` | 引用 |
| `skin.theme._buttons::ButtonSize.COMPACT` | `src/ui/_windows/_main_window.py:137` | 引用 |
| `skin.theme._buttons::ButtonSize.STANDARD` | `src/ui/_primitives/_buttons.py:23` | 引用 |
| `skin.theme._buttons::ButtonSize.STANDARD` | `src/ui/_primitives/_factory.py:19` | 引用 |
| `skin.theme._buttons::ButtonStyle.DANGER` | `src/ui/_windows/_main_window.py:131` | 引用 |
| `skin.theme._buttons::ButtonStyle.NEUTRAL` | `src/ui/_windows/_main_window.py:131` | 引用 |
| `skin.theme._buttons::button_object_name` | `src/ui/_primitives/_factory.py:25` | 调用 |
| `ui._primitives._buttons::ButtonBar` | `src/ui/_primitives/_dialog.py:146` | 实例化 |
| `ui._primitives._factory::make_button` | `src/ui/_primitives/_buttons.py:49` | 调用 |
| `ui._primitives._factory::make_button` | `src/ui/_windows/_main_window.py:134` | 调用 |

**TOOL**（35 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `utils.check._advice::failure_note` | `src/ui/_windows/_controllers/_source_probe.py:189` | 调用 |
| `utils.check._advice::log_verdict` | `src/ui/_windows/_controllers/_source_probe.py:193` | 调用 |
| `utils.check._verify::run_probe_round` | `src/ui/_windows/_controllers/_source_probe.py:63` | 调用 |
| `utils.config._differ::changed_items` | `src/ui/_windows/_controllers/_save.py:87` | 调用 |
| `utils.config._differ::compare_configs` | `src/ui/_windows/_controllers/_save.py:89` | 调用 |
| `utils.config._source::ProbeRecord` | `src/ui/_windows/_controllers/_settings.py:111` | 引用 |
| `utils.config._source::ProbeRecord` | `src/ui/_windows/_controllers/_source_probe.py:197` | 实例化 |
| `utils.config._source::SourceSaveRequest` | `src/ui/_windows/_controllers/_save.py:211` | 实例化 |
| `utils.config._source::merge_source_config` | `src/ui/_windows/_controllers/_save.py:101` | 调用 |
| `utils.config._validator::validate_types` | `src/ui/_windows/_controllers/_save.py:96` | 调用 |
| `utils.config._validator::validate_types` | `src/ui/_windows/_controllers/_settings.py:146` | 调用 |
| `utils.config_state::config_manager` | `src/ui/_windows/_controllers/_save.py:87` | 引用 |
| `utils.config_state::config_manager` | `src/ui/_windows/_controllers/_save.py:90` | 引用 |
| `utils.config_state::config_manager` | `src/ui/_windows/_controllers/_save.py:96` | 引用 |
| `utils.config_state::config_manager` | `src/ui/_windows/_controllers/_save.py:102` | 引用 |
| `utils.config_state::config_manager` | `src/ui/_windows/_controllers/_settings.py:146` | 引用 |
| `utils.config_state::config_manager` | `src/ui/_windows/_controllers/_settings.py:185` | 引用 |
| `utils.config_state::config_manager` | `src/ui/_windows/_controllers/_settings.py:186` | 引用 |
| `utils.config_state::config_view` | `src/ui/_windows/_file_reviews.py:104` | 调用 |
| `utils.error_guard::guard` | `src/ui/_windows/_controllers/_decorator.py:34` | 调用 |
| `utils.network::FrameKey.BROKEN` | `src/ui/_windows/_controllers/_diagnose.py:145` | 引用 |
| `utils.network::FrameKey.HEAD` | `src/ui/_windows/_controllers/_source_probe.py:69` | 引用 |
| `utils.network::FrameKey.ROWS` | `src/ui/_windows/_controllers/_source_probe.py:68` | 引用 |
| `utils.network::advice_frame` | `src/ui/_windows/_controllers/_diagnose.py:70` | 调用 |
| `utils.network::advice_frame` | `src/ui/_windows/_controllers/_diagnose.py:168` | 调用 |
| `utils.network::advice_frame` | `src/ui/_windows/_controllers/_source_probe.py:80` | 调用 |
| `utils.network::advice_frame` | `src/ui/_windows/_controllers/_source_probe.py:187` | 调用 |
| `utils.network::is_conclusion` | `src/ui/_windows/_controllers/_diagnose.py:146` | 调用 |
| `utils.network::is_conclusion` | `src/ui/_windows/_controllers/_verify.py:174` | 调用 |
| `utils.network::link_report` | `src/ui/_windows/_link_watcher.py:52` | 引用 |
| `utils.network::opening_rows` | `src/ui/_windows/_controllers/_source_probe.py:37` | 调用 |
| `utils.network::opening_rows` | `src/ui/_windows/_controllers/_source_probe.py:38` | 调用 |
| `utils.network::opening_rows` | `src/ui/_windows/_controllers/_source_probe.py:55` | 调用 |
| `utils.network::probe_skeleton` | `src/ui/_windows/_controllers/_diagnose.py:119` | 调用 |
| `utils.network::verify_skeleton` | `src/ui/_windows/_controllers/_verify.py:94` | 调用 |

**TYPE**（7 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `finshin_sdk::PlanVerdict` | `src/ui/_windows/_controllers/_source_probe.py:165` | 实例化 |
| `finshin_sdk::PlanVerdict` | `src/ui/_windows/_controllers/_source_probe.py:170` | 实例化 |
| `skin.theme._names::ObjectName.CENTRAL` | `src/ui/_windows/_main_window.py:100` | 引用 |
| `skin.theme._names::ObjectName.DASHBOARD` | `src/ui/_windows/_dashboard.py:68` | 引用 |
| `skin.theme._names::ObjectName.RELEASE_NOTES_LIST` | `src/ui/_primitives/_release_panes.py:54` | 引用 |
| `skin.theme._names::ObjectName.RELEASE_NOTES_VIEW` | `src/ui/_primitives/_release_panes.py:67` | 引用 |
| `skin.theme._names::ObjectName.TOOLBAR` | `src/ui/_windows/_main_window.py:118` | 引用 |

**CFG**（21 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `skin.theme._palette::PALETTE` | `src/ui/_primitives/_check.py:64` | 引用 |
| `skin.theme._palette::PALETTE` | `src/ui/_primitives/_check.py:66` | 引用 |
| `skin.theme._palette::PALETTE` | `src/ui/_primitives/_check.py:68` | 引用 |
| `skin.theme._palette::PALETTE` | `src/ui/_primitives/_check.py:72` | 引用 |
| `skin.theme._palette::PALETTE` | `src/ui/_primitives/_check.py:83` | 引用 |
| `skin.theme._palette::PALETTE` | `src/ui/_primitives/_release_panes.py:56` | 引用 |
| `skin.theme::BODY` | `src/ui/_windows/_assembly.py:27` | 引用 |
| `skin.theme::FONT` | `src/ui/_windows/_assembly.py:27` | 引用 |
| `skin.theme::RELEASE_NOTES_DIALOG` | `src/ui/_primitives/_release_panes.py:55` | 引用 |
| `skin.theme::RELEASE_NOTES_DIALOG` | `src/ui/_primitives/_release_panes.py:72` | 引用 |
| `skin.theme::RELEASE_NOTES_DIALOG` | `src/ui/_windows/_controllers/_release_notes.py:55` | 引用 |
| `skin.theme::RELEASE_NOTES_DIALOG` | `src/ui/_windows/_controllers/_release_notes.py:74` | 引用 |
| `skin.theme::SCROLLBAR` | `src/ui/_primitives/_list.py:20` | 引用 |
| `skin.theme::SETTINGS_DIALOG` | `src/ui/_windows/_controllers/_settings.py:92` | 引用 |
| `skin.theme::SETTINGS_DIALOG` | `src/ui/_windows/_controllers/_settings.py:119` | 引用 |
| `skin.theme::SETTINGS_DIALOG` | `src/ui/_windows/_controllers/_settings.py:121` | 引用 |
| `skin.theme::SETTINGS_DIALOG` | `src/ui/_windows/_controllers/_settings.py:123` | 引用 |
| `skin.theme::SETTINGS_DIALOG` | `src/ui/_windows/_controllers/_settings.py:125` | 引用 |
| `skin.theme::SHUTDOWN_DIALOG` | `src/ui/_windows/_controllers/_shutdown.py:81` | 引用 |
| `skin.theme::WAIT_DIALOG` | `src/ui/_windows/_controllers/_release_notes.py:43` | 引用 |
| `skin.theme::WINDOW` | `src/ui/_windows/_assembly.py:27` | 引用 |

**PATH**（1 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `utils.paths::LOGS_DIR` | `src/ui/_windows/_controllers/_system.py:28` | 引用 |

**TASK**（10 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `ui._lifecycle._ticker::Ticker` | `src/ui/_windows/_controllers/_shutdown.py:107` | 实例化 |
| `ui._lifecycle._ticker::Ticker` | `src/ui/_windows/_controllers/_shutdown.py:114` | 实例化 |
| `ui._lifecycle._ticker::Ticker` | `src/ui/_windows/_link_watcher.py:47` | 实例化 |
| `ui._lifecycle._ticker::Ticker.after` | `src/ui/_windows/_controllers/_settings.py:82` | 调用 |
| `ui._lifecycle._ticker::Ticker.after` | `src/ui/_windows/_controllers/_shutdown.py:130` | 调用 |
| `ui._lifecycle._ticker::Ticker.after` | `src/ui/_windows/_main_window.py:196` | 调用 |
| `ui._windows._controllers._threads::abandon` | `src/ui/_windows/_controllers/_diagnose.py:155` | 调用 |
| `ui._windows._controllers._threads::abandon` | `src/ui/_windows/_controllers/_source_probe.py:215` | 调用 |
| `ui._windows._controllers._threads::abandon` | `src/ui/_windows/_controllers/_source_probe.py:229` | 调用 |
| `ui._windows._controllers._worker::run_waiting_worker` | `src/ui/_windows/_controllers/_release_notes.py:77` | 调用 |

**UI**（110 点）

| 目标 | 文件:行 | 形式 |
|---|---|---|
| `services.release_feed::check_latest` | `src/ui/_windows/_controllers/_release_notes.py:48` | 调用 |
| `services.release_feed::release_history` | `src/ui/_windows/_controllers/_release_notes.py:36` | 调用 |
| `skin.qss._global::build_global_qss` | `src/ui/_windows/_assembly.py:25` | 调用 |
| `system.profile_env::get_profile` | `src/ui/_primitives/_dialog.py:36` | 调用 |
| `system.profile_env::get_profile` | `src/ui/_windows/_controllers/_diagnose.py:114` | 调用 |
| `system.profile_env::read_token` | `src/ui/_windows/_controllers/_diagnose.py:114` | 调用 |
| `system.shell::drop_topmost` | `src/ui/_primitives/_dialog.py:104` | 调用 |
| `system.shell::open_directory` | `src/ui/_windows/_controllers/_system.py:28` | 调用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_diagnose.py:90` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_diagnose.py:91` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_diagnose.py:147` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_save.py:155` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_save.py:210` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_settings.py:54` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_settings.py:57` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_settings.py:60` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_settings.py:63` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_settings.py:66` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_settings.py:142` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_shutdown.py:59` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_shutdown.py:73` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_shutdown.py:96` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_shutdown.py:97` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_shutdown.py:98` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_shutdown.py:103` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_shutdown.py:126` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_shutdown.py:135` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_verify.py:129` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_controllers/_verify.py:139` | 引用 |
| `ui._bridge._mediator::gui_bridge` | `src/ui/_windows/_file_reviews.py:120` | 引用 |
| `ui._dialogs._check::Round.DIAGNOSE` | `src/ui/_windows/_controllers/_diagnose.py:119` | 引用 |
| `ui._dialogs._check::Round.DIAGNOSE` | `src/ui/_windows/_controllers/_diagnose.py:142` | 引用 |
| `ui._dialogs._check::Round.DIAGNOSE` | `src/ui/_windows/_controllers/_diagnose.py:166` | 引用 |
| `ui._dialogs._check::Round.PROBE` | `src/ui/_windows/_controllers/_source_probe.py:125` | 引用 |
| `ui._dialogs._check::Round.PROBE` | `src/ui/_windows/_controllers/_source_probe.py:144` | 引用 |
| `ui._dialogs._check::Round.PROBE` | `src/ui/_windows/_controllers/_source_probe.py:182` | 引用 |
| `ui._dialogs._check::Round.PROBE` | `src/ui/_windows/_controllers/_source_probe.py:217` | 引用 |
| `ui._dialogs._check::Round.VERIFY` | `src/ui/_windows/_controllers/_verify.py:55` | 引用 |
| `ui._dialogs._check::Round.VERIFY` | `src/ui/_windows/_controllers/_verify.py:94` | 引用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_diagnose.py:109` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_diagnose.py:141` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_diagnose.py:165` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_settings.py:81` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_source_probe.py:108` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_source_probe.py:143` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_source_probe.py:181` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_source_probe.py:216` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_verify.py:54` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_verify.py:66` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_verify.py:88` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_verify.py:155` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_verify.py:180` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_controllers/_verify.py:195` | 调用 |
| `ui._dialogs._check::current_check_window` | `src/ui/_windows/_link_watcher.py:88` | 调用 |
| `ui._dialogs._check::open_check_window` | `src/ui/_windows/_controllers/_diagnose.py:118` | 调用 |
| `ui._dialogs._check::open_check_window` | `src/ui/_windows/_controllers/_source_probe.py:124` | 调用 |
| `ui._dialogs._check::open_check_window` | `src/ui/_windows/_controllers/_verify.py:93` | 调用 |
| `ui._dialogs._file._resolve::FileResolveDialog.resolve` | `src/ui/_windows/_file_reviews.py:98` | 调用 |
| `ui._dialogs._file._sync::FileSyncDialog.notify_update` | `src/ui/_windows/_file_reviews.py:110` | 调用 |
| `ui._dialogs._link::LinkDialog` | `src/ui/_windows/_link_watcher.py:93` | 实例化 |
| `ui._dialogs._notice::NoticeDialog` | `src/ui/_windows/_main_window.py:205` | 实例化 |
| `ui._dialogs._notice::NoticeDialog.notify` | `src/ui/_windows/_controllers/_release_notes.py:85` | 调用 |
| `ui._dialogs._notice::NoticeDialog.notify` | `src/ui/_windows/_controllers/_release_notes.py:91` | 调用 |
| `ui._dialogs._notice::NoticeDialog.notify` | `src/ui/_windows/_controllers/_save.py:69` | 调用 |
| `ui._dialogs._notice::NoticeDialog.notify` | `src/ui/_windows/_controllers/_save.py:83` | 调用 |
| `ui._dialogs._notice::NoticeDialog.notify` | `src/ui/_windows/_controllers/_settings.py:127` | 调用 |
| `ui._dialogs._notice::NoticeDialog.notify` | `src/ui/_windows/_controllers/_verify.py:69` | 调用 |
| `ui._dialogs._release_notes::ReleaseNotesDialog.show_release_notes` | `src/ui/_windows/_controllers/_release_notes.py:92` | 调用 |
| `ui._dialogs._restart::close_restart_wait` | `src/ui/_windows/_controllers/_settings.py:75` | 调用 |
| `ui._dialogs._restart::close_restart_wait` | `src/ui/_windows/_controllers/_settings.py:129` | 调用 |
| `ui._dialogs._restart::finish_restart_wait` | `src/ui/_windows/_controllers/_settings.py:92` | 调用 |
| `ui._dialogs._restart::finish_restart_wait` | `src/ui/_windows/_controllers/_settings.py:126` | 调用 |
| `ui._dialogs._restart::show_restart_wait` | `src/ui/_windows/_controllers/_settings.py:73` | 调用 |
| `ui._dialogs._settings._change::ChangeConfirmDialog.confirm` | `src/ui/_windows/_controllers/_save.py:92` | 调用 |
| `ui._dialogs._settings._change::ChangeConfirmDialog.confirm` | `src/ui/_windows/_controllers/_save.py:143` | 调用 |
| `ui._dialogs._settings::ConfigMode.EDIT` | `src/ui/_windows/_controllers/_settings.py:45` | 引用 |
| `ui._dialogs._settings::ConfigMode.EDIT` | `src/ui/_windows/_controllers/_settings.py:136` | 引用 |
| `ui._dialogs._settings::ConfigMode.EDIT` | `src/ui/_windows/_controllers/_settings.py:151` | 引用 |
| `ui._dialogs._settings::ConfigMode.SETUP` | `src/ui/_windows/_controllers/_settings.py:152` | 引用 |
| `ui._dialogs._settings::ConfigMode.SETUP` | `src/ui/_windows/_controllers/_settings.py:160` | 引用 |
| `ui._dialogs._settings::SettingsDialog` | `src/ui/_windows/_controllers/_settings.py:184` | 实例化 |
| `ui._dialogs._settings::SettingsDialog` | `src/ui/_windows/_controllers/_shutdown.py:74` | 引用 |
| `ui._dialogs._settings::SettingsDialog` | `src/ui/_windows/_link_watcher.py:86` | 引用 |
| `ui._dialogs._shutdown::ShutdownDialog` | `src/ui/_windows/_controllers/_shutdown.py:82` | 实例化 |
| `ui._dialogs._wait::WaitDialog` | `src/ui/_windows/_controllers/_release_notes.py:73` | 实例化 |
| `ui._font::load_font` | `src/ui/_windows/_dashboard.py:70` | 调用 |
| `ui._font::load_font` | `src/ui/_windows/_dashboard.py:74` | 调用 |
| `ui._primitives._dialog::BaseDialog` | `src/ui/_windows/_main_window.py:52` | 引用 |
| `ui._primitives._list::ThemedList` | `src/ui/_primitives/_release_panes.py:53` | 实例化 |
| `ui._primitives._stack::follow_above` | `src/ui/_windows/_controllers/_verify.py:158` | 调用 |
| `ui._windows._controllers._base::BaseController` | `src/ui/_windows/_controllers/_dashboard.py:11` | 引用 |
| `ui._windows._controllers._base::BaseController` | `src/ui/_windows/_controllers/_diagnose.py:73` | 引用 |
| `ui._windows._controllers._base::BaseController` | `src/ui/_windows/_controllers/_release_notes.py:59` | 引用 |
| `ui._windows._controllers._base::BaseController` | `src/ui/_windows/_controllers/_settings.py:37` | 引用 |
| `ui._windows._controllers._base::BaseController` | `src/ui/_windows/_controllers/_shutdown.py:29` | 引用 |
| `ui._windows._controllers._base::BaseController` | `src/ui/_windows/_controllers/_system.py:16` | 引用 |
| `ui._windows._controllers._dashboard::DashboardController` | `src/ui/_windows/_controllers/__init__.py:26` | 引用 |
| `ui._windows._controllers._diagnose::DiagnoseController` | `src/ui/_windows/_controllers/__init__.py:42` | 实例化 |
| `ui._windows._controllers._release_notes::ReleaseNotesController` | `src/ui/_windows/_controllers/__init__.py:30` | 引用 |
| `ui._windows._controllers._save::SaveCoordinator` | `src/ui/_windows/_controllers/_settings.py:51` | 实例化 |
| `ui._windows._controllers._settings::SettingsController` | `src/ui/_windows/_controllers/__init__.py:28` | 引用 |
| `ui._windows._controllers._shutdown::ShutdownController` | `src/ui/_windows/_controllers/__init__.py:29` | 引用 |
| `ui._windows._controllers._source_probe::SourceProbeCoordinator` | `src/ui/_windows/_controllers/_settings.py:52` | 实例化 |
| `ui._windows._controllers._system::LogsController` | `src/ui/_windows/_controllers/__init__.py:27` | 引用 |
| `ui._windows._controllers._verify::VerifyCoordinator` | `src/ui/_windows/_controllers/_settings.py:50` | 实例化 |
| `ui._windows._controllers::build_controllers` | `src/ui/_windows/_assembly.py:32` | 调用 |
| `ui._windows._dashboard::DashboardWidget` | `src/ui/_windows/_main_window.py:91` | 实例化 |
| `ui._windows._file_reviews::FileReviewQueue` | `src/ui/_windows/_main_window.py:95` | 实例化 |
| `ui._windows._link_watcher::LinkWatcher` | `src/ui/_windows/_assembly.py:36` | 实例化 |
| `ui._windows._main_window::BotGUI` | `src/ui/_windows/_assembly.py:24` | 实例化 |

### 3.2 块内日志调用点（38 点，单列）

本块按「定义主类」口径的 LOG 类共 **49** 点 = 本节 38 点 + 3.1 LOG 组的 11 点（`utils.logger` 上的 `get_logger` 9 点与 `GUI_FORMATTER` 1 点，外加块内实例化 `TextHandler` 1 点）。

`get_logger(...)` 取用另有 9 点：`src/ui/_windows/_controllers/_base.py:38`（`self.logger = get_logger(self.LOGGER_NAME)`）、`_decorator.py:13`、`_diagnose.py:27`、`_release_notes.py:22`、`_source_probe.py:32`、`src/ui/_windows/_link_watcher.py:23`、`src/ui/_windows/_main_window.py:78`、`:174`，以及 `src/ui/_primitives/_dialog.py:40`（取用并立即落一行日志，两件事同一行）。

| 文件:行 | 落点 | 形式 |
|---|---|---|
| `src/ui/_windows/_controllers/_dashboard.py:21` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_diagnose.py:69` | `_logger.debug` | 日志调用 |
| `src/ui/_windows/_controllers/_diagnose.py:106` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_diagnose.py:111` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_diagnose.py:117` | `logger.debug` | 日志调用 |
| `src/ui/_windows/_controllers/_release_notes.py:41` | `_logger.debug` | 日志调用 |
| `src/ui/_windows/_controllers/_release_notes.py:79` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_release_notes.py:84` | `logger.error` | 日志调用 |
| `src/ui/_windows/_controllers/_release_notes.py:89` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_save.py:35` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_save.py:39` | `logger.debug` | 日志调用 |
| `src/ui/_windows/_controllers/_save.py:109` | `logger.debug` | 日志调用 |
| `src/ui/_windows/_controllers/_settings.py:134` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_settings.py:143` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_settings.py:154` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_settings.py:169` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_settings.py:172` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_settings.py:197` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_shutdown.py:60` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_shutdown.py:86` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_shutdown.py:94` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_shutdown.py:106` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_shutdown.py:111` | `logger.debug` | 日志调用 |
| `src/ui/_windows/_controllers/_shutdown.py:118` | `logger.debug` | 日志调用 |
| `src/ui/_windows/_controllers/_shutdown.py:129` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_shutdown.py:137` | `logger.error` | 日志调用 |
| `src/ui/_windows/_controllers/_source_probe.py:79` | `_logger.debug` | 日志调用 |
| `src/ui/_windows/_controllers/_source_probe.py:115` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_source_probe.py:195` | `logger.error` | 日志调用 |
| `src/ui/_windows/_controllers/_system.py:25` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_verify.py:68` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_verify.py:128` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_verify.py:138` | `logger.info` | 日志调用 |
| `src/ui/_windows/_controllers/_verify.py:198` | `logger.debug` | 日志调用 |
| `src/ui/_windows/_link_watcher.py:64` | `_logger.debug` | 日志调用 |
| `src/ui/_windows/_main_window.py:157` | `_logger.debug` | 日志调用 |
| `src/ui/_windows/_main_window.py:160` | `_logger.debug` | 日志调用 |
| `src/ui/_windows/_main_window.py:203` | `_logger.error` | 日志调用 |

### 3.3 块外消费点（143 点）

| 文件:行 | 块内目标 | 形式 |
|---|---|---|
| `bot/_main.py:89` | `ui._windows._assembly::create_gui` | 调用 |
| `bot/_main.py:156` | `ui._windows._controllers._settings::SettingsController` | 引用 |
| `bot/_main.py:157` | `ui._windows._controllers._shutdown::ShutdownController` | 引用 |
| `ui/_dialogs/_check.py:66` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_check.py:79` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_check.py:96` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_check.py:111` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_check.py:153` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_check.py:174` | `ui._primitives._stack::bring_front` | 调用 |
| `ui/_dialogs/_check.py:262` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_check.py:282` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_file/_base.py:19` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_file/_base.py:30` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_file/_edit.py:42` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_file/_edit.py:59` | `ui._primitives._buttons::ButtonBar` | 实例化 |
| `ui/_dialogs/_file/_edit.py:61` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_file/_edit.py:74` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_file/_edit.py:79` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_file/_panel.py:38` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_file/_panel.py:53` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_file/_resolve.py:61` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_file/_resolve.py:80` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_file/_resolve.py:119` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_file/_resolve.py:134` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_file/_resolve.py:138` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_file/_resolve.py:241` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_file/_resolve.py:243` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_file/_sync.py:44` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_file/_sync.py:91` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_file/_sync.py:93` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_file_row.py:36` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_file_row.py:43` | `ui._primitives._buttons::ButtonBar` | 实例化 |
| `ui/_dialogs/_file_row.py:45` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_file_row.py:51` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_file_row.py:57` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_link.py:19` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_link.py:39` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_link.py:62` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_notice.py:33` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_notice.py:55` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_notice.py:61` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_notice.py:73` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_notice.py:124` | `ui._primitives._layout::make_scroller` | 调用 |
| `ui/_dialogs/_release_notes.py:27` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_release_notes.py:40` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_release_notes.py:43` | `ui._primitives._release_panes::PaneEntry` | 实例化 |
| `ui/_dialogs/_release_notes.py:44` | `ui._primitives._release_panes::ReleasePanes` | 实例化 |
| `ui/_dialogs/_release_notes.py:46` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings.py:73` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_settings.py:91` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_settings.py:234` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_settings.py:244` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_settings/_change.py:25` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_settings/_change.py:112` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings/_change.py:114` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings/_chrome.py:117` | `ui._primitives._layout::clear_layout` | 调用 |
| `ui/_dialogs/_settings/_chrome.py:223` | `ui._primitives._layout::make_scroller` | 调用 |
| `ui/_dialogs/_settings/_chrome.py:274` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_settings/_chrome.py:279` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_settings/_chrome.py:287` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_settings/_chrome.py:292` | `ui._primitives._buttons::ButtonSpec` | 实例化 |
| `ui/_dialogs/_settings/_chrome.py:299` | `ui._primitives._buttons::ButtonBar` | 实例化 |
| `ui/_dialogs/_settings/_field.py:79` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_settings/_field.py:198` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_settings/_inputs.py:96` | `ui._primitives._factory::make_combo` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:43` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:45` | `ui._primitives._list::ThemedList` | 实例化 |
| `ui/_dialogs/_settings/_list_widget.py:68` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:71` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:74` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:115` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_settings/_list_widget.py:129` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:140` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:142` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:183` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_settings/_list_widget.py:185` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings/_reset.py:42` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_settings/_reset.py:45` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_settings/_source_button.py:30` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_shutdown.py:17` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_shutdown.py:34` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_shutdown.py:44` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_shutdown.py:47` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_wait.py:23` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_dialogs/_wait.py:32` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_wait.py:42` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_dialogs/_wait.py:56` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_dialogs/_wait.py:94` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_dialogs/_wait.py:105` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_guide/_conflict.py:50` | `ui._primitives._list::ThemedList` | 实例化 |
| `ui/_guide/_conflict.py:58` | `ui._primitives._marquee::MarqueeLabel` | 实例化 |
| `ui/_guide/_conflict.py:123` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_conflict.py:134` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_form.py:42` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_guide/_form.py:68` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_form.py:150` | `ui._primitives._factory::make_combo` | 调用 |
| `ui/_guide/_form.py:157` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_form.py:178` | `ui._primitives._factory::fill_combo` | 调用 |
| `ui/_guide/_launch.py:27` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_guide/_panel.py:83` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_guide/_panel.py:115` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_panel.py:202` | `ui._primitives._marquee::MarqueeLabel` | 实例化 |
| `ui/_guide/_panel.py:204` | `ui._primitives._marquee::MarqueeLabel` | 实例化 |
| `ui/_guide/_panel.py:216` | `ui._primitives._check::TickedCheckBox` | 实例化 |
| `ui/_guide/_picker.py:53` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_guide/_picker.py:73` | `ui._primitives._list::ThemedList` | 实例化 |
| `ui/_guide/_picker.py:78` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_picker.py:80` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_picker.py:82` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_picker.py:85` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_picker.py:88` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_picker.py:92` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_platform.py:49` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_guide/_platform.py:66` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_guide/_platform.py:73` | `ui._primitives._layout::make_scroller` | 调用 |
| `ui/_guide/_platform.py:75` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_platform.py:173` | `ui._primitives._layout::clear_layout` | 调用 |
| `ui/_guide/_platform_block.py:70` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_guide/_platform_block.py:79` | `ui._primitives._layout::clear_layout` | 调用 |
| `ui/_guide/_platform_block.py:136` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_platform_block.py:156` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_platform_block.py:165` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_progress.py:78` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_guide/_progress.py:88` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_guide/_progress.py:103` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_progress.py:154` | `ui._primitives._dialog::ClosePolicy` | 引用 |
| `ui/_guide/_search.py:72` | `ui._primitives._factory::make_combo` | 调用 |
| `ui/_guide/_search.py:126` | `ui._primitives._list::ThemedList` | 实例化 |
| `ui/_guide/_versions_dialog.py:42` | `ui._primitives._dialog::BaseDialog` | 引用 |
| `ui/_guide/_versions_dialog.py:66` | `ui._primitives._layout::set_margins` | 调用 |
| `ui/_guide/_versions_dialog.py:75` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_versions_dialog.py:77` | `ui._primitives._factory::make_button` | 调用 |
| `ui/_guide/_versions_dialog.py:106` | `ui._primitives._layout::clear_layout` | 调用 |
| `ui/_guide/_versions_dialog.py:129` | `ui._primitives._release_panes::PaneEntry` | 实例化 |
| `ui/_guide/_versions_dialog.py:136` | `ui._primitives._release_panes::ReleasePanes` | 实例化 |
| `bot/_main.py:158` | `ui._windows._main_window::BotGUI` | 方法调用 `set_shutdown_handler` |
| `bot/_main.py:158` | `ui._windows._controllers._shutdown::ShutdownController` | 方法调用 `shutdown_now` |
| `bot/_main.py:162` | `ui._windows._controllers._settings::SettingsController` | 方法调用 `show_setup_dialog` |
| `bot/_main.py:187` | `ui._windows._main_window::BotGUI` | 方法调用 `show_notice` |
| `bot/_main.py:212` | `ui._windows._main_window::BotGUI` | 方法调用 `show_notice` |
| `bot/_main.py:217` | `ui._windows._controllers._shutdown::ShutdownController` | 方法调用 `request_exit_from` |
| `bot/_main.py:225` | `ui._windows._main_window::BotGUI` | 方法调用 `show_file_update` |
| `bot/_main.py:240` | `ui._windows._main_window::BotGUI` | 方法调用 `show_file_resolve` |

## 四、重复候选

方法：先做「去 docstring 的规范化体」MD5 精确分组（`ast.dump(..., include_attributes=False)`），再按 `difflib` 比值与同用途人工复核；两侧都必须给出文件:行。D 档按 00-统计方案：D0–D2 且同层同包才算「可合并」，D3 是跨层边界副本，D4 是同字面/同形不同义。

### 4.1 D0/D1：同层同包，可合并（4 条）

| 编号 | 两侧（或三侧）证据 | 证据要点 | D 档 | 建议宿主 | 置信度 |
|---|---|---|---|---|---|
| C1 | `src/ui/_windows/_controllers/_diagnose.py:27` / `:76` | 模块级 `_logger = get_logger("GUI.Diagnose")` 与类属性 `LOGGER_NAME = "GUI.Diagnose"` 同一字面写两遍；worker 走模块级，控制器走 `BaseController.__init__` 注入 | D0 | 模块级常量 `_LOGGER_NAME = "GUI.Diagnose"`，`get_logger(_LOGGER_NAME)`，`LOGGER_NAME = _LOGGER_NAME` | 高 |
| C2 | `src/ui/_windows/_controllers/_release_notes.py:22` / `:63` | 同上，字面 `GUI.ReleaseNotes` 两处 | D0 | 同 C1 | 高 |
| C3 | `src/ui/_windows/_controllers/_base.py:43` / `src/ui/_windows/_main_window.py:129` / `:166` | 三处硬拼 `f"btn_{key}"`：`btn_id` 属性、工具栏 `add()` 的 `btn_id`、`closeEvent` 里 `_handle_button(f"btn_{ToolbarKey.SHUTDOWN}")`；改了任一处，`action_map` 查不到只会留一行 debug，静默失联 | D1 | 抽 `button_id(key)` 到 `_primitives` 或 `_controllers/__init__`，三处改调 | 高（耦合风险） |
| C4 | `src/ui/_primitives/_layout.py:12` / `src/ui/_primitives/_buttons.py:45`、`src/ui/_primitives/_release_panes.py:71`（另 8 处在块外） | `set_margins` 是「四边同值」的统一入口，但全仓 10 处直接 `layout.setContentsMargins(0, 0, 0, 0)` 绕过它，其中 2 处在块内 | D1 | 改调 `set_margins(layout, 0)`（`_EDGES` 已在同文件内） | 中（纯风格统一，行为等价） |

### 4.2 D2：同用途近似，需人工定夺（4 条）

| 编号 | 两侧证据 | 证据要点 | D 档 | 建议宿主 | 置信度 |
|---|---|---|---|---|---|
| C5 | `src/ui/_windows/_controllers/_threads.py:16` `abandon()` ↔ `src/ui/_guide/_platform.py:46`+`:99`、`src/ui/_guide/_versions_dialog.py:39`+`:96` | 两边都是「线程没跑完就把引用交给模块级集合，`finished` 时自弃」。本块版本多出 `requestInterruption()`、`setParent(None)`、`deleteLater` | D2 | `_controllers/_threads.py` 把 `abandon` 泛化为公共「暂养集合」工具，01 块（`src/ui/_guide`）改调 | 中（跨块，行为等价但收益一般） |
| C6 | `src/ui/_windows/_main_window.py:43` `_result_owner()` ↔ `src/ui/_primitives/_stack.py:34` `bring_front()` | 都取 `QApplication.activeModalWidget()` 作「有没有别的模态窗占着」的判据；一个返回宿主（带 `BaseDialog.RESULT_WINDOW` 特例），一个直接 return 让位 | D2 | `_primitives/_stack.py`（已有 `_lifts` 注册表），`_result_owner` 可建立在它之上 | 中 |
| C7 | `src/ui/_windows/_main_window.py:163` `BotGUI.closeEvent` ↔ `src/ui/_dialogs/_link.py:78` `LinkDialog.closeEvent` | 同形：`event.ignore()` 后转给一个动作（`_handle_button("btn_shutdown")` / `_dismiss(self._on_close)`） | D2 | 记录不合并：`BotGUI` 是 `QMainWindow`，`BaseDialog` 的 `ClosePolicy.HOOK` 机制接不上 | 中 |
| C8 | `src/ui/_windows/_controllers/_decorator.py:28` `gui_guard` ↔ `src/bot/error_guard.py:87` `error_guard` | 两者都只是 `src/utils/error_guard.py:29` `guard(...)` 的薄包装，差别在 stage 串与 `catch_all` | D2 | 保持两处（层契约 `bot → ui` 单向，反向合并不成立），仅把 stage 串收进各自常量 | 高（结论：不可合并） |

### 4.3 D3：边界副本（跨层复制，层契约不许单向复用）（2 条）

| 编号 | 两侧证据 | 证据要点 | D 档 | 建议宿主 | 置信度 |
|---|---|---|---|---|---|
| C9 | `src/ui/_windows/_file_reviews.py:20` `_TemplateReview` ↔ `src/bot/_managers/_initialization.py:41` `_FileTemplateReview` | 字段完全一致：`source: str`、`item: ConfigRef`、`root: Path \| None`；归一化体 MD5 相同 | D3 | `src/ui/_windows/_file_reviews.py`（`bot` 可 import `ui`，反向不行） | 高 |
| C10 | `src/ui/_windows/_file_reviews.py:27` `_ContentReview` ↔ `src/bot/_managers/_initialization.py:50` `FileContentReview` | 同样 7 个字段，字段序相反（ui: `old/new/old_label/new_label/source/item/root`；bot: `source/item/root/old/new/old_label/new_label`）。当前无错位：bot 侧按名读（`src/bot/_managers/_manager.py:75-90`），ui 侧按 ui 序收（`src/ui/_windows/_main_window.py:240`） | D3 | 同上，字段序取 ui 侧；合并时顺带消掉「同名异序」这个踩点 | 高 |

### 4.4 D4：同字面/同形不同义（7 条）

| 编号 | 两侧证据 | 证据要点 | D 档 | 处理建议 | 置信度 |
|---|---|---|---|---|---|
| C11 | `src/ui/_windows/_controllers/_source_probe.py:35` `_opening_rows` ↔ `src/utils/network/_probe.py:35` `opening_rows` | 同名不同义：本块是「多计划合并成整轮一张表」的适配器，工具层是「单计划生成首帧」的生成器 | D4 | 不合并；建议改名 `_merge_opening_rows`。另注：函数体 `opening_rows(plans[-1])` 在 `:37`/`:38` 各调一次，可先存变量少算一遍 | 高 |
| C12 | `src/ui/_dialogs/_check.py:167` `CheckDialog.bring_front` ↔ `src/ui/_primitives/_stack.py:34` `bring_front` | 实例方法仅一行转发模块函数，唯一调用点是同文件 `:165` 的 `self.bring_front()`；同名遮蔽 | D4 | 调用点直接改 `bring_front(self)` 并删方法，或保留但注明遮蔽 | 中 |
| C13 | `src/ui/_windows/_controllers/_shutdown.py:24`(`100`)、`:26`(`1000`)/`src/ui/_windows/_link_watcher.py:18`(`1000`)、`src/ui/_primitives/_dialog.py:23`(`2000`)、`src/ui/_primitives/_marquee.py:15`/`:12`(`40`/`60`)、`src/ui/_windows/_main_window.py:37`(`800`)、`src/ui/_windows/_controllers/_settings.py:34`(`1200`)、`src/ui/_windows/_controllers/_shutdown.py:25`(`5000`) | 同字面不同义：轮询、缓冲、置顶时长、走行速度、重弹延时、启动等待、超时，各自独立语义 | D4 | 不合并；登记以免后续普查按「数值重复」误判 | 高 |
| C14 | `src/ui/_primitives/_marquee.py:55-61` ↔ `src/ui/_dialogs/_table.py:183-186` | `resizeEvent` 样板：`super().resizeEvent(event)` + 一次 refit，比值 0.89 | D4 | 不合并（一个重算滚动周期，一个重算换行高度） | 高 |
| C15 | `src/ui/_windows/_dashboard.py:61` `DashboardWidget(QTextEdit)` ↔ `src/ui/_dialogs/_table.py:54` `RowTable(QTextEdit)` | 同一个 Qt 基类、都做纯文本面板，但一个是日志追加面板、一个是行表渲染 | D4 | 不合并 | 高 |
| C16 | `src/ui/_primitives/_dialog.py:87`(`hold_on_top`) / `:96`(`_drop_topmost`) ↔ `src/ui/_guide/_launch.py:44` | 同字面 `WindowStaysOnTopHint`，语义相反：本块是「短暂压住、到点自动摘旗」，引导块是构造 flags 时直设、永不摘 | D4 | 跨块：引导块改用 `hold_on_top()`，或显式声明常驻并在关闭时复位；需 01 块确认意图 | 中 |
| C17 | `src/ui/_windows/_controllers/_base.py:30` `_execute` 等一批空体/纯 docstring 成员与异常类 | 去 docstring 后全为 `pass`，MD5 必然撞一起，属归一化噪声，**不是重复** | D4 | 不合并；后续普查需按「有实体语句」过滤 | 高 |

### 4.5 指定核验：两个引导窗的 `closeEvent` 同体

| 编号 | 两侧证据 | 核验结论 | D 档 | 归属 |
|---|---|---|---|---|
| V1 | `src/ui/_guide/_platform.py:99-106` ↔ `src/ui/_guide/_versions_dialog.py:96-103` | **确为同体**：docstring 与函数体逐行一致（`if self._task.isRunning():` → `_RUNNING.add(task)` → `finished.connect(lambda: _RUNNING.discard(task))` → `super().closeEvent(event)`），差异仅 `_RUNNING` 的元素类型（`set[CatalogTask]` / `set[VersionsTask]`） | D0 | 两侧都不在本块（归 01 块 `src/ui/_guide`）；与本块 C5 是同一族「关窗时线程暂养」机制，建议统一由 `_controllers/_threads.py` 提供 |

## 五、孤儿候选（36 条）

判据：除定义文件外无生产消费者（跨文件调用点 = 0 且块外消费点 = 0）。测试引用不计。

| # | 对象 | 文件:行 | 类别 | 同文件消费者 | 说明 |
|---|---|---|---|---|---|
| 1 | `_DANGER_ACTIONS` | `src/ui/_windows/_main_window.py:40` | BTN | 有 | 文件私有，仅本文件内使用 |
| 2 | `_TOPMOST_BRIEF_MS` | `src/ui/_primitives/_dialog.py:23` | CFG | 有 | 文件私有，仅本文件内使用 |
| 3 | `_LOOP_GAP` | `src/ui/_primitives/_marquee.py:12` | CFG | 有 | 文件私有，仅本文件内使用 |
| 4 | `_ROLL_SPEED` | `src/ui/_primitives/_marquee.py:15` | CFG | 有 | 文件私有，仅本文件内使用 |
| 5 | `_STARTUP_WAIT_DELAY` | `src/ui/_windows/_controllers/_settings.py:34` | CFG | 有 | 文件私有，仅本文件内使用 |
| 6 | `_SHUTDOWN_POLL_MS` | `src/ui/_windows/_controllers/_shutdown.py:24` | CFG | 有 | 文件私有，仅本文件内使用 |
| 7 | `_SHUTDOWN_TIMEOUT_MS` | `src/ui/_windows/_controllers/_shutdown.py:25` | CFG | 有 | 文件私有，仅本文件内使用 |
| 8 | `_EXIT_DELAY_MS` | `src/ui/_windows/_controllers/_shutdown.py:26` | CFG | 有 | 文件私有，仅本文件内使用 |
| 9 | `_POLL_MS` | `src/ui/_windows/_link_watcher.py:18` | CFG | 有 | 文件私有，仅本文件内使用 |
| 10 | `_NOTICE_RETRY_DELAY_MS` | `src/ui/_windows/_main_window.py:37` | CFG | 有 | 文件私有，仅本文件内使用 |
| 11 | `_log_shown` | `src/ui/_primitives/_dialog.py:34` | LOG | 有 | 文件私有，仅本文件内使用 |
| 12 | `_logger` | `src/ui/_windows/_controllers/_decorator.py:13` | LOG | 有 | 文件私有，仅本文件内使用 |
| 13 | `_report` | `src/ui/_windows/_controllers/_decorator.py:20` | LOG | 有 | 文件私有，仅本文件内使用 |
| 14 | `_logger` | `src/ui/_windows/_controllers/_diagnose.py:27` | LOG | 有 | 文件私有，仅本文件内使用 |
| 15 | `_logger` | `src/ui/_windows/_controllers/_release_notes.py:22` | LOG | 有 | 文件私有，仅本文件内使用 |
| 16 | `_log_changes` | `src/ui/_windows/_controllers/_save.py:31` | LOG | 有 | 文件私有，仅本文件内使用 |
| 17 | `_logger` | `src/ui/_windows/_controllers/_source_probe.py:32` | LOG | 有 | 文件私有，仅本文件内使用 |
| 18 | `_logger` | `src/ui/_windows/_link_watcher.py:23` | LOG | 有 | 文件私有，仅本文件内使用 |
| 19 | `_DiagnoseWorker` | `src/ui/_windows/_controllers/_diagnose.py:36` | TASK | 有 | 文件私有，仅本文件内使用 |
| 20 | `_ReleaseNotesWorker` | `src/ui/_windows/_controllers/_release_notes.py:25` | TASK | 有 | 文件私有，仅本文件内使用 |
| 21 | `_ProbeWorker` | `src/ui/_windows/_controllers/_source_probe.py:42` | TASK | 有 | 文件私有，仅本文件内使用 |
| 22 | `_ORPHANS` | `src/ui/_windows/_controllers/_threads.py:11` | TASK | 有 | 文件私有，仅本文件内使用 |
| 23 | `P` | `src/ui/_windows/_controllers/_decorator.py:16` | TYPE | 有 | 文件私有，仅本文件内使用 |
| 24 | `T` | `src/ui/_windows/_controllers/_decorator.py:17` | TYPE | 有 | 文件私有，仅本文件内使用 |
| 25 | `_Worker` | `src/ui/_windows/_controllers/_threads.py:13` | TYPE | 有 | 文件私有，仅本文件内使用 |
| 26 | `_TemplateReview` | `src/ui/_windows/_file_reviews.py:20` | TYPE | 有 | 文件私有，仅本文件内使用 |
| 27 | `_ContentReview` | `src/ui/_windows/_file_reviews.py:27` | TYPE | 有 | 文件私有，仅本文件内使用 |
| 28 | `_CHECK_POINTS` | `src/ui/_primitives/_check.py:21` | UI | 有 | 文件私有，仅本文件内使用 |
| 29 | `_CHECK_STROKE` | `src/ui/_primitives/_check.py:24` | UI | 有 | 文件私有，仅本文件内使用 |
| 30 | `_EDGES` | `src/ui/_primitives/_layout.py:9` | UI | 有 | 文件私有，仅本文件内使用 |
| 31 | `_lifts` | `src/ui/_primitives/_stack.py:14` | UI | 有 | 文件私有，仅本文件内使用 |
| 32 | `_LiftOnActivate` | `src/ui/_primitives/_stack.py:17` | UI | 有 | 文件私有，仅本文件内使用 |
| 33 | `_CONTROLLER_CLASSES` | `src/ui/_windows/_controllers/__init__.py:25` | UI | 有 | 文件私有，仅本文件内使用 |
| 34 | `_opening_rows` | `src/ui/_windows/_controllers/_source_probe.py:35` | UI | 有 | 文件私有，仅本文件内使用 |
| 35 | `_LogSignal` | `src/ui/_windows/_dashboard.py:19` | UI | 有 | 文件私有，仅本文件内使用 |
| 36 | `_result_owner` | `src/ui/_windows/_main_window.py:43` | UI | 有 | 文件私有，仅本文件内使用 |

结论：36 条孤儿候选全部是 `_` 前缀的文件私有用具（常量、模块级 logger、worker 类、数据类、装饰器助手），且**全部有同文件消费者**，属「本文件自洽」而非死代码；公开定义中只有 `DiagnoseFlow` 一个 0 点者，见 6.3 观察项。

## 六、本块计数与小结

### 6.1 定义按类别（74 条）

| 类别 | EX | LOG | MSG | BTN | TOOL | TYPE | CFG | PATH | TASK | UI | PLUGIN | MIGRATE | OTHER | 合计 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 定义数 | 1 | 9 | 0 | 4 | 0 | 8 | 9 | 0 | 6 | 37 | 0 | 0 | 0 | 74 |

### 6.2 调用点按类别（块内 293 点 + 块外 143 点）

| 类别 | EX | LOG | MSG | BTN | TOOL | TYPE | CFG | PATH | TASK | UI | PLUGIN | MIGRATE | OTHER | 合计 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 块内点 | 9 | 49 | 32 | 19 | 35 | 7 | 21 | 1 | 10 | 110 | 0 | 0 | 0 | 293 |

块外 143 点集中在 20 个块内对象：`make_button` 42、`set_margins` 21、`BaseDialog` 17、`ClosePolicy` 15、`ButtonSpec` 10、`clear_layout`/`ThemedList` 各 4、`ButtonBar`/`make_combo`/`make_scroller`/`MarqueeLabel` 各 3、`PaneEntry`/`ReleasePanes` 各 2、`TickedCheckBox`/`fill_combo`/`bring_front`/`create_gui`/`SettingsController`/`ShutdownController` 各 1，另有实例方法调用点 `BotGUI` 5 个、`ShutdownController` 2 个、`SettingsController` 1 个（只经实例、无裸名，3.3 表内已逐条列出）。

### 6.3 观察项（拿不准，未硬判）

1. `DiagnoseFlow`（`src/ui/_windows/_controllers/_diagnose.py:30`）只有在注解里出现（`src/ui/_windows/_assembly.py:15`、`:21`，`src/ui/_windows/_controllers/__init__.py`:13、`:35`），按口径不计调用点；它确实是跨文件的类型契约，故不入孤儿。
2. `hold_on_top(duration_ms=...)` 唯一调用点是 `BaseDialog.show` 内的 `self.hold_on_top()`（`src/ui/_primitives/_dialog.py:82`），从无外部传参，形参 `duration_ms` 实际只有默认值路径 —— 可视为冗余形参（D2 级观察，未判）。
3. `TextHandler`（`src/ui/_windows/_dashboard.py:25`）跨线程安全靠 `_LogSignal`（`:32` 连接、`:37 emit`）转到 GUI 线程，机制成立；但 `TextHandler` 与 `_LogSignal` 的配对关系没有任何类型约束，删其一不会报错 —— 结构脆弱点，非重复。
4. `_DANGER_ACTIONS`（`src/ui/_windows/_main_window.py:40`）只在 `_main_window.py` 内使用，与 `skin.theme._buttons.ButtonStyle.DANGER` 靠语义约定对齐，新增危险动作无强制同步。
5. `abandon()`（`_controllers/_threads.py:16`）对 `QThread` 做 `setParent(None)` 后依赖 `finished` 触发 `deleteLater`；若退出流程先销毁 `QApplication` 而线程仍跑，这两个连接不会回调 —— 需人工确认是否可达。
6. `_opening_rows` 内 `opening_rows(plans[-1])` 调了两次（`src/ui/_windows/_controllers/_source_probe.py:37`、`:38`），多算一遍首帧；属性能小账，未判。
7. 块外只经实例方法调用的 8 点（`src/bot/_main.py:158`×2、`162`、`187`、`212`、`217`、`225`、`240`）无裸名可得，靠 AST 的别名解析抓不到，已手工补入 3.3；后续普查对「方法调用」类消费需同法补漏。
8. `src/bot/_managers/_initialization.py:31` `_FileUpdate` 没有 ui 侧孪生，字段与 `BotGUI.show_file_update(source, item, root)` 一一对应但不传 `text` —— 边界不对称，暂记。

### 6.4 小结

- 块内没有死代码：全部 74 条定义都至少有一个同文件消费者。
- 块内没有真正的孤儿：36 条孤儿候选都是文件私有用具且自洽；唯一公开的 0 点者是类型别名 `DiagnoseFlow`。
- 可合并的重复集中在两处：logger 名双写（C1/C2）与 `btn_` 前缀约定（C3），都在同包同层，改动面小、收益明确。
- 最值得先动的是 C10（`_ContentReview`/`FileContentReview` 同名异序的跨层副本）：当前靠关键字读取侥幸没出错，合并时顺手统一字段序。
- C16（引导块直设常驻置顶）跨块，需 01 块一起看。

### 6.5 候选汇总（汇总窗回填）

- 重复候选 17 条（C1–C17，按第四节表行）；另有指定核验 V1 一条未入号。
- D 档分布：D0 2、D1 2、D2 4、D3 2、D4 7。
- 本节原缺候选总数与定义/调用分类表，由汇总窗按表行回填；不改变第四节逐条判定。
