状态：待施工

# 02 · src/ui/_dialogs 分块普查（只读）

按 `00-统计方案.md` 的口径记账：只列证据、只给建议宿主，不合并、不改码。路径均相对仓根，行号为现读。

## 一、范围与基数

### 扫到的文件（25 个 .py，排除 `__pycache__`）

| 文件 | 行 | 文件 | 行 |
| :--- | ---: | :--- | ---: |
| `src/ui/_dialogs/__init__.py` | 32 | `src/ui/_dialogs/_settings/__init__.py` | 318 |
| `src/ui/_dialogs/_check.py` | 283 | `src/ui/_dialogs/_settings/_change.py` | 118 |
| `src/ui/_dialogs/_diff.py` | 232 | `src/ui/_dialogs/_settings/_chrome.py` | 308 |
| `src/ui/_dialogs/_file/__init__.py` | 9 | `src/ui/_dialogs/_settings/_field.py` | 209 |
| `src/ui/_dialogs/_file/_base.py` | 47 | `src/ui/_dialogs/_settings/_inputs.py` | 134 |
| `src/ui/_dialogs/_file/_edit.py` | 122 | `src/ui/_dialogs/_settings/_list_widget.py` | 229 |
| `src/ui/_dialogs/_file/_panel.py` | 58 | `src/ui/_dialogs/_settings/_reset.py` | 76 |
| `src/ui/_dialogs/_file/_resolve.py` | 289 | `src/ui/_dialogs/_settings/_source_button.py` | 50 |
| `src/ui/_dialogs/_file/_sync.py` | 99 | `src/ui/_dialogs/_shutdown.py` | 56 |
| `src/ui/_dialogs/_file_row.py` | 175 | `src/ui/_dialogs/_table.py` | 186 |
| `src/ui/_dialogs/_link.py` | 95 | `src/ui/_dialogs/_wait.py` | 106 |
| `src/ui/_dialogs/_notice.py` | 185 | | |
| `src/ui/_dialogs/_release_notes.py` | 68 | | |
| `src/ui/_dialogs/_restart.py` | 56 | | |

合计 25 文件、3540 行（与 00 文档「25 文件、约 3.5k」一致）。

### 基数

| 项 | 数 | 口径 |
| :--- | ---: | :--- |
| 定义账 | 74 | 顶层 class/def/async def + 模块级可复用绑定（常量、单例、类型别名、模块级表）；`__init__` 的纯转发与 `__all__` 不计；类内方法与信号不单列，枚举成员数写行内 |
| 调用点（本块发出，指向另一份本地文件的对象） | 465 | 含调用、实例化、常量引用、继承、日志方法调用；排除 import 行、类型注解、标准库、第三方；其中 41 点指向本包其它弹窗文件，424 点指向块外 |
| 被调对象数（本块发出，按对象名） | 86 | 块内 22 个 + 块外 64 个 |
| 本块定义被块外消费点 | 55 | 11 个 `src/ui/_windows/**` 生产文件消费 16 个本块定义；测试不计 |
| 调用点合计（发出 + 回流） | 520 | 465 + 55；块内互引 41 点只在 §3.2 记一次，不重复 |
| 被调对象合计 | 99 | 86 + 块外回流新引入 13 |
| 重复候选 | 10 | D0 1、D1 5、D2 4；另 D3 0（单列）、D4 说明 4 条（单列、不入候选数） |
| 孤儿候选 | 0 | 无「定义文件外零生产消费」的公开对象；仅注解消费与私有实现各另表 |

### 未覆盖项

- `__pycache__`、`.md`、`build/`、仓外件按 00 文档排除；本块无生成物。
- 测试不计生产消费，仅用于确认孤儿判定：`devtools/tests/test_config_inputs.py`、`test_connectivity_check.py`、`test_dialog_close_policy.py`、`test_notice_dialog.py`、`test_persona_sync.py`、`test_probe_gate.py` 引用了块内 `ConfigMode`、`ComboInput`、`make_input`、`ResetRegistry`、`current_check_window`、`NoticeDialog` 等，已核验为测试引用。
- `finshin/sdk`、`finshin/adapter/tg`、`devtools/_style_checks`、`devtools` 顶层三脚本、`src/services`、`src/core`、`src/bootstrap` 均未引用本块（已 grep 核验），故无块外其它包消费点。
- 本块无 `raise`、无自定义异常、无 PATH 长串、无 SQL/QSS 长串、无 MIGRATE 对象；EX/PATH/PLUGIN/MIGRATE 计数为 0 属实况，非漏项。
- `src/ui/_dialogs/__init__.py` 只有 32 行转发（`__all__` + `from ... import`），按 00 口径不计定义，仅记「转发门面」这一条观察。
- 主题令牌（`skin.theme`）按成员逐条计常量引用（如 `SETTINGS_DIALOG`、`NOTICE_DIALOG`），每处调用各记一点；`skin.qss` 的构建器同理。

## 二、定义账

字段：类别 / 对象 / 文件:行 / 类型 / 公开度 / 跨文件消费（另文件另算，含继承、实例化、调用、常量引用）/ 备注。共 74 条；枚举成员数、`Inputs` 别名字数写行内。`__init__.py` 的转发名与 `__all__` 不计。

| # | 类别 | 对象 | 文件:行 | 类型 | 公开度 | 跨文件消费 | 备注 |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | TYPE | `Round` | `src/ui/_dialogs/_check.py`:33 | class(enum, 3 成员) | 公开 | 9 点（块外） | 轮次协议串 VERIFY/DIAGNOSE/PROBE；`_verify`/`_diagnose`/`_source_probe` 三处按轮分支 |
| 2 | UI | `_window` | `src/ui/_dialogs/_check.py`:44 | const(单例) | 私有 | 仅本文件 | 检查窗进程级唯一实例，关窗交还 |
| 3 | UI | `open_check_window` | `src/ui/_dialogs/_check.py`:47 | def | 公开 | 3 点（块外） | 取用已在跑的同轮窗，否则建新窗 |
| 4 | UI | `current_check_window` | `src/ui/_dialogs/_check.py`:58 | def | 公开 | 15 点（块外） | 只查询不建窗；块外消费量第一梯队 |
| 5 | UI | `CheckDialog` | `src/ui/_dialogs/_check.py`:66 | class | 公开 | 0（跨文件仅 `_verify.py`:49 注解） | 表格窗，按轮复用；实例化仅本文件 |
| 6 | UI | `_DIFF_STYLE` | `src/ui/_dialogs/_diff.py`:16 | const(dict) | 私有 | 仅本文件 | 分段标签→(颜色, 前缀) 映射；与 `skin.theme` 三段色同源引用 |
| 7 | TYPE | `_Line` | `src/ui/_dialogs/_diff.py`:25 | type alias | 私有 | 仅本文件 | `list[tuple[str, str]]` |
| 8 | MSG | `_BLANK_MARK` | `src/ui/_dialogs/_diff.py`:28 | const(str) | 私有 | 仅本文件 | 折叠占位行标记串 |
| 9 | TOOL | `_MIN_OMITTED` | `src/ui/_dialogs/_diff.py`:31 | const(int) | 私有 | 仅本文件 | 折叠阈值；与 `SETTINGS_DIALOG.file_resolve_context` 分工（上下文行数走主题） |
| 10 | TOOL | `to_lines` | `src/ui/_dialogs/_diff.py`:34 | def | 公开 | 4 点（块内） | 正文→行表；`_resolve` 两侧、`_change` 两侧 |
| 11 | TOOL | `_char_diff` | `src/ui/_dialogs/_diff.py`:44 | def | 私有 | 仅本文件 | 行内字符级差异标注 |
| 12 | TOOL | `split_diff` | `src/ui/_dialogs/_diff.py`:64 | def | 公开 | 1 点（块内） | `_diff_rows` 薄包装（候选 C06） |
| 13 | TOOL | `split_diff_aligned` | `src/ui/_dialogs/_diff.py`:73 | def | 公开 | 1 点（块内） | `_diff_rows` 薄包装，pad/context/skip 不同（候选 C06） |
| 14 | TOOL | `_diff_rows` | `src/ui/_dialogs/_diff.py`:87 | def | 私有 | 仅本文件 | 两栏对齐分段的共同实现 |
| 15 | TOOL | `_emit_equal` | `src/ui/_dialogs/_diff.py`:107 | def | 私有 | 仅本文件 | 相同段发射 |
| 16 | TOOL | `_emit_fold` | `src/ui/_dialogs/_diff.py`:127 | def | 私有 | 仅本文件 | 折叠省略段发射 |
| 17 | TOOL | `_same_rows` | `src/ui/_dialogs/_diff.py`:144 | def | 私有 | 仅本文件 | 同段行构造；与 `_blanks` 同形不同义（D4） |
| 18 | TOOL | `_emit_change` | `src/ui/_dialogs/_diff.py`:149 | def | 私有 | 仅本文件 | 变更段发射，含行内差异 |
| 19 | TOOL | `_blanks` | `src/ui/_dialogs/_diff.py`:186 | def | 私有 | 仅本文件 | 空白占位行构造；与 `_same_rows` 同形不同义（D4） |
| 20 | TOOL | `diff_html` | `src/ui/_dialogs/_diff.py`:191 | def | 公开 | 1 点（块内） | 行表→HTML |
| 21 | TOOL | `_line_html` | `src/ui/_dialogs/_diff.py`:197 | def | 私有 | 仅本文件 | 单行→HTML |
| 22 | TOOL | `_span_html` | `src/ui/_dialogs/_diff.py`:203 | def | 私有 | 仅本文件 | 字符段→HTML |
| 23 | UI | `make_diff_cell` | `src/ui/_dialogs/_diff.py`:208 | def | 公开 | 2 点（块内） | 差异只读单元格（候选 C05） |
| 24 | UI | `make_long_diff_cell` | `src/ui/_dialogs/_diff.py`:221 | def | 公开 | 1 点（块内） | 长差异只读单元格，隐藏纵滚（候选 C05） |
| 25 | UI | `FileConfigDialog` | `src/ui/_dialogs/_file/_base.py`:19 | class | 公开 | 4 点（块内继承） | 四个文件窗的共用基类：标题 + QSS + 源视图 + 配置项 + 关窗策略 |

| 26 | UI | `FileEditorDialog` | `src/ui/_dialogs/_file/_edit.py`:20 | class | 公开 | 1 点（块内） | 编辑窗；`edit` 静态工厂（候选 C04/C10） |
| 27 | UI | `FilePreviewDialog` | `src/ui/_dialogs/_file/_panel.py`:18 | class | 公开 | 1 点（块内） | 只读预览窗 |
| 28 | UI | `FileResolveDialog` | `src/ui/_dialogs/_file/_resolve.py`:32 | class | 公开 | 4 点（块内 3 + 块外 1） | 未改动/冲突拍板窗；块外唯一消费点为 `_file_reviews.py`:98 |
| 29 | UI | `FileSyncDialog` | `src/ui/_dialogs/_file/_sync.py`:23 | class | 公开 | 1 点（块外 `_file_reviews.py`:110） | 模板对账提示窗；`notify_update` 静态入口（候选 C10） |
| 30 | UI | `ConfigFileRow` | `src/ui/_dialogs/_file_row.py`:22 | class | 公开 | 1 点（块内 `_chrome.py`:215） | 文件类型配置行 |
| 31 | UI | `LinkDialog` | `src/ui/_dialogs/_link.py`:19 | class | 公开 | 1 点（块外 `_link_watcher.py`:93） | 断连倒计时窗 |
| 32 | UI | `_MIN_SCROLL_HEIGHT` | `src/ui/_dialogs/_notice.py`:24 | const(int) | 私有 | 仅本文件 | 正文区滚动最小高 |
| 33 | UI | `_BREAK_AFTER` | `src/ui/_dialogs/_notice.py`:27 | const(frozenset) | 私有 | 仅本文件 | 优先折行的分隔符集 `/ \- _ . : ? & =` |
| 34 | UI | `_BREAK_EVERY` | `src/ui/_dialogs/_notice.py`:30 | const(int) | 私有 | 仅本文件 | 无分隔符超长串每 24 字符插一个零宽空格 |
| 35 | UI | `NoticeDialog` | `src/ui/_dialogs/_notice.py`:33 | class | 公开 | 18 点（块内 11 + 块外 7） | 通用提示/确认窗；`notify`/`require` 双入口（候选 C07/C10）；块内被 7 文件引用，本块枢纽 |
| 36 | TOOL | `_wrappable` | `src/ui/_dialogs/_notice.py`:161 | def | 私有 | 仅本文件 | 文本按宽预折行判定 |
| 37 | MSG | `_NO_ROW` | `src/ui/_dialogs/_release_notes.py`:24 | const(str) | 私有 | 仅本文件 | 无发布说明时的占位句 |
| 38 | UI | `ReleaseNotesDialog` | `src/ui/_dialogs/_release_notes.py`:27 | class | 公开 | 1 点（块外 `_release_notes.py`:92） | 发布说明分栏窗；`show_release_notes` 静态入口（候选 C10） |
| 39 | UI | `_window` | `src/ui/_dialogs/_restart.py`:17 | const(单例) | 私有 | 仅本文件 | 热重启等待窗唯一实例 |
| 40 | UI | `show_restart_wait` | `src/ui/_dialogs/_restart.py`:20 | def | 公开 | 1 点（块外） | 建/复用等待窗 |
| 41 | UI | `finish_restart_wait` | `src/ui/_dialogs/_restart.py`:33 | def | 公开 | 2 点（块外） | 正常收尾 |
| 42 | UI | `close_restart_wait` | `src/ui/_dialogs/_restart.py`:44 | def | 公开 | 2 点（块外） | 异常/退出收尾 |
| 43 | TOOL | `_give_back` | `src/ui/_dialogs/_restart.py`:53 | def | 私有 | 仅本文件 | 交还单例引用 |
| 44 | UI | `_ERROR_FONT` | `src/ui/_dialogs/_settings/__init__.py`:53 | const(QFont) | 私有 | 仅本文件 | 校验错提示字体，族名/字号取自 `SETTINGS_DIALOG.error_font_family/error_font_size` |
| 45 | LOG | `_logger` | `src/ui/_dialogs/_settings/__init__.py`:54 | const(Logger) | 私有 | 仅本文件（1 处日志调用 `:266`） | `get_logger` 创建点已计 LOG 调用账 |
| 46 | TOOL | `_sections_with_errors` | `src/ui/_dialogs/_settings/__init__.py`:57 | def | 私有 | 仅本文件 | 取出错分节签名 |
| 47 | TYPE | `ConfigMode` | `src/ui/_dialogs/_settings/__init__.py`:66 | class(enum, 3 成员) | 公开 | 5 点（块外） | SETUP/EDIT/READONLY 三态 |
| 48 | UI | `SettingsDialog` | `src/ui/_dialogs/_settings/__init__.py`:73 | class | 公开 | 3 点（块外） | 配置面板窗；`switch_to_setup`/`switch_to_edit` 镜像（候选 C08） |
| 49 | UI | `ChangeConfirmDialog` | `src/ui/_dialogs/_settings/_change.py`:25 | class | 公开 | 2 点（块外） | 变更二次确认；`confirm` 静态入口（候选 C10）；`_make_buttons` 与 `_sync` 近重（候选 C03） |
| 50 | MSG | `_DIRTY_MARK` | `src/ui/_dialogs/_settings/_chrome.py`:40 | const(str) | 私有 | 仅本文件 | 未保存标记 `✏️` |
| 51 | MSG | `_WARNING_MARK` | `src/ui/_dialogs/_settings/_chrome.py`:41 | const(str) | 私有 | 仅本文件 | 告警标记 `⚠`（与 `utils/logger/_formatter.py`:19 `_MARK_WARN` 码点相近不同，D4 说明） |
| 52 | UI | `ChromeBuilder` | `src/ui/_dialogs/_settings/_chrome.py`:44 | class | 公开 | 1 点（块内 `_settings/__init__.py`:113） | 面板骨架建造器 |
| 53 | TOOL | `_BLANK_BY_TYPE` | `src/ui/_dialogs/_settings/_field.py`:35 | const(dict) | 私有 | 仅本文件 | 按类型取空白值 |
| 54 | UI | `refresh_label` | `src/ui/_dialogs/_settings/_field.py`:41 | def | 公开 | 1 点（块内 `_settings/__init__.py`:205） | 刷新字段标签与脏标记 |
| 55 | UI | `FieldBuilder` | `src/ui/_dialogs/_settings/_field.py`:55 | class | 公开 | 1 点（块内 `_settings/__init__.py`:111） | 字段行建造器 |
| 56 | TYPE | `Input` | `src/ui/_dialogs/_settings/_inputs.py`:19 | class(Protocol) | 公开 | 0（跨文件仅注解 `_field.py`:187、`_reset.py`:36） | 输入控件协议 |
| 57 | TYPE | `Inputs` | `src/ui/_dialogs/_settings/_inputs.py`:41 | type alias | 公开 | 0（跨文件仅注解 `_field.py`:63、`_reset.py`:26） | `dict[ConfigPath, Input]` 别名 |
| 58 | UI | `_TextInput` | `src/ui/_dialogs/_settings/_inputs.py`:44 | class | 私有 | 仅本文件 | 文本输入实现（本文件由 `make_input` 与 `Inputs` 注册） |
| 59 | UI | `ComboInput` | `src/ui/_dialogs/_settings/_inputs.py`:92 | class | 公开 | 1 点（块内 `_chrome.py`:242`isinstance`） | 下拉输入实现 |
| 60 | UI | `make_input` | `src/ui/_dialogs/_settings/_inputs.py`:127 | def | 公开 | 1 点（块内 `_field.py`:86） | 按字段类型造输入控件 |
| 61 | UI | `_ConfigListWidget` | `src/ui/_dialogs/_settings/_list_widget.py`:31 | class | 私有 | 仅本文件 | 列表控件本体 |
| 62 | UI | `_ConfigListDialog` | `src/ui/_dialogs/_settings/_list_widget.py`:115 | class | 私有 | 仅本文件 | 列表编辑窗；`edit` 静态入口（候选 C04/C10） |
| 63 | UI | `ConfigListRow` | `src/ui/_dialogs/_settings/_list_widget.py`:165 | class | 公开 | 1 点（块内 `_inputs.py`:131） | 列表配置行 |
| 64 | UI | `ResetRegistry` | `src/ui/_dialogs/_settings/_reset.py`:18 | class | 公开 | 1 点（块内 `_field.py`:67） | 恢复默认登记表 |
| 65 | BTN | `SourceButtons` | `src/ui/_dialogs/_settings/_source_button.py`:17 | class | 公开 | 1 点（块内 `_settings/__init__.py`:112） | 源操作按钮簇（本块唯一按钮定义） |
| 66 | UI | `ShutdownDialog` | `src/ui/_dialogs/_shutdown.py`:17 | class | 公开 | 1 点（块外 `_shutdown.py`:82） | 退出确认窗；与 `NoticeDialog` 同用途不同实现（候选 C09） |
| 67 | LOG | `_logger` | `src/ui/_dialogs/_table.py`:21 | const(Logger) | 私有 | 仅本文件（1 处日志调用 `:45`） | `get_logger` 创建点已计 LOG 调用账 |
| 68 | UI | `_CLOCK_MS` | `src/ui/_dialogs/_table.py`:23 | const(int) | 私有 | 仅本文件 | 计时刷新间隔 |
| 69 | UI | `_HEIGHT_SCREEN_RATIO` | `src/ui/_dialogs/_table.py`:24 | const(float) | 私有 | 仅本文件 | 表高占屏比 |
| 70 | TOOL | `_state_map` | `src/ui/_dialogs/_table.py`:27 | def | 私有 | 仅本文件 | 状态→显示态映射 |
| 71 | TOOL | `_row_detail` | `src/ui/_dialogs/_table.py`:38 | def | 私有 | 仅本文件 | 行详情文本 |
| 72 | TOOL | `_detail_html` | `src/ui/_dialogs/_table.py`:49 | def | 私有 | 仅本文件 | 行详情 HTML 包装 |
| 73 | UI | `RowTable` | `src/ui/_dialogs/_table.py`:54 | class | 公开 | 1 点（块内 `_check.py`:108） | 检查/诊断共用表格 |
| 74 | UI | `WaitDialog` | `src/ui/_dialogs/_wait.py`:23 | class | 公开 | 2 点（块内 1 + 块外 1） | 忙碌等待窗；`_advance` 与 `_check` 同体（候选 C01） |

定义账口径补充：

- 74 条按类别：UI 41、TOOL 21、TYPE 5、MSG 4、LOG 2、BTN 1；EX/CFG/PATH/PLUGIN/MIGRATE/TASK/OTHER 均为 0。
- 「跨文件消费」列是块内其它文件点 + 块外点之和；有跨文件消费的定义 35 条，单文件闭环 39 条（多为私有助手与私有常量）。
- 类内方法与 `Signal` 属性不单列；枚举成员数写在类型列。`CheckDialog`、`Input`、`Inputs` 的跨文件消费只有类型注解，按口径不计点，也不判孤儿（同文件/协议另有用途）。

## 三、调用账

计数口径：一个引用表达式记一点（`X.member(...)` 记在 `X` 名下一点；同一行两处 `X.a`、`X.b` 记两点）。排除 `import` 行、位置/返回/变量注解、标准库与 `PySide6`。形态在括号内标：调用 / 实例化 / 引用 / 继承 / 日志。分三段：3.1 块外→本块（回流，55 点）、3.2 本块发出（465 点，含块内互引 41 点）、3.3 口径取舍。

### 3.1 块外回流 — 55 点 / 16 个对象

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| TYPE | `Round`（9） | `src/ui/_windows/_controllers/_verify.py`:55（按轮引用）、`:94`；`src/ui/_windows/_controllers/_diagnose.py`:119、142、166；`src/ui/_windows/_controllers/_source_probe.py`:125、144、182、217（均为轮次常量引用/比较） |
| TYPE | `ConfigMode`（5） | `src/ui/_windows/_controllers/_settings.py`:45（引用）、136（引用）、151（引用）、152（引用）、160（引用） |
| UI | `current_check_window`（15） | `src/ui/_windows/_controllers/_verify.py`:54、66、88、155、180、195；`_diagnose.py`:109、141、165；`_source_probe.py`:108、143、181、216；`_settings.py`:81；`src/ui/_windows/_link_watcher.py`:88（均为调用，查当前检查窗） |
| UI | `NoticeDialog`（7） | `src/ui/_windows/_main_window.py`:205（调用，`notify`）；`_controllers/_verify.py`:69（调用）；`_controllers/_save.py`:69、83（调用）；`_controllers/_settings.py`:127（调用）；`_controllers/_release_notes.py`:85、91（调用） |
| UI | `open_check_window`（3） | `src/ui/_windows/_controllers/_verify.py`:93（调用）；`_diagnose.py`:118（调用）；`_source_probe.py`:124（调用） |
| UI | `SettingsDialog`（3） | `src/ui/_windows/_controllers/_settings.py`:184（实例化）；`_controllers/_shutdown.py`:74（实例化）；`src/ui/_windows/_link_watcher.py`:86（实例化） |
| UI | `ChangeConfirmDialog`（2） | `src/ui/_windows/_controllers/_save.py`:92（调用，`confirm`）、143（调用） |
| UI | `close_restart_wait`（2） | `src/ui/_windows/_controllers/_settings.py`:75（调用）、129（调用） |
| UI | `finish_restart_wait`（2） | `src/ui/_windows/_controllers/_settings.py`:92（调用）、126（调用） |
| UI | `FileResolveDialog`（1） | `src/ui/_windows/_file_reviews.py`:98（调用，`resolve`） |
| UI | `FileSyncDialog`（1） | `src/ui/_windows/_file_reviews.py`:110（调用，`notify_update`） |
| UI | `LinkDialog`（1） | `src/ui/_windows/_link_watcher.py`:93（实例化） |
| UI | `ReleaseNotesDialog`（1） | `src/ui/_windows/_controllers/_release_notes.py`:92（调用，`show_release_notes`） |
| UI | `ShutdownDialog`（1） | `src/ui/_windows/_controllers/_shutdown.py`:82（实例化） |
| UI | `WaitDialog`（1） | `src/ui/_windows/_controllers/_release_notes.py`:73（实例化） |
| UI | `show_restart_wait`（1） | `src/ui/_windows/_controllers/_settings.py`:73（调用） |

回流特征：全部消费点集中在 `src/ui/_windows`（11 文件），无 `services/bot/sdk/devtools` 消费；`CheckDialog`、`Input`、`Inputs` 只有注解引用，按口径不计点（见 §5 观察）。

### 3.2 本块发出 — 465 点 / 86 个对象

按对象分组，每个使用点都在。作用域「块内」指本包另一文件，与 3.1 的块外回流区分；块内互引 41 点只在本表记一次。

| 类别 | 作用域 | 被用对象（点） | 使用点 |
| :--- | :--- | :--- | :--- |
| CFG | 块外 | `utils.config.changed_sections`（1） | src/ui/_dialogs/_settings/__init__.py:170 |
| CFG | 块外 | `utils.config.changed_sources`（1） | src/ui/_dialogs/_settings/__init__.py:169 |
| CFG | 块外 | `utils.config.current_plan`（2） | src/ui/_dialogs/_settings/__init__.py:280；src/ui/_dialogs/_settings/_chrome.py:211 |
| CFG | 块外 | `utils.config.group_tabs_by_source`（2） | src/ui/_dialogs/_settings/__init__.py:100；src/ui/_dialogs/_settings/_chrome.py:133 |
| CFG | 块外 | `utils.config.is_filled`（4） | src/ui/_dialogs/_settings/_field.py:127, 158, 160, 200 |
| CFG | 块外 | `utils.config.merge_source_config`（1） | src/ui/_dialogs/_settings/__init__.py:180 |
| CFG | 块外 | `utils.config.source_values`（1） | src/ui/_dialogs/_settings/__init__.py:286 |
| CFG | 块外 | `utils.config_state.config_view`（2） | src/ui/_dialogs/_file/_sync.py:70；src/ui/_dialogs/_settings/_chrome.py:216 |
| LOG | 块外 | `utils.logger.get_logger`（2） | src/ui/_dialogs/_settings/__init__.py:54；src/ui/_dialogs/_table.py:21 |
| MSG | 块外 | `skin.messages.ConfigMessage`（4） | src/ui/_dialogs/_settings/_list_widget.py:72, 75, 135, 219 |
| MSG | 块外 | `skin.messages.DialogMessage`（1） | src/ui/_dialogs/_settings/__init__.py:267 |
| MSG | 块外 | `skin.messages.EngineMessage`（1） | src/ui/_dialogs/_restart.py:28 |
| TASK | 块外 | `_lifecycle.Ticker`（3） | src/ui/_dialogs/_check.py:118；src/ui/_dialogs/_table.py:80；src/ui/_dialogs/_wait.py:69 |
| TOOL | 块外 | `finshin_sdk.contracts.covers_hit`（1） | src/ui/_dialogs/_settings/__init__.py:294 |
| TOOL | 块外 | `finshin_sdk.inject_owner`（1） | src/ui/_dialogs/_file_row.py:91 |
| TOOL | 块外 | `system.profile_env.get_profile`（1） | src/ui/_dialogs/_settings/__init__.py:288 |
| TOOL | 块外 | `system.profile_env.read_token`（1） | src/ui/_dialogs/_settings/__init__.py:288 |
| TOOL | 块外 | `system.shell.open_directory`（1） | src/ui/_dialogs/_file_row.py:139 |
| TOOL | 块外 | `utils.check.display_note`（1） | src/ui/_dialogs/_table.py:43 |
| TOOL | 块外 | `utils.network.detect_system_proxy`（1） | src/ui/_dialogs/_settings/__init__.py:289 |
| TOOL | 块外 | `utils.network.is_conclusion`（1） | src/ui/_dialogs/_check.py:243 |
| TYPE | 块外 | `finshin_sdk.contracts.ProbeContext`（1） | src/ui/_dialogs/_settings/__init__.py:285 |
| TYPE | 块外 | `finshin_sdk.domain.config.ConfigPath`（1） | src/ui/_dialogs/_settings/_inputs.py:41 |
| TYPE | 块外 | `finshin_sdk.domain.ids.SourceCode`（1） | src/ui/_dialogs/_settings/__init__.py:287 |
| TYPE | 块外 | `utils.network.CHECKING`（6） | src/ui/_dialogs/_table.py:31, 92, 108, 114, 132, 149 |
| TYPE | 块外 | `utils.network.FrameKey`（4） | src/ui/_dialogs/_check.py:240, 241；src/ui/_dialogs/_table.py:104, 105 |
| TYPE | 块外 | `utils.network.RowStatus`（6） | src/ui/_dialogs/_check.py:244；src/ui/_dialogs/_table.py:30, 32, 33, 34, 108 |
| UI | 块外 | `_bridge.gui_bridge`（3） | src/ui/_dialogs/_file/_base.py:45；src/ui/_dialogs/_file/_sync.py:85；src/ui/_dialogs/_settings/__init__.py:144 |
| UI | 块外 | `_primitives.BaseDialog`（10） | src/ui/_dialogs/_check.py:66；src/ui/_dialogs/_file/_base.py:19；src/ui/_dialogs/_link.py:19；src/ui/_dialogs/_notice.py:33；src/ui/_dialogs/_release_notes.py:27；src/ui/_dialogs/_settings/__init__.py:73；src/ui/_dialogs/_settings/_change.py:25；src/ui/_dialogs/_settings/_list_widget.py:115；src/ui/_dialogs/_shutdown.py:17；src/ui/_dialogs/_wait.py:23 |
| UI | 块外 | `_primitives.ButtonBar`（3） | src/ui/_dialogs/_file/_edit.py:59；src/ui/_dialogs/_file_row.py:43；src/ui/_dialogs/_settings/_chrome.py:299 |
| UI | 块外 | `_primitives.ButtonSpec`（10） | src/ui/_dialogs/_file/_edit.py:61, 74, 79；src/ui/_dialogs/_file_row.py:45, 51, 57；src/ui/_dialogs/_settings/_chrome.py:274, 279, 287, 292 |
| UI | 块外 | `_primitives.ClosePolicy`（15） | src/ui/_dialogs/_check.py:79, 153, 262, 282；src/ui/_dialogs/_file/_base.py:30；src/ui/_dialogs/_file/_resolve.py:61；src/ui/_dialogs/_notice.py:55；src/ui/_dialogs/_settings/__init__.py:91, 234, 244；src/ui/_dialogs/_wait.py:32, 94, 105 |
| UI | 块外 | `_primitives.PaneEntry`（1） | src/ui/_dialogs/_release_notes.py:43 |
| UI | 块外 | `_primitives.ReleasePanes`（1） | src/ui/_dialogs/_release_notes.py:44 |
| UI | 块外 | `_primitives.ThemedList`（1） | src/ui/_dialogs/_settings/_list_widget.py:45 |
| UI | 块外 | `_primitives.bring_front`（1） | src/ui/_dialogs/_check.py:174 |
| UI | 块外 | `_primitives.clear_layout`（1） | src/ui/_dialogs/_settings/_chrome.py:117 |
| UI | 块外 | `_primitives.make_button`（24） | src/ui/_dialogs/_check.py:111；src/ui/_dialogs/_file/_panel.py:53；src/ui/_dialogs/_file/_resolve.py:119, 134, 138, 241, 243；src/ui/_dialogs/_file/_sync.py:91, 93；src/ui/_dialogs/_link.py:62；src/ui/_dialogs/_notice.py:73；src/ui/_dialogs/_release_notes.py:46；src/ui/_dialogs/_settings/_change.py:112, 114；src/ui/_dialogs/_settings/_list_widget.py:71, 74, 140, 142, 185；src/ui/_dialogs/_settings/_reset.py:45；src/ui/_dialogs/_settings/_source_button.py:30；src/ui/_dialogs/_shutdown.py:44, 47；src/ui/_dialogs/_wait.py:56 |
| UI | 块外 | `_primitives.make_combo`（1） | src/ui/_dialogs/_settings/_inputs.py:96 |
| UI | 块外 | `_primitives.make_scroller`（2） | src/ui/_dialogs/_notice.py:124；src/ui/_dialogs/_settings/_chrome.py:223 |
| UI | 块外 | `_primitives.set_margins`（18） | src/ui/_dialogs/_check.py:96；src/ui/_dialogs/_file/_edit.py:42；src/ui/_dialogs/_file/_panel.py:38；src/ui/_dialogs/_file/_resolve.py:80；src/ui/_dialogs/_file/_sync.py:44；src/ui/_dialogs/_file_row.py:36；src/ui/_dialogs/_link.py:39；src/ui/_dialogs/_notice.py:61；src/ui/_dialogs/_release_notes.py:40；src/ui/_dialogs/_settings/_field.py:79, 198；src/ui/_dialogs/_settings/_list_widget.py:43, 68, 129, 183；src/ui/_dialogs/_settings/_reset.py:42；src/ui/_dialogs/_shutdown.py:34；src/ui/_dialogs/_wait.py:42 |
| UI | 块外 | `skin.qss.build_change_dialog_qss`（2） | src/ui/_dialogs/_file/_resolve.py:57；src/ui/_dialogs/_settings/_change.py:39 |
| UI | 块外 | `skin.qss.build_check_dialog_qss`（1） | src/ui/_dialogs/_check.py:91 |
| UI | 块外 | `skin.qss.build_error_label_qss`（2） | src/ui/_dialogs/_settings/__init__.py:117；src/ui/_dialogs/_settings/_field.py:48 |
| UI | 块外 | `skin.qss.build_link_dialog_qss`（1） | src/ui/_dialogs/_link.py:34 |
| UI | 块外 | `skin.qss.build_notice_dialog_qss`（2） | src/ui/_dialogs/_file/_sync.py:36；src/ui/_dialogs/_notice.py:58 |
| UI | 块外 | `skin.qss.build_release_notes_dialog_qss`（1） | src/ui/_dialogs/_release_notes.py:37 |
| UI | 块外 | `skin.qss.build_settings_dialog_qss`（4） | src/ui/_dialogs/_file/_edit.py:34；src/ui/_dialogs/_file/_panel.py:31；src/ui/_dialogs/_settings/__init__.py:109；src/ui/_dialogs/_settings/_list_widget.py:126 |
| UI | 块外 | `skin.qss.build_settings_list_qss`（1） | src/ui/_dialogs/_settings/_list_widget.py:36 |
| UI | 块外 | `skin.qss.build_shutdown_dialog_qss`（1） | src/ui/_dialogs/_shutdown.py:31 |
| UI | 块外 | `skin.qss.build_wait_dialog_qss`（1） | src/ui/_dialogs/_wait.py:39 |
| UI | 块外 | `skin.theme.ButtonSize`（6） | src/ui/_dialogs/_file_row.py:48, 54, 60；src/ui/_dialogs/_settings/_list_widget.py:72, 75；src/ui/_dialogs/_settings/_source_button.py:33 |
| UI | 块外 | `skin.theme.ButtonStyle`（34） | src/ui/_dialogs/_check.py:111；src/ui/_dialogs/_file/_edit.py:63, 76, 81；src/ui/_dialogs/_file/_panel.py:54；src/ui/_dialogs/_file/_resolve.py:120, 135, 140, 241, 244；src/ui/_dialogs/_file/_sync.py:91, 94；src/ui/_dialogs/_file_row.py:47, 53, 59；src/ui/_dialogs/_link.py:62；src/ui/_dialogs/_notice.py:75；src/ui/_dialogs/_release_notes.py:47；src/ui/_dialogs/_settings/_change.py:112, 114；src/ui/_dialogs/_settings/_chrome.py:276, 281, 289, 294；src/ui/_dialogs/_settings/_list_widget.py:72, 75, 140, 143, 185；src/ui/_dialogs/_settings/_reset.py:45；src/ui/_dialogs/_settings/_source_button.py:32；src/ui/_dialogs/_shutdown.py:44, 48；src/ui/_dialogs/_wait.py:58 |
| UI | 块外 | `skin.theme.CHANGE_DIALOG`（21） | src/ui/_dialogs/_diff.py:18, 19, 20, 21；src/ui/_dialogs/_file/_resolve.py:159, 178；src/ui/_dialogs/_settings/_change.py:33, 34, 35, 36, 40, 77, 80, 91, 92, 101, 102, 104 |
| UI | 块外 | `skin.theme.CHECK_DIALOG`（24） | src/ui/_dialogs/_check.py:78, 90, 94, 96, 99, 108, 111, 118, 159, 184, 185, 186, 187, 191, 192, 193, 194, 197, 198, 199, 200, 266, 269 |
| UI | 块外 | `skin.theme.GLOBAL`（2） | src/ui/_dialogs/_settings/_chrome.py:299；src/ui/_dialogs/_wait.py:45 |
| UI | 块外 | `skin.theme.LINK_DIALOG`（13） | src/ui/_dialogs/_link.py:33, 39, 40, 44, 49, 54, 62, 70, 71, 75, 76, 94 |
| UI | 块外 | `skin.theme.LIST_DIALOG`（1） | src/ui/_dialogs/_settings/_list_widget.py:49 |
| UI | 块外 | `skin.theme.NOTICE_DIALOG`（26） | src/ui/_dialogs/_file/_sync.py:35, 44, 45, 47, 48, 57, 58, 75, 91, 94；src/ui/_dialogs/_file_row.py:150；src/ui/_dialogs/_notice.py:54, 61, 62, 64, 68, 74, 81, 82, 83, 122, 128 |
| UI | 块外 | `skin.theme.ObjectName`（14） | src/ui/_dialogs/_check.py:101；src/ui/_dialogs/_diff.py:214, 228；src/ui/_dialogs/_file/_edit.py:46；src/ui/_dialogs/_file/_panel.py:42；src/ui/_dialogs/_link.py:44, 49, 54；src/ui/_dialogs/_settings/_change.py:78；src/ui/_dialogs/_settings/_chrome.py:130, 207；src/ui/_dialogs/_settings/_list_widget.py:46；src/ui/_dialogs/_table.py:76；src/ui/_dialogs/_wait.py:47 |
| UI | 块外 | `skin.theme.RELEASE_NOTES_DIALOG`（6） | src/ui/_dialogs/_release_notes.py:36, 40, 41, 47, 53 |
| UI | 块外 | `skin.theme.SETTINGS_DIALOG`（95） | src/ui/_dialogs/_file/_edit.py:33, 42, 43, 48, 49, 54, 62, 75, 80, 110, 117, 118；src/ui/_dialogs/_file/_panel.py:30, 38, 39, 45, 46, 54；src/ui/_dialogs/_file/_resolve.py:56, 65, 66, 80, 81, 108, 117, 120, 133, 135, 139, 157, 169, 173, 183, 185, 237, 241, 244, 264；src/ui/_dialogs/_file/_sync.py:83；src/ui/_dialogs/_file_row.py:36, 37, 46, 52, 58, 66, 105, 110, 111, 124, 134, 142, 147, 158, 165, 170, 171；src/ui/_dialogs/_settings/__init__.py:53, 94, 125, 227；src/ui/_dialogs/_settings/_change.py:63；src/ui/_dialogs/_settings/_chrome.py:102, 104, 131, 151, 199, 209, 275, 280, 288, 293；src/ui/_dialogs/_settings/_field.py:78, 79, 198, 199；src/ui/_dialogs/_settings/_list_widget.py:43, 44, 68, 69, 129, 130, 140, 143, 183, 184；src/ui/_dialogs/_settings/_reset.py:42, 43, 45, 46；src/ui/_dialogs/_settings/_source_button.py:31 |
| UI | 块外 | `skin.theme.SHUTDOWN_DIALOG`（10） | src/ui/_dialogs/_shutdown.py:21, 23, 29, 34, 35, 39, 44, 48 |
| UI | 块外 | `skin.theme.WAIT_DIALOG`（13） | src/ui/_dialogs/_wait.py:31, 38, 40, 42, 57, 69, 88, 92, 93 |
| UI | 块内 | `ChromeBuilder`（1） | src/ui/_dialogs/_settings/__init__.py: 113 |
| UI | 块内 | `ComboInput`（1） | src/ui/_dialogs/_settings/_chrome.py: 242 |
| UI | 块内 | `ConfigFileRow`（1） | src/ui/_dialogs/_settings/_chrome.py: 215 |
| UI | 块内 | `ConfigListRow`（1） | src/ui/_dialogs/_settings/_inputs.py: 131 |
| UI | 块内 | `FieldBuilder`（1） | src/ui/_dialogs/_settings/__init__.py: 111 |
| UI | 块内 | `FileConfigDialog`（4） | src/ui/_dialogs/_file/_edit.py: 20；src/ui/_dialogs/_file/_panel.py: 18；src/ui/_dialogs/_file/_resolve.py: 32；src/ui/_dialogs/_file/_sync.py: 23 |
| UI | 块内 | `FileEditorDialog`（1） | src/ui/_dialogs/_file_row.py: 99 |
| UI | 块内 | `FilePreviewDialog`（1） | src/ui/_dialogs/_file_row.py: 92 |
| UI | 块内 | `FileResolveDialog`（3） | src/ui/_dialogs/_file/_edit.py: 114；src/ui/_dialogs/_file_row.py: 107, 167 |
| UI | 块内 | `NoticeDialog`（11） | src/ui/_dialogs/_file/_edit.py: 110；src/ui/_dialogs/_file/_resolve.py: 108；src/ui/_dialogs/_file/_sync.py: 74；src/ui/_dialogs/_file_row.py: 105, 123, 133, 141, 146, 157, 165；src/ui/_dialogs/_settings/__init__.py: 267 |
| UI | 块内 | `ResetRegistry`（1） | src/ui/_dialogs/_settings/_field.py: 67 |
| UI | 块内 | `RowTable`（1） | src/ui/_dialogs/_check.py: 108 |
| UI | 块内 | `SourceButtons`（1） | src/ui/_dialogs/_settings/__init__.py: 112 |
| UI | 块内 | `WaitDialog`（1） | src/ui/_dialogs/_restart.py: 28 |
| TOOL | 块内 | `diff_html`（1） | src/ui/_dialogs/_file/_resolve.py: 180 |
| TOOL | 块内 | `make_diff_cell`（2） | src/ui/_dialogs/_settings/_change.py: 98, 99 |
| UI | 块内 | `make_input`（1） | src/ui/_dialogs/_settings/_field.py: 86 |
| TOOL | 块内 | `make_long_diff_cell`（1） | src/ui/_dialogs/_file/_resolve.py: 159 |
| UI | 块内 | `refresh_label`（1） | src/ui/_dialogs/_settings/__init__.py: 205 |
| TOOL | 块内 | `split_diff`（1） | src/ui/_dialogs/_settings/_change.py: 94 |
| TOOL | 块内 | `split_diff_aligned`（1） | src/ui/_dialogs/_file/_resolve.py: 170 |
| TOOL | 块内 | `to_lines`（4） | src/ui/_dialogs/_file/_resolve.py: 171, 172；src/ui/_dialogs/_settings/_change.py: 94（同行两处：旧/新正文各一） |

块内互引按定义名归并（同一窗由包入口与子模块两路导入时合一行），共 22 个对象、41 点；与块外 64 对象、424 点合计 465 点 / 86 个对象。

### 3.3 口径取舍

- 3.2 的 465 点 = 块外对象 424 点（64 对象）+ 块内互引 41 点（22 对象）。块内互引只在 3.2 记一次，3.1 不再重计。
- 两处 `_logger.debug`（`src/ui/_dialogs/_settings/__init__.py`:266、`src/ui/_dialogs/_table.py`:45）是同文件日志对象调用，按「同文件私有助手调用不算」未入账；两个 `get_logger` 创建点已计入 LOG（2 点），另有观察项说明两者口径冲突。
- 文案与按钮字段多数经主题令牌转发，例如 `src/skin/theme/_settings.py`:80 的 `file_read_fail = DialogMessage.SETUP_FILE_READ_FAIL`，调用点落在 `SETTINGS_DIALOG.file_read_fail`。按「定义对象归类」它们记在 UI 行；另按字段语义单算：文案/按钮字段引用点 131 个（按钮 52 / 文案 79），两套数不混用，第六节分开列。
- 主题令牌按字段逐条计：`SETTINGS_DIALOG.foo` 与 `SETTINGS_DIALOG.bar` 同行出现记 2 点。
- 类型注解一律不计（如 `_chrome.py`:55 的 `fields: FieldBuilder`、`_restart.py`:17 的 `_window: WaitDialog | None`、`_field.py`:187 的 `item: Input`），故 `FieldBuilder`、`WaitDialog`、`Input` 的块内点数都只算真正使用点。
- 继承（`class FileEditorDialog(FileConfigDialog)`）按「类实例化/使用」计入；`import` 行不计。

## 四、重复候选

先做「去 docstring、去局部名与形参名、去注释」的规范化同体比对，再人工看近似与同用途。候选 10 条：D0 1、D1 5、D2 4；D3 单列 0 条，D4 单列说明 4 条（不占候选号）。

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C01 | 帧推进 | `_check.py`:130 `CheckDialog._advance` | `_wait.py`:72 `WaitDialog._advance` | 规范化后 100% 同体，逐字为 `self._idx = (self._idx + 1) % len(self._frames)` + `self._spinner.setText(self._frames[self._idx])`；两窗同为 QLabel 帧轮播，`_frames`/`_spinner`/`_idx` 三字段同名同义 | D0 | `src/ui/_primitives`（抽帧推进助手，或 `_lifecycle.Ticker` 旁），两窗调同一实现 | 高 |
| C02 | 收窗 | `_check.py`:279 `CheckDialog._cancel` | `_wait.py`:103 `WaitDialog._cancel` | 都是 `set_close_policy(ClosePolicy.FREE)` 后 `reject()`；A 多一行 `_running = False` 收束本轮。序列相似度 0.89，差异是运行态字段的有无 | D1 | `_primitives` 的 `BaseDialog.cancel_and_close()`（带可选运行态回调） | 中 |
| C03 | 按钮行 | `_file/_sync.py`:87 `FileSyncDialog._make_buttons` | `_settings/_change.py`:108 `ChangeConfirmDialog._make_buttons` | 同为「HBox + addStretch + OUTLINE 拒绝钮 + PRIMARY 接受钮」；相似度 0.94，仅文案来源与变量名不同；A 的 PRIMARY 带 `default=True`，B 不带 | D1 | `_primitives` 的按钮行助手（`ButtonBar` 旁） | 高 |
| C04 | 静态模态 | `_file/_edit.py`:93 `FileEditorDialog.edit` | `_settings/_list_widget.py`:152 `_ConfigListDialog.edit` | 同为「静态方法里构造窗 → `exec()` → 比对 `DialogCode.Accepted` → 返回子控件值或 None」；相似度 0.82，差异只在窗口类与返回值来源 | D1 | `_primitives` 的 `BaseDialog.run_modal` 类方法 | 中 |
| C05 | 单元格工厂 | `_diff.py`:208 `make_diff_cell` | `_diff.py`:221 `make_long_diff_cell` | 同建只读 `QTextEdit`、同 `ObjectName.CHANGE_CELL`、同 `LineWrapMode.NoWrap`；相似度 0.81，差异仅为长版隐藏纵向滚动条、正文后填 | D1 | 合并为 `make_diff_cell(..., long=False)`（同文件） | 中高 |
| C06 | 分段包装 | `_diff.py`:64 `split_diff` | `_diff.py`:73 `split_diff_aligned` | 两者都只是 `_diff_rows` 的薄包装；相似度 0.79，差异只有 pad/context/skip_text 三个默认参数 | D1 | 合并为带默认参数的单函数（同文件） | 高 |
| C07 | 提示入口 | `_notice.py`:134 `NoticeDialog.notify` | `_notice.py`:144 `NoticeDialog.require` | 同类的两个静态展示入口：`must_confirm` 决定 `exec()` 还是 `present()`；相似度 0.78，属同一能力的两个 API 面 | D2（API 双入口，合并需保留两种语义） | `NoticeDialog` 保留双入口或合并为 `show(must_confirm=...)` | 中 |
| C08 | 模式切换 | `_settings/__init__.py`:231 `switch_to_setup` | `:241` `switch_to_edit` | 镜像方法：改 `_mode`、`set_close_policy(LOCK/HOOK)`、`_chrome.rebuild(bool, ...)`、`apply_errors`、`_sync_discard`；相似度 0.77，仅模式常量与布尔相反 | D2（合并为 `switch_mode(setup: bool)` 需先定读写态边界） | `SettingsDialog` | 中 |
| C09 | 单句确认窗 | `_shutdown.py`:17 `ShutdownDialog` | `_notice.py`:33 `NoticeDialog` | 都是 `BaseDialog` 子类，构造流程同构：标题 + 单 QLabel + 按钮行 + `setFixedSize`；实现差异大（构造器相似度 0.37），语义角色同为「单句确认窗」 | D2（同用途不同实现，暂不判可合并） | 无（保留，仅记录） | 低 |
| C10 | 静态模态入口族 | `_notice.py`:134/144 `notify`/`require` | `_release_notes.py`:62 `ReleaseNotesDialog.show_release_notes`、`_change.py`:47 `ChangeConfirmDialog.confirm`、`_list_widget.py`:152 `_ConfigListDialog.edit`、`_file/_edit.py`:93 `FileEditorDialog.edit`、`_file/_resolve.py`:90 `FileResolveDialog.resolve`、`_file/_sync.py`:62 `FileSyncDialog.notify_update` | 同形：静态方法内构造窗 → `exec()`/`present()` → 取值或返回；7 个入口分布 5 文件，C04 只是其中一对的具体比对 | D2（族级同用途，收敛到统一入口需先定「是否返回值」两种语义） | `_primitives` 的 `BaseDialog.run_modal`（与 C04 同一建议宿主） | 中 |

### D3 边界副本 — 0 条

块内无跨包边界副本：`_diff` 虽被 `_file/_resolve.py`、`_settings/_change.py` 两处共享，但同属 `src/ui` 包、同一块内，按 00 口径不算边界副本。`RESULT_WINDOW = True` 的三处声明属「契约声明」而非实现副本，归 D4 说明。

### D4 同字面不同义 — 4 条（不占候选号）

| 编号 | 对象 A | 对象 B | 证据 | 判定 |
| :--- | :--- | :--- | :--- | :--- |
| N01 | `_diff.py`:144 `_same_rows` | `_diff.py`:186 `_blanks` | 规范化后同形（同为「行 → `list[_Line]`」构造，相似度 0.85），但一个造 same 段、一个造空白占位段，标签与语义不同 | D4，不算重复；同形来自共同的数据形状 |
| N02 | `_settings/_chrome.py`:41 `_WARNING_MARK = "⚠"` | `utils/logger/_formatter.py`:19 `_MARK_WARN = "\u26a0\ufe0f"` | 字形相近但码点不同（后者含 VS16 变体选择符），且一为面板脏/告警标记、一为日志级别标记 | D4，不算重复 |
| N03 | `_notice.py`:40 `RESULT_WINDOW = True`、`_file/_sync.py`:26、`_file/_resolve.py`:41 | `_primitives/_dialog.py`:46、`_windows/_main_window.py`:52 的消费点 | 三处同字面 `True`，语义都是「本窗返回结果值」的基类契约声明，属逐类声明而非可合并实现 | D4，契约声明，不计候选 |
| N04 | `_file_row.py`:124、`:134`、`:158` 的 `SETTINGS_DIALOG.file_read_fail` | 同一文案用于三种失败因：取盘路径失败 / 建目录失败 / 读盘失败 | 同字面同义但覆盖面被拉宽，提示会指向同一句 | 观察项（不算重复），见第六节观察 5 |

## 五、孤儿候选

按 00 口径：除定义文件外无任何生产消费者即孤儿；测试引用不算；接口/插件/协议成员另判。核验结果 **0 条**。

| 对象 | 文件:行 | 判无消费者依据 | 例外可能 |
| :--- | :--- | :--- | :--- |
| （无） | — | 74 条定义中，35 条有块内/块外生产消费；39 条为单文件闭环；私有常量与私有助手属实现细节，非孤儿候选 | 若后续把私有助手提升为共享工具，需另判 |

观察项（不判孤儿）：

1. **仅注解跨文件**：`CheckDialog`（`_verify.py`:49 注解）、`Input`（`_field.py`:187、`_reset.py`:36 注解）、`Inputs`（`_field.py`:63、`_reset.py`:26 注解）在定义文件外只有类型注解消费；同文件内另有实例化或协议注册用途，故不判孤儿。
2. **私有单文件实现**（按设计不外露，非孤儿）：`_diff` 的 `_char_diff`/`_diff_rows`/`_emit_equal`/`_emit_fold`/`_same_rows`/`_emit_change`/`_blanks`/`_line_html`/`_span_html`；`_notice._wrappable`；`_table._state_map`/`_row_detail`/`_detail_html`；`_settings._sections_with_errors`；`_list_widget._ConfigListWidget`/`_ConfigListDialog`；`_inputs._TextInput`；`_restart._give_back`；两个 `_window` 单例、两个 `_logger`、`_ERROR_FONT`、`_NO_ROW`、`_DIRTY_MARK`/`_WARNING_MARK`、`_BLANK_BY_TYPE`、`_CLOCK_MS`、`_HEIGHT_SCREEN_RATIO`、`_MIN_SCROLL_HEIGHT`/`_BREAK_AFTER`/`_BREAK_EVERY`、`_DIFF_STYLE`/`_BLANK_MARK`/`_MIN_OMITTED`、`_Line`。
3. **测试引用**（不计生产消费）：`devtools/tests/test_config_inputs.py`、`test_connectivity_check.py`、`test_dialog_close_policy.py`、`test_notice_dialog.py`、`test_persona_sync.py`、`test_probe_gate.py` 引用 `ConfigMode`、`ComboInput`、`make_input`、`ResetRegistry`、`current_check_window`、`NoticeDialog` 等。

## 六、本块计数

### 6.1 定义数（74）

| 类别 | 数 | 说明 |
| :--- | ---: | :--- |
| UI | 41 | 23 个窗/控件/建造器类 + 开窗与热重启收尾函数 5（`open_check_window`、`current_check_window`、`show/finish/close_restart_wait`）+ 字段/单元格工厂 4（`refresh_label`、`make_input`、`make_diff_cell`、`make_long_diff_cell`）+ 私有单例与尺寸常量 9（两个 `_window`、`_DIFF_STYLE`、`_MIN_SCROLL_HEIGHT`、`_BREAK_AFTER`、`_BREAK_EVERY`、`_ERROR_FONT`、`_CLOCK_MS`、`_HEIGHT_SCREEN_RATIO`） |
| TOOL | 21 | `_diff` 13 个函数 + `_MIN_OMITTED`、`_notice._wrappable`、`_restart._give_back`、`_settings._sections_with_errors`、`_field._BLANK_BY_TYPE`、`_table` 三个私有助手（`_state_map`/`_row_detail`/`_detail_html`） |
| TYPE | 5 | `Round`、`ConfigMode`、`_Line`、`Input`、`Inputs` |
| MSG | 4 | `_BLANK_MARK`、`_NO_ROW`、`_DIRTY_MARK`、`_WARNING_MARK` |
| LOG | 2 | `_settings/__init__.py`:54、`_table.py`:21 的 `_logger` |
| BTN | 1 | `SourceButtons` |
| EX/CFG/PATH/PLUGIN/MIGRATE/TASK/OTHER | 0 | 本块无异常、无配置读写、无路径串、无插件与迁移对象 |

### 6.2 调用点数（520 = 465 发出 + 55 回流；对象 99）

| 口径 | 点 | 对象 |
| :--- | ---: | ---: |
| 本块发出（块外对象） | 424 | 64 |
| 本块发出（块内互引） | 41 | 22 |
| 块外回流（块外→本块） | 55 | 16 |
| 合计 | 520 | 99（发出 86 + 回流新引入 13） |

按类别（3.2 的 465 点、86 对象，按定义对象归类）：UI 403 点/53 对象；TOOL 18/14；TYPE 19/6；CFG 14/8；MSG 6/3；TASK 3/1；LOG 2/1。

按字段语义另算（3.2 内落在主题令牌等对象上的文案/按钮字段属性访问）：文案 79 点、按钮 52 点，合计 131 点（口径见 3.3）。此数不并入 520。

### 6.3 候选数

| D 档 | 数 | 编号 |
| :--- | ---: | :--- |
| D0 | 1 | C01 |
| D1 | 5 | C02、C03、C04、C05、C06 |
| D2 | 4 | C07、C08、C09、C10 |
| D3（单列） | 0 | — |
| D4（单列，不计候选） | 4 | N01、N02、N03、N04 |

### 6.4 孤儿数

0。明细与「仅注解 / 私有实现 / 测试引用」三类观察见第五节。

### 6.5 可疑但未判定的观察

1. `_check._advance` 与 `_wait._advance` 的 D0 结论已按规范化同体核验（00 方案点名的这一对），其余同体扫描未在本块发现第二对：`_diff` 内部函数虽同形但语义不同（N01）。
2. 口径冲突：`00` 把「日志方法调用」列入调用点，`_settings/__init__.py`:266 与 `_table.py`:45 的 `_logger.debug` 却是同文件私有对象；本轮按「同文件不计」排除 2 点，只留 2 个 `get_logger` 创建点。后续汇总若要统一，需明确「日志调用」是否跨文件才计。
3. 主题令牌转发让文案/按钮引用点沉在 UI 行（如 `SETTINGS_DIALOG.file_read_fail`）；若汇总窗要出「文案引用榜」，应按字段语义另算（本轮已给 131 点参考值），不与按对象归类的 520 混用。
4. `src/ui/_dialogs/__init__.py` 纯转发门面（32 行，`__all__` + 12 个 `as` 重导出），不计定义；与 01 块处理门面的口径一致。
5. `_file_row.py` 三处复用同一句 `file_read_fail`（N04），若要分因提示需补文案字段，属设计取舍，本轮不改。
6. `_shutdown.py` 用 `make_button(SHUTDOWN_DIALOG.cancel_text/confirm_text, NEUTRAL/DANGER)` 直接造两钮并连 `reject`/`accept`，与 C03 那对「OUTLINE + PRIMARY」按钮行不同（样式与语义都不同），故未列入 C03；若抽按钮行助手，此窗可顺带改走，但当前不硬判。

