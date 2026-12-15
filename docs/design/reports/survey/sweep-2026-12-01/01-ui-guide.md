状态：待施工

# 01 引导层分块普查（只读）

- 块编号：01。路径、计数口径、类别代号、D0-D4 判定与六段模板全部照 `docs/design/sweep-2026-12-01-分块调查/00-统计方案.md`。
- 只读：本窗未改、未建、未删任何生产文件，未跑格式化/测试/git 写命令；除本报告外无落盘。
- 路径均相对仓根，行号现读。

## 一、范围与基数

### 扫到的文件（25 个 .py，排除 `__pycache__`）

| 文件 | 行数 |
| :--- | ---: |
| `src/ui/__init__.py` | 56 |
| `src/ui/_font.py` | 72 |
| `src/ui/_bridge/__init__.py` | 6 |
| `src/ui/_bridge/_mediator.py` | 82 |
| `src/ui/_bridge/_signal.py` | 74 |
| `src/ui/_guide/__init__.py` | 14 |
| `src/ui/_guide/_catalog_task.py` | 40 |
| `src/ui/_guide/_conflict.py` | 137 |
| `src/ui/_guide/_form.py` | 308 |
| `src/ui/_guide/_launch.py` | 110 |
| `src/ui/_guide/_maintain.py` | 81 |
| `src/ui/_guide/_panel.py` | 315 |
| `src/ui/_guide/_picker.py` | 244 |
| `src/ui/_guide/_platform.py` | 182 |
| `src/ui/_guide/_platform_block.py` | 186 |
| `src/ui/_guide/_platform_flow.py` | 104 |
| `src/ui/_guide/_platform_text.py` | 109 |
| `src/ui/_guide/_popup.py` | 66 |
| `src/ui/_guide/_progress.py` | 166 |
| `src/ui/_guide/_search.py` | 130 |
| `src/ui/_guide/_startup.py` | 81 |
| `src/ui/_guide/_versions_dialog.py` | 170 |
| `src/ui/_guide/_versions_task.py` | 45 |
| `src/ui/_lifecycle/__init__.py` | 10 |
| `src/ui/_lifecycle/_app.py` | 41 |
| `src/ui/_lifecycle/_ticker.py` | 51 |

合计 25 文件、2880 行（与 00 文档「25 文件、约 2.8k」一致）。

### 基数

| 项 | 数 | 口径 |
| :--- | ---: | :--- |
| 定义账 | 91 | 顶层 class/def/async def + 模块级可复用绑定（常量、表、单例、类型别名、模块级集合）；纯转发门面、`__all__` 不计 |
| 调用点（本块内，指向另一份本地文件的对象） | 457 | 含调用、实例化、常量引用、异常抛出、日志调用；排除 import 行、类型注解、标准库、第三方 |
| 被调对象数（按名字） | 131 | 其中 4 个文案类合 129 个成员引用点 |
| 本块定义被外部消费点 | 99 | 18 个生产文件消费 12 个本块定义；测试不计 |
| 重复候选 | 26 | D0 2（D01/D19）、D1 9、D2 9、D3 1、D4 5；另有 1 条跨块同值观察（D27） |
| 孤儿候选 | 0 | 1 条「名义孤儿」（模块协议钩子）；53 条同文件闭环另表记账 |

### 未覆盖项

- `devtools/tests/**`、`finshin/sdk/tests/**`、`finshin/adapter/tg/tests/**` 不计入调用账，仅用于确认「测试引用不算生产消费」。
- `src/ui/__init__.py` 的 `_SYMBOL_MODULES` 里指向 `._windows` 的 5 个符号（`create_gui`、`BotGUI`、`BaseController`、`SettingsController`、`ShutdownController`）定义在 03 块，本块只记门面绑定，不记这些类本身。
- 三个纯转发门面（`src/ui/_bridge/__init__.py`、`src/ui/_guide/__init__.py`、`src/ui/_lifecycle/__init__.py`）按 00 文档口径不计定义；其「转发式 / 懒加载式」并存记为观察项（第六节观察 3）。
- 本块无路径串以外的 PATH、无 SQL/QSS 长串、无 MIGRATE 对象，故 PATH/MIGRATE 计数偏小属实况，非漏项。

## 二、定义账

字段：类别 / 对象 / 文件:行 / 类型 / 公开度 / 消费范围（同文件＝只在本文件内被用；跨文件＝本块或块外另有文件消费）/ 备注。共 91 条。

| # | 类别 | 对象 | 文件:行 | 类型 | 公开度 | 消费范围 | 备注 |
| ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | OTHER | `_SYMBOL_MODULES` | `src/ui/__init__.py`:9 | const(dict) | 私有 | 同文件 | 门面符号表 15 项；仅本文件 `__getattr__` 取用；与 `src/utils/network/__init__.py`:11 同形（候选 D19） |
| 2 | OTHER | `__getattr__` | `src/ui/__init__.py`:51 | def | 公开（模块协议钩子） | 同文件 | 懒加载门面分发；无显式调用点，由 `from ui import X` 触发（孤儿表名义项） |
| 3 | TOOL | `_FAMILY_CACHE` | `src/ui/_font.py`:21 | const(dict) | 私有 | 同文件 | 族名缓存，全进程只注册一次 |
| 4 | TOOL | `_fallback_font` | `src/ui/_font.py`:24 | def | 私有 | 同文件 | 系统等宽兜底；`QFont(FONT.mono_family, size)` 构造（候选 D21） |
| 5 | TOOL | `_family_of` | `src/ui/_font.py`:31 | def | 私有 | 同文件 | 注册字体文件并返族名，命中缓存直返 |
| 6 | TOOL | `load_font` | `src/ui/_font.py`:61 | def | 公开 | 跨文件（块外 2 点） | 字体加载器；`silent` 决定回落还是抛 |
| 7 | OTHER | `_GUIBridge` | `src/ui/_bridge/_mediator.py`:15 | class | 私有 | 同文件 | 21 个 `SafeSignal` 描述符 + 1 个 `threading.Event` + 1 个关闭态 bool；仅本文件实例化 |
| 8 | OTHER | `gui_bridge` | `src/ui/_bridge/_mediator.py`:82 | singleton | 公开（经 `ui` 门面） | 跨文件（16 文件 76 点） | GUI↔Bot 通信单例；本块唯一被外部大量消费的对象 |
| 9 | OTHER | `_SafeSignalInstance` | `src/ui/_bridge/_signal.py`:11 | class | 私有 | 同文件 | 按 tag 防重连的包装实例，带 connect/disconnect/emit |
| 10 | OTHER | `SafeSignal` | `src/ui/_bridge/_signal.py`:47 | class(描述符) | 公开 | 跨文件（块内 21 点） | 按签名在宿主类上建真实 `Signal` 并包成入口 |
| 11 | TASK | `CatalogTask` | `src/ui/_guide/_catalog_task.py`:19 | class(QThread) | 公开 | 跨文件（`_platform.py`:87） | 在线目录取数线程；`reported = Signal(object, str)` |
| 12 | UI | `_fit_rows` | `src/ui/_guide/_conflict.py`:26 | def | 私有 | 同文件 | 行宽定成视口实宽 |
| 13 | UI | `_show_conflicts` | `src/ui/_guide/_conflict.py`:38 | def | 私有 | 同文件 | 锚点旁弹明细，屏幕下缘放不下即翻上缘 |
| 14 | MSG | `clash_lines` | `src/ui/_guide/_conflict.py`:78 | def | 公开 | 跨文件（`_panel.py`:151, 248） | 抢占明细句；引用点 2 |
| 15 | TOOL | `claims_of` | `src/ui/_guide/_conflict.py`:89 | def | 公开 | 跨文件（`_panel.py`:148, 240） | 加载记录→`PluginClaim` 序列；命令名推导与 utils 同体（D3，候选 D18） |
| 16 | MSG | `_command_lines` | `src/ui/_guide/_conflict.py`:104 | def | 私有 | 同文件 | 命令明细句，一条一行，无则一句说明 |
| 17 | BTN | `make_clash_button` | `src/ui/_guide/_conflict.py`:118 | def | 公开 | 跨文件（`_panel.py`:210） | 冲突明细钮 |
| 18 | BTN | `make_command_button` | `src/ui/_guide/_conflict.py`:128 | def | 公开 | 跨文件（`_panel.py`:227） | 命令明细钮；与 17 同构（候选 D13） |
| 19 | UI | `_platform_items` | `src/ui/_guide/_form.py`:31 | def | 私有 | 同文件 | 本机装适配器包的平台下拉项，按平台码升序 |
| 20 | UI | `_ProfileFormDialog` | `src/ui/_guide/_form.py`:42 | class | 私有 | 同文件（子类 2 只） | 新建/编辑共用表单基类，`_build_head`/`_on_ok` 为扩展位 |
| 21 | UI | `NewProfileDialog` | `src/ui/_guide/_form.py`:131 | class | 公开 | 跨文件（`_picker.py`:185） | 新建实例窗；先选平台再填凭证 |
| 22 | UI | `EditProfileDialog` | `src/ui/_guide/_form.py`:250 | class | 公开 | 跨文件（`_picker.py`:198） | 编辑实例窗；身份码变了即拒绝 |
| 23 | UI | `_LaunchWaitDialog` | `src/ui/_guide/_launch.py`:27 | class | 私有 | 同文件 | 无边框置顶启动提示卡，正计时两行文案 |
| 24 | UI | `show_launch_wait` | `src/ui/_guide/_launch.py`:97 | def | 公开（经 `ui` 门面） | 跨文件（`bootstrap/_slot.py`:268） | 弹出卡片并交回句柄 |
| 25 | TOOL | `_sync_task` | `src/ui/_guide/_maintain.py`:26 | def | 私有 | 同文件 | 按保留清单重建环境 |
| 26 | UI | `_sync_flow` | `src/ui/_guide/_maintain.py`:35 | def | 私有 | 同文件 | 二次确认后走进度窗（候选 D12） |
| 27 | TOOL | `_cache_task` | `src/ui/_guide/_maintain.py`:44 | def | 私有 | 同文件 | 清空下载缓存 |
| 28 | UI | `_cache_flow` | `src/ui/_guide/_maintain.py`:50 | def | 私有 | 同文件 | 二次确认后走进度窗（候选 D12） |
| 29 | UI | `open_maintain_menu` | `src/ui/_guide/_maintain.py`:59 | def | 公开 | 跨文件（`_picker.py`:50） | 锚点上方弹本机管理菜单，三项并列 |
| 30 | CFG | `MODE_AUTO` | `src/ui/_guide/_panel.py`:61 | const(str `"auto"`) | 公开（经 `ui` 门面） | 跨文件（`bootstrap/_slot.py`:102）+ 本文件默认参数 2 处 | 面板自动弹出档 |
| 31 | CFG | `MODE_EDIT` | `src/ui/_guide/_panel.py`:62 | const(str `"edit"`) | 公开但未进门面 | 跨文件（`_picker.py`:178） | 选窗进入档；`_guide/__init__.py` 未导出，仅块内用 |
| 32 | TYPE | `_ROLE_LINES` | `src/ui/_guide/_panel.py`:65 | const(int `0x0101`) | 私有 | 同文件 | 行上挂冲突明细的角色号；与 `_ROLE_REMARK` 同值（D4，候选 D23） |
| 33 | TYPE | `_ROLE_NAME_TAKEN` | `src/ui/_guide/_panel.py`:66 | const(int `0x0102`) | 私有 | 同文件 | 行上挂顶掉它的插件名 |
| 34 | MSG | `_status_label` | `src/ui/_guide/_panel.py`:69 | def | 私有 | 同文件 | 行尾状态标签：已装/开发跳过/缺 N 个库 |
| 35 | UI | `_PluginPanelDialog` | `src/ui/_guide/_panel.py`:83 | class | 私有 | 同文件 | 插件设置面板；勾选即启用，保存只写状态与目录指纹 |
| 36 | PLUGIN | `open_panel` | `src/ui/_guide/_panel.py`:304 | def | 公开（经 `ui` 门面） | 跨文件（`bootstrap/_slot.py`:102、`_picker.py`:178） | 空身份码直接 `ValueError` |
| 37 | TYPE | `_ROLE_CODE` | `src/ui/_guide/_picker.py`:30 | const(int `0x0100`) | 私有 | 同文件 | 列表项挂身份码；与 `ROLE_MANIFEST` 同值（D4，候选 D22） |
| 38 | TYPE | `_ROLE_REMARK` | `src/ui/_guide/_picker.py`:31 | const(int `0x0101`) | 私有 | 同文件 | 列表项挂备注名；与 `_ROLE_LINES` 同值（D4，候选 D23） |
| 39 | CFG | `_RUNNING_PROBE_MS` | `src/ui/_guide/_picker.py`:34 | const(int `1000`) | 私有 | 同文件 | 实例运行态重探间隔 |
| 40 | MSG | `_label_of` | `src/ui/_guide/_picker.py`:37 | def | 私有 | 同文件 | 实例显示名 `备注（身份码）`；与 `_launch.py`:37 同式（候选 D10） |
| 41 | UI | `_run_sync` | `src/ui/_guide/_picker.py`:45 | def | 私有 | 同文件 | 转调 `open_maintain_menu` 的薄包装 |
| 42 | UI | `_ProfilePickerDialog` | `src/ui/_guide/_picker.py`:53 | class | 私有 | 同文件 | 实例选择窗 |
| 43 | UI | `pick_profile` | `src/ui/_guide/_picker.py`:236 | def | 公开（经 `ui` 门面） | 跨文件（`bootstrap/_slot.py`:85） | 选或新建实例，取消返空串 |
| 44 | MSG | `_SECTIONS` | `src/ui/_guide/_platform.py`:38 | const(tuple 3 段) | 私有 | 同文件 | 三档次序与段名：本机/可升级/在线 |
| 45 | TASK | `_RUNNING` | `src/ui/_guide/_platform.py`:46 | const(set) | 私有 | 同文件 | 关窗仍在跑的取数线程暂养集（候选 D02/D03） |
| 46 | UI | `_PlatformDialog` | `src/ui/_guide/_platform.py`:49 | class | 私有 | 同文件 | 平台组件面板；开窗先出等待读数 |
| 47 | UI | `open_platform_dialog` | `src/ui/_guide/_platform.py`:176 | def | 公开（经 `ui` 门面） | 跨文件（`bot/_main.py`:141、`_form.py`:168、`_maintain.py`:67） | 打开面板 |
| 48 | UI | `ComponentBlock` | `src/ui/_guide/_platform_block.py`:48 | class | 公开 | 跨文件（`_platform.py`:159） | 一只组件一块 |
| 49 | TOOL | `install_flow` | `src/ui/_guide/_platform_flow.py`:27 | def | 公开 | 跨文件（`_platform.py`:77、`_platform_block.py`:159、`_versions_dialog.py`:165） | 进度窗里装一批发行件 |
| 50 | TOOL | `uninstall_flow` | `src/ui/_guide/_platform_flow.py`:60 | def | 公开 | 跨文件（`_platform_block.py`:167） | 查实例→二次确认→进度窗卸一只 |
| 51 | UI | `_report_done` | `src/ui/_guide/_platform_flow.py`:101 | def | 私有 | 同文件 | 弹失败明细并交回面板重灌 |
| 52 | MSG | `_SOURCE_TEXT` | `src/ui/_guide/_platform_text.py`:20 | const(dict 4 档) | 私有 | 同文件 | 来源四档→文案（候选 D16） |
| 53 | MSG | `_ORIGIN_TEXT` | `src/ui/_guide/_platform_text.py`:28 | const(dict 3 档) | 私有 | 同文件 | 来路三档→文案（候选 D16） |
| 54 | MSG | `name_text` | `src/ui/_guide/_platform_text.py`:35 | def | 公开 | 跨文件（`_platform_block.py`:80） | 块首组件名 |
| 55 | MSG | `source_text` | `src/ui/_guide/_platform_text.py`:46 | def | 公开 | 跨文件（`_platform_block.py`:89） | 来源那一句 |
| 56 | MSG | `origin_text` | `src/ui/_guide/_platform_text.py`:54 | def | 公开 | 跨文件（`_platform_block.py`:91） | 来路那一句，没这档交空串 |
| 57 | MSG | `version_text` | `src/ui/_guide/_platform_text.py`:63 | def | 公开 | 跨文件（`_platform_block.py`:85, 94） | 版本行正文，三态 |
| 58 | MSG | `version_state_text` | `src/ui/_guide/_platform_text.py`:79 | def | 公开 | 跨文件（`_versions_dialog.py`:130） | 版本窗左清单状态；表在函数内每次重建（候选 D16） |
| 59 | MSG | `row_note` | `src/ui/_guide/_platform_text.py`:91 | def | 公开 | 跨文件（`_platform_block.py`:67、`_versions_dialog.py`:125） | 装不了那句原因，能装交空串 |
| 60 | MSG | `action_text` | `src/ui/_guide/_platform_text.py`:105 | def | 公开 | 跨文件（`_platform_block.py`:115） | 动作栏按钮文案（安装/应用） |
| 61 | UI | `confirm_popup` | `src/ui/_guide/_popup.py`:16 | def | 公开 | 跨文件（`_maintain.py`:37, 52、`_picker.py`:213、`_platform_flow.py`:78） | 模态二次确认，默认停在否 |
| 62 | UI | `show_popup` | `src/ui/_guide/_popup.py`:30 | def | 公开（经 `ui` 门面） | 跨文件（块内 9 点 + `bootstrap/_slot.py`:130, 136 + `bot/_main.py`:150） | 模态提示窗，单颗「确认」 |
| 63 | UI | `_box` | `src/ui/_guide/_popup.py`:47 | def | 私有 | 同文件 | 装配 `QMessageBox`：样式、图标、标题、正文；按钮由调用处点名 |
| 64 | CFG | `_LOG_FONT_SIZE` | `src/ui/_guide/_progress.py`:32 | const(int `9`) | 私有 | 同文件 | 日志字号；未走 skin.theme（观察 2） |
| 65 | CFG | `_WINDOW_WIDTH` | `src/ui/_guide/_progress.py`:35 | const(int `640`) | 私有 | 同文件 | 进度窗宽；未走 skin.theme（观察 2） |
| 66 | CFG | `_LOG_HEIGHT` | `src/ui/_guide/_progress.py`:36 | const(int `320`) | 私有 | 同文件 | 日志区高；未走 skin.theme（观察 2） |
| 67 | TYPE | `_LineCallback` | `src/ui/_guide/_progress.py`:39 | typealias | 私有 | 同文件（仅注解） | `Callable[[str], None]` |
| 68 | TYPE | `_TaskCallback` | `src/ui/_guide/_progress.py`:42 | typealias | 私有 | 同文件（仅注解） | 收逐行回调、回失败项列表 |
| 69 | TASK | `_Task` | `src/ui/_guide/_progress.py`:45 | class(QThread) | 私有 | 同文件 | 通用装卸任务线程；异常转一句 `TASK_FAIL`（候选 D06） |
| 70 | UI | `_ProgressDialog` | `src/ui/_guide/_progress.py`:78 | class | 私有 | 同文件 | 模态进度窗；未完禁关，心跳行原位刷新 |
| 71 | TOOL | `run_with_progress` | `src/ui/_guide/_progress.py`:157 | def | 公开 | 跨文件（`_maintain.py`:41, 56、`_panel.py`:291、`_platform_flow.py`:38, 85、`_startup.py`:69） | 起进度窗跑任务，返失败项（候选 D07） |
| 72 | CFG | `_SCOPE_ALL` | `src/ui/_guide/_search.py`:22 | const(str) | 私有 | 同文件 | 筛选档：全部 |
| 73 | CFG | `_SCOPE_NAME` | `src/ui/_guide/_search.py`:23 | const(str) | 私有 | 同文件 | 筛选档：名字 |
| 74 | CFG | `_SCOPE_CMD` | `src/ui/_guide/_search.py`:24 | const(str) | 私有 | 同文件 | 筛选档：命令 |
| 75 | TYPE | `ROLE_MANIFEST` | `src/ui/_guide/_search.py`:27 | const(int `0x0100`) | 公开 | 跨文件（`_panel.py`:173, 244, 268） | 行上挂加载记录的角色号；与 `_ROLE_CODE` 同值（D4，候选 D22） |
| 76 | CFG | `_CMD_MARKS` | `src/ui/_guide/_search.py`:30 | const(tuple 2 项) | 私有 | 同文件 | 命令名带/不带斜杠两种写法的标记 |
| 77 | TOOL | `_matches` | `src/ui/_guide/_search.py`:33 | def | 私有 | 同文件 | 判这一行留不留 |
| 78 | TOOL | `_cmd_forms` | `src/ui/_guide/_search.py`:45 | def | 私有 | 同文件 | 每条命令名的两种写法 |
| 79 | UI | `_PluginSearch` | `src/ui/_guide/_search.py`:55 | class(QWidget) | 私有 | 同文件 | 输入框+筛选档+空命中提示 |
| 80 | UI | `build_searchable_list` | `src/ui/_guide/_search.py`:119 | def | 公开 | 跨文件（`_panel.py`:111） | 装配列表与搜索件 |
| 81 | TYPE | `_Pending` | `src/ui/_guide/_startup.py`:22 | typealias | 私有 | 同文件 | 补装计划条目三元组；与 TG 侧同名类不同物（D4，候选 D25） |
| 82 | TOOL | `_collect_missing` | `src/ui/_guide/_startup.py`:25 | def | 私有 | 同文件 | 逐插件实测，汇总补装计划 |
| 83 | TASK | `_install_missing` | `src/ui/_guide/_startup.py`:43 | def | 私有 | 同文件 | 按计划补装缺失依赖与资源 |
| 84 | PLUGIN | `settle_runtime` | `src/ui/_guide/_startup.py`:57 | def | 公开（经 `ui` 门面） | 跨文件（`bootstrap/_slot.py`:75, 106） | 启动前结算 runtime 依赖；开发模式不结算 |
| 85 | TASK | `_RUNNING` | `src/ui/_guide/_versions_dialog.py`:39 | const(set) | 私有 | 同文件 | 与 45 同用途不同元素类型（候选 D02） |
| 86 | UI | `VersionsDialog` | `src/ui/_guide/_versions_dialog.py`:42 | class | 公开 | 跨文件（`_platform_block.py`:142） | 「其他版本」窗；两栏 |
| 87 | TASK | `VersionsTask` | `src/ui/_guide/_versions_task.py`:18 | class(QThread) | 公开 | 跨文件（`_versions_dialog.py`:92） | 发布正文取数线程（候选 D04） |
| 88 | UI | `_apply_icon` | `src/ui/_lifecycle/_app.py`:17 | def | 私有 | 同文件 | 建实例时挂图标 |
| 89 | UI | `ensure_app` | `src/ui/_lifecycle/_app.py`:23 | def | 公开（经 `ui` 门面） | 跨文件（块内 8 点 + `bot/_main.py`:81） | 取应用实例，不存在则新建并挂图标 |
| 90 | TASK | `pump_events` | `src/ui/_lifecycle/_app.py`:36 | def | 公开（经 `ui` 门面） | 跨文件（`bootstrap/_slot.py`:147） | 泵一轮事件，排除用户输入 |
| 91 | TASK | `Ticker` | `src/ui/_lifecycle/_ticker.py`:13 | class | 公开（经 `ui` 门面） | 跨文件（块内 2 点 + 块外 9 点） | 外置回调计时壳；`after` 一次性延时 |

## 三、调用账

口径：本块 25 个文件内，指向**另一份本地文件**定义对象的使用点。同一对象按对象分组列全部点；同一行出现两个成员记两点。标准库、`PySide6`、import 行、类型注解、同文件私有助手调用不计。合计 457 点、131 个被调对象。

### 3.1 EX — 10 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| EX | `exceptions.FontMissingError` | `src/ui/_font.py`:41（抛出） |
| EX | `exceptions.FontLoadError` | `src/ui/_font.py`:46（抛出） |
| EX | `exceptions.FontFamilyError` | `src/ui/_font.py`:50（抛出） |
| EX | `exceptions.FontRegisterError` | `src/ui/_font.py`:55（抛出，`from e`） |
| EX | `exceptions.FontError` | `src/ui/_font.py`:51（引用，`except FontError: raise`）、`:69`（引用，`except` 判静默回落） |
| EX | `exceptions.describe_error` | `src/ui/_guide/_catalog_task.py`:34（调用）、`src/ui/_guide/_versions_task.py`:38（调用） |
| EX | `exceptions.VersionError` | `src/ui/_guide/_versions_task.py`:34（引用，`except`） |
| EX | `finshin_sdk.exceptions.NetworkError` | `src/ui/_guide/_catalog_task.py`:31（引用，`except`） |

### 3.2 LOG — 5 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| LOG | `services.env_setup.subprocess_ops.log_ops` | `src/ui/_guide/_catalog_task.py`:32（日志，异常原文）、`:37`（日志，兜底异常一行）；`src/ui/_guide/_progress.py`:72（日志，任务异常一行）；`src/ui/_guide/_versions_task.py`:35（日志，异常原文）、`:41`（日志，兜底异常一行） |

本块零处 `get_logger`（应用日志走 `get_logger`，运维输出走 `log_ops`），不构成重复，见第六节观察 5。

### 3.3 MSG — 140 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| MSG | `skin.messages.PlatformMessage`（50） | `src/ui/_guide/_catalog_task.py`:34, 39；`_platform.py`:39, 40, 41, 75, 128, 163；`_platform_block.py`:85, 89, 93, 94, 98, 132, 137, 165；`_platform_flow.py`:39, 45, 47, 54, 71, 80, 86, 95；`_platform_text.py`:21, 22, 23, 24, 29, 30, 31, 41（两个成员：`NAME_SDK`/`NAME_ADAPTER`）、70, 72, 74, 85, 86, 87, 108（两个成员：`BTN_INSTALL`/`BTN_APPLY`）；`_versions_dialog.py`:56, 70, 78, 110, 145, 152, 154；`_versions_task.py`:38, 44（均为常量引用，进文案/按钮） |
| MSG | `skin.messages.PluginMessage`（42） | `src/ui/_guide/_conflict.py`:84（标题）、111, 115（正文拼接）、134（按钮文案）；`_form.py`:157（校验失败提示）；`_maintain.py`:38（两个成员：`SETTLE_TITLE`/`SYNC_WARNING`）、41, 53（两个成员）、56, 66, 68, 70；`_panel.py`:77, 79, 80, 91, 116, 154, 155, 163, 184, 213, 292, 297, 298, 312；`_progress.py`:73, 103, 133, 144, 152；`_search.py`:70, 74, 75, 76, 79；`_startup.py`:49, 70, 76, 77 |
| MSG | `skin.messages.PickerMessage`（32） | `src/ui/_guide/_form.py`:37, 68, 97, 101, 140, 149, 151, 213, 222, 225, 230, 243, 259, 275, 280, 286, 293, 304；`_launch.py`:35, 60, 81；`_picker.py`:60, 71, 78, 80, 82, 85, 88, 93, 161, 214, 224 |
| MSG | `skin.messages.DialogMessage`（5） | `src/ui/_guide/_panel.py`:118（`BTN_OK`）；`_popup.py`:22（`TITLE`）, 23（`BTN_YES`）, 43（`BTN_OK`）；`_versions_dialog.py`:75（`BTN_CLOSE`） |
| MSG | `src/ui/_guide._conflict.clash_lines`（2） | `src/ui/_guide/_panel.py`:151（调用，面板角色冲突段）、248（调用，行按钮提示） |
| MSG | `src/ui/_guide._platform_text.name_text`（1） | `src/ui/_guide/_platform_block.py`:80（调用，标题行） |
| MSG | `src/ui/_guide._platform_text.source_text`（1） | `src/ui/_guide/_platform_block.py`:89（调用，源描述行） |
| MSG | `src/ui/_guide._platform_text.origin_text`（1） | `src/ui/_guide/_platform_block.py`:91（调用） |
| MSG | `src/ui/_guide._platform_text.version_text`（2） | `src/ui/_guide/_platform_block.py`:85（调用，有新版分支）、`:94`（调用，常规分支） |
| MSG | `src/ui/_guide._platform_text.version_state_text`（1） | `src/ui/_guide/_versions_dialog.py`:130（调用，版本行标签） |
| MSG | `src/ui/_guide._platform_text.row_note`（2） | `src/ui/_guide/_platform_block.py`:67（调用，行提示缓存）、`src/ui/_guide/_versions_dialog.py`:125（调用） |
| MSG | `src/ui/_guide._platform_text.action_text`（1） | `src/ui/_guide/_platform_block.py`:115（调用，按钮文案） |

### 3.4 BTN — 40 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| BTN | `primitives.make_button`（18） | `src/ui/_guide/_conflict.py`:123, 134；`_form.py`:68, 157；`_panel.py`:115；`_picker.py`:78, 80, 82, 85, 88, 92；`_platform.py`:75；`_platform_block.py`:136, 156, 165；`_progress.py`:103；`_versions_dialog.py`:75, 77（全部为实例化） |
| BTN | `skin.theme.ButtonStyle`（18） | `src/ui/_guide/_conflict.py`:123, 134；`_form.py`:68, 157；`_panel.py`:119；`_picker.py`:78, 80, 82, 85, 88, 94；`_platform.py`:75；`_platform_block.py`:138, 156, 165；`_progress.py`:103；`_versions_dialog.py`:75, 78（常量引用，随 `make_button` 成对出现） |
| BTN | `skin.theme.ButtonSize`（2） | `src/ui/_guide/_picker.py`:95、`_platform_block.py`:139（常量引用） |
| BTN | `src/ui/_guide._conflict.make_clash_button`（1） | `src/ui/_guide/_panel.py`:210（调用） |
| BTN | `src/ui/_guide._conflict.make_command_button`（1） | `src/ui/_guide/_panel.py`:227（调用） |

### 3.5 TYPE — 33 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| TYPE | `finshin_sdk.domain.ids.PlatformCode`（5） | `src/ui/_guide/_form.py`:37, 188, 204, 233；`_platform_block.py`:168（枚举成员引用，均为文案/分支键，非注解） |
| TYPE | `finshin_sdk.domain.ids.ProfileKey`（3） | `src/ui/_guide/_form.py`:264, 274, 284（枚举成员引用，凭据块装配） |
| TYPE | `finshin_sdk.domain.PluginClaim`（1） | `src/ui/_guide/_conflict.py`:92（实例化，冲突行摘要） |
| TYPE | `finshin_sdk.contracts.PluginManifestDTO`（1） | `src/ui/_guide/_panel.py`:270（运行时引用，`isinstance` 判型） |
| TYPE | `src/ui/_search.ROLE_MANIFEST`（3） | `src/ui/_guide/_panel.py`:173, 244, 268（常量引用，`Qt.ItemDataRole` 值） |
| TYPE | `primitives.ClosePolicy`（2） | `src/ui/_guide/_progress.py`:88, 154（枚举成员引用） |
| TYPE | `primitives.PaneEntry`（1） | `src/ui/_guide/_versions_dialog.py`:129（实例化，DTO） |
| TYPE | `services.env_setup.platform_rows.ComponentBucket`（4） | `src/ui/_guide/_platform.py`:39, 40, 41；`_platform_block.py`:110（枚举成员引用，分桶键） |
| TYPE | `services.env_setup.platform_rows.ComponentSource`（5） | `src/ui/_guide/_platform_block.py`:117；`_platform_text.py`:21, 22, 23, 24（枚举成员引用，文案表键） |
| TYPE | `services.env_setup.platform_state.InstallOrigin`（3） | `src/ui/_guide/_platform_text.py`:29, 30, 31（枚举成员引用，文案表键） |
| TYPE | `services.env_setup.platform_state.VersionState`（5） | `src/ui/_guide/_platform_text.py`:85, 86, 87；`_versions_dialog.py`:132, 149（枚举成员引用） |

### 3.6 CFG — 2 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| CFG | `src/ui/_guide._panel.MODE_EDIT` | `src/ui/_guide/_picker.py`:178（常量引用，作为 `open_panel` 入参） |
| CFG | `system.plugin_state.StateKeys` | `src/ui/_guide/_panel.py`:141（枚举成员引用，读实例开关） |

### 3.7 PATH — 4 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| PATH | `system.app_identity.APP_ICON_PATH` | `src/ui/_lifecycle/_app.py`:19（`exists` 判断）、`:20`（`QIcon` 装载） |
| PATH | `system.plugin_state.state_path_of` | `src/ui/_guide/_panel.py`:141（调用）、`:287`（调用） |

### 3.8 PLUGIN — 7 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| PLUGIN | `system.plugin_roster.BUNDLED_PLUGINS` | `src/ui/_guide/_panel.py`:190（常量引用，列内置插件）、`:246`、`:271` |
| PLUGIN | `system.plugin_roster.is_plugin_enabled` | `src/ui/_guide/_panel.py`:152（调用） |
| PLUGIN | `system.plugin_roster.resolve_claims` | `src/ui/_guide/_panel.py`:148（调用）、`:239`（调用） |
| PLUGIN | `src/ui/_guide._panel.open_panel` | `src/ui/_guide/_picker.py`:178（调用） |

### 3.9 TASK — 4 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| TASK | `ui._lifecycle.Ticker` | `src/ui/_guide/_launch.py`:70（实例化）、`_platform.py`:84（实例化） |
| TASK | `src/ui/_guide._catalog_task.CatalogTask` | `src/ui/_guide/_platform.py`:87（实例化并 `start`） |
| TASK | `src/ui/_guide._versions_task.VersionsTask` | `src/ui/_guide/_versions_dialog.py`:92（实例化并 `start`） |

### 3.10 OTHER — 21 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| OTHER | `src/ui/_bridge._signal.SafeSignal` | `src/ui/_bridge/_mediator.py`:19, 20, 23, 24, 25, 26, 27, 28, 29, 32, 35, 38, 41, 44, 47, 50, 53, 56, 59, 60, 63（21 次描述符实例化，全部同一文件内的信号声明） |

### 3.11 TOOL — 68 点

| 类别 | 被用对象 | 使用点（形态） |
| :--- | :--- | :--- |
| TOOL | `finshin_sdk.domain.platform_of_key` | `src/ui/_guide/_form.py`:264, 274, 284（调用，凭据块取平台） |
| TOOL | `services.adapter_catalog.Catalog` | `src/ui/_guide/_platform.py`:112（引用，取 `Catalog` 源） |
| TOOL | `services.adapter_catalog.load_catalog` | `src/ui/_guide/_catalog_task.py`:30（调用） |
| TOOL | `services.adapter_credential.credential_of` | `src/ui/_guide/_form.py`:210（调用）、`:265`（调用） |
| TOOL | `services.env_setup.assets.install_assets` | `src/ui/_guide/_startup.py`:53（调用） |
| TOOL | `services.env_setup.assets.is_asset_installed` | `src/ui/_guide/_startup.py`:36（调用） |
| TOOL | `services.env_setup.deps_install.install_deps` | `src/ui/_guide/_panel.py`:293（调用）、`_startup.py`:52（调用） |
| TOOL | `services.env_setup.deps_install.remove_distributions` | `src/ui/_guide/_platform_flow.py`:87（调用） |
| TOOL | `services.env_setup.deps_install.sync_env` | `src/ui/_guide/_maintain.py`:32（调用） |
| TOOL | `services.env_setup.deps_keep.keep_plan` | `src/ui/_guide/_maintain.py`:31（调用） |
| TOOL | `services.env_setup.deps_manifest.catalog_digest` | `src/ui/_guide/_panel.py`:286（调用） |
| TOOL | `services.env_setup.deps_manifest.load_manifests` | `src/ui/_guide/_panel.py`:142（调用）、`:286`（调用） |
| TOOL | `services.env_setup.deps_manifest.plugins_roots` | `src/ui/_guide/_panel.py`:137（调用）、`:285`（调用） |
| TOOL | `services.env_setup.deps_manifest.shadowed_manifests` | `src/ui/_guide/_panel.py`:153（调用） |
| TOOL | `services.env_setup.deps_startup.disable_failed` | `src/ui/_guide/_startup.py`:72（调用） |
| TOOL | `services.env_setup.deps_startup.missing_global` | `src/ui/_guide/_panel.py`:289（调用） |
| TOOL | `services.env_setup.deps_startup.target_manifests` | `src/ui/_guide/_startup.py`:31（调用） |
| TOOL | `services.env_setup.platform_apply.apply_updates` | `src/ui/_guide/_platform_flow.py`:40（调用） |
| TOOL | `services.env_setup.platform_apply.instances_of` | `src/ui/_guide/_platform_flow.py`:67（调用） |
| TOOL | `services.env_setup.platform_apply.uninstall_names` | `src/ui/_guide/_platform_flow.py`:75（调用） |
| TOOL | `services.env_setup.platform_rows.component_rows` | `src/ui/_guide/_platform.py`:120（调用） |
| TOOL | `services.env_setup.platform_rows.present_platforms` | `src/ui/_guide/_form.py`:38（调用） |
| TOOL | `services.env_setup.platform_state.deps_text` | `src/ui/_guide/_platform_block.py`:96（调用） |
| TOOL | `services.env_setup.platform_state.release_blocked` | `src/ui/_guide/_platform_text.py`:102（调用） |
| TOOL | `services.env_setup.platform_state.source_origin` | `src/ui/_guide/_platform_block.py`:91（调用） |
| TOOL | `services.env_setup.platform_state.update_target` | `src/ui/_guide/_platform_block.py`:66（调用） |
| TOOL | `services.env_setup.platform_state.update_targets` | `src/ui/_guide/_platform.py`:77（调用）、`:167`（调用） |
| TOOL | `services.env_setup.platform_state.version_entries` | `src/ui/_guide/_versions_dialog.py`:123（调用） |
| TOOL | `services.env_setup.subprocess_ops.clean_cache` | `src/ui/_guide/_maintain.py`:46（调用） |
| TOOL | `services.env_setup.subprocess_ops.emit` | `src/ui/_guide/_startup.py`:49（调用） |
| TOOL | `services.env_setup.subprocess_ops.is_pin_installed` | `src/ui/_guide/_panel.py`:75（调用）、`_startup.py`:32（调用） |
| TOOL | `services.env_setup.toolchain.dev_mode` | `src/ui/_guide/_panel.py`:78（调用）、`:288`（调用）；`_startup.py`:64（调用） |
| TOOL | `services.profile_store.create_profile` | `src/ui/_guide/_form.py`:241（调用） |
| TOOL | `services.profile_store.delete_profile` | `src/ui/_guide/_picker.py`:223（调用） |
| TOOL | `services.profile_store.list_profiles` | `src/ui/_guide/_picker.py`:127（调用） |
| TOOL | `services.profile_store.remark_of` | `src/ui/_guide/_launch.py`:36（调用） |
| TOOL | `services.profile_store.touch_profile` | `src/ui/_guide/_picker.py`:169（调用） |
| TOOL | `services.profile_store.update_profile` | `src/ui/_guide/_form.py`:297（调用） |
| TOOL | `services.release_feed.component_notes` | `src/ui/_guide/_versions_task.py`:33（调用，取版本条目） |
| TOOL | `services.release_feed.version_of_tag` | `src/ui/_guide/_versions_dialog.py`:122（调用） |
| TOOL | `system.instance_lock.is_instance_running` | `src/ui/_guide/_picker.py`:149（调用）、`:159`（调用） |
| TOOL | `system.plugin_state.load_instance_enabled` | `src/ui/_guide/_panel.py`:141（调用） |
| TOOL | `system.plugin_state.save_state` | `src/ui/_guide/_panel.py`:287（调用） |
| TOOL | `system.profile_env.read_owner` | `src/ui/_guide/_form.py`:262（调用） |
| TOOL | `system.profile_env.read_token` | `src/ui/_guide/_form.py`:261（调用） |
| TOOL | `src/ui/_guide._conflict.claims_of` | `src/ui/_guide/_panel.py`:148（调用）、`:240`（调用） |
| TOOL | `src/ui/_guide._platform_flow.install_flow` | `src/ui/_guide/_platform.py`:77（调用）、`_platform_block.py`:159（调用）、`_versions_dialog.py`:165（调用） |
| TOOL | `src/ui/_guide._platform_flow.uninstall_flow` | `src/ui/_guide/_platform_block.py`:167（调用） |
| TOOL | `src/ui/_guide._progress.run_with_progress` | `src/ui/_guide/_maintain.py`:41, 56；`_panel.py`:291；`_platform_flow.py`:38, 85；`_startup.py`:69（6 次调用） |

### 3.12 UI — 123 点

#### 3.12.1 `skin.theme` 主题常量 — 61 点

| 被用对象 | 使用点（形态，全部为常量引用） |
| :--- | :--- |
| `skin.theme.PANEL`（20） | `src/ui/_guide/_conflict.py`:46, 56, 56, 62, 62；`_panel.py`:106, 106, 107, 107, 172, 194, 198, 198, 198, 198, 200, 203, 206, 216, 220 |
| `skin.theme.PLATFORM_DIALOG`（11） | `src/ui/_guide/_platform.py`:57, 66, 67, 81, 81；`_platform_block.py`:70；`_platform_flow.py`:53, 70, 79, 94, 103 |
| `skin.theme.ObjectName`（7） | `src/ui/_guide/_launch.py`:61, 64；`_panel.py`:214；`_platform.py`:156；`_platform_block.py`:68, 81；`_progress.py`:99（枚举成员引用） |
| `skin.theme.LAUNCH`（5） | `src/ui/_guide/_launch.py`:39, 39, 52, 55, 59 |
| `skin.theme.FORM`（4） | `src/ui/_guide/_form.py`:57, 57, 58, 58 |
| `skin.theme.PICKER`（4） | `src/ui/_guide/_picker.py`:67, 67, 68, 68 |
| `skin.theme.RELEASE_NOTES_DIALOG`（4） | `src/ui/_guide/_versions_dialog.py`:66, 67, 89, 89 |
| `skin.theme.GLOBAL`（3） | `src/ui/_guide/_launch.py`:70；`_panel.py`:216；`_platform.py`:84（尺寸/间距） |
| `skin.theme.FONT`（2） | `src/ui/_font.py`:26；`src/ui/_guide/_progress.py`:100 |
| `skin.theme.NOTICE_DIALOG`（1） | `src/ui/_guide/_popup.py`:63 |

#### 3.12.2 `skin.qss` 构建器 — 8 点

| 被用对象 | 使用点（形态） |
| :--- | :--- |
| `skin.qss.build_bootstrap_qss`（6） | `src/ui/_guide/_form.py`:56（调用）；`_launch.py`:38；`_panel.py`:105；`_picker.py`:66；`_popup.py`:57；`_progress.py`:93 |
| `skin.qss.build_platform_dialog_qss`（1） | `src/ui/_guide/_platform.py`:63（调用，取整窗样式） |
| `skin.qss.build_release_notes_dialog_qss`（1） | `src/ui/_guide/_versions_dialog.py`:57（调用） |

#### 3.12.3 `ui._primitives` 控件与助手 — 25 点

| 被用对象 | 使用点（形态） |
| :--- | :--- |
| `primitives.BaseDialog`（7） | `src/ui/_guide/_form.py`:42；`_launch.py`:27；`_panel.py`:83；`_picker.py`:53；`_platform.py`:49；`_progress.py`:78；`_versions_dialog.py`:42（继承基类） |
| `primitives.MarqueeLabel`（3） | `src/ui/_guide/_conflict.py`:58；`_panel.py`:202, 204（实例化） |
| `primitives.ThemedList`（3） | `src/ui/_guide/_conflict.py`:50；`_picker.py`:73；`_search.py`:126（实例化） |
| `primitives.clear_layout`（3） | `src/ui/_guide/_platform.py`:173；`_platform_block.py`:79；`_versions_dialog.py`:106（调用） |
| `primitives.set_margins`（3） | `src/ui/_guide/_platform.py`:66；`_platform_block.py`:70；`_versions_dialog.py`:66（调用） |
| `primitives.make_combo`（2） | `src/ui/_guide/_form.py`:150；`_search.py`:72（实例化） |
| `primitives.ReleasePanes`（1） | `src/ui/_guide/_versions_dialog.py`:136（实例化） |
| `primitives.TickedCheckBox`（1） | `src/ui/_guide/_panel.py`:216（实例化） |
| `primitives.fill_combo`（1） | `src/ui/_guide/_form.py`:178（调用） |
| `primitives.make_scroller`（1） | `src/ui/_guide/_platform.py`:73（调用） |

#### 3.12.4 本块内的 UI 消费者 — 21 点

| 被用对象 | 使用点（形态） |
| :--- | :--- |
| `src/ui/_guide._popup.show_popup`（9） | `src/ui/_guide/_form.py`:128；`_panel.py`:296；`_picker.py`:161, 224；`_platform_flow.py`:52, 69, 93, 103；`_startup.py`:75（调用，错误/提示弹窗） |
| `src/ui/_guide._popup.confirm_popup`（4） | `src/ui/_guide/_maintain.py`:37, 52；`_picker.py`:213；`_platform_flow.py`:78（调用，二选一确认） |
| `src/ui/_guide._platform.open_platform_dialog`（2） | `src/ui/_guide/_form.py`:168（调用）；`_maintain.py`:67（调用） |
| `src/ui/_guide._platform_block.ComponentBlock`（1） | `src/ui/_guide/_platform.py`:159（实例化，列表行块） |
| `src/ui/_guide._versions_dialog.VersionsDialog`（1） | `src/ui/_guide/_platform_block.py`:142（实例化） |
| `src/ui/_guide._form.NewProfileDialog`（1） | `src/ui/_guide/_picker.py`:185（实例化） |
| `src/ui/_guide._form.EditProfileDialog`（1） | `src/ui/_guide/_picker.py`:198（实例化） |
| `src/ui/_guide._search.build_searchable_list`（1） | `src/ui/_guide/_panel.py`:111（调用） |
| `src/ui/_guide._maintain.open_maintain_menu`（1） | `src/ui/_guide/_picker.py`:50（调用） |

#### 3.12.5 `ui._lifecycle` 应用壳 — 8 点

| 被用对象 | 使用点（形态） |
| :--- | :--- |
| `ui._lifecycle.ensure_app`（8） | `src/ui/_guide/_launch.py`:55, 85, 103；`_panel.py`:313；`_picker.py`:242；`_platform.py`:181；`_popup.py`:55；`_progress.py`:163（调用，取应用实例） |

### 3.13 本块定义被块外生产代码消费 — 99 点 / 12 对象 / 18 文件

| 被用对象 | 点数 | 消费文件与行（形态） |
| :--- | ---: | :--- |
| `src/ui/_bridge._mediator.gui_bridge` | 76 | `src/bot/error_guard.py`:42, 52, 57, 69, 73；`src/bot/_main.py`:161, 166, 167, 171, 174, 177, 182, 187, 189, 192, 195, 198, 203, 206, 211, 216；`src/bot/_managers/_apply.py`:92, 104, 117, 122, 130, 133, 150, 174, 187, 191, 193, 221, 223, 250, 252, 266, 273；`_managers/_file_apply.py`:45, 58, 64；`_managers/_manager.py`:76, 86, 96, 101；`_managers/_settings.py`:216, 246, 257；`_managers/_signal.py`:64, 76, 135；`src/ui/_dialogs/_file/_base.py`:45；`_file/_sync.py`:85；`_settings/__init__.py`:144；`src/ui/_windows/_file_reviews.py`:120；`_controllers/_diagnose.py`:90, 91, 147；`_save.py`:155, 210；`_settings.py`:54, 57, 60, 63, 66, 142；`_shutdown.py`:59, 73, 96, 97, 98, 103, 126, 135；`_verify.py`:129, 139（全部为单例引用后的信号发射/连接，跨层 `bot`/`ui`/`bootstrap` 均走同一中介） |
| `ui._lifecycle.Ticker` | 9 | `src/ui/_dialogs/_check.py`:118；`_dialogs/_table.py`:80；`_dialogs/_wait.py`:69；`src/ui/_windows/_main_window.py`:196；`_windows/_link_watcher.py`:47；`_windows/_controllers/_settings.py`:82；`_controllers/_shutdown.py`:107, 114, 130（实例化） |
| `src/ui/_guide._popup.show_popup` | 3 | `src/bootstrap/_slot.py`:130, 136；`src/bot/_main.py`:150（调用） |
| `src/ui/_guide._startup.settle_runtime` | 2 | `src/bootstrap/_slot.py`:75, 106（调用） |
| `ui._font.load_font` | 2 | `src/ui/_windows/_dashboard.py`:70, 74（调用，注册两套字号） |
| `ui._lifecycle.ensure_app` | 1 | `src/bot/_main.py`:81（调用） |
| `ui._lifecycle.pump_events` | 1 | `src/bootstrap/_slot.py`:147（调用） |
| `src/ui/_guide._picker.pick_profile` | 1 | `src/bootstrap/_slot.py`:85（调用） |
| `src/ui/_guide._launch.show_launch_wait` | 1 | `src/bootstrap/_slot.py`:268（调用） |
| `src/ui/_guide._panel.open_panel` | 1 | `src/bootstrap/_slot.py`:102（调用，转发选档结果） |
| `src/ui/_guide._panel.MODE_AUTO` | 1 | `src/bootstrap/_slot.py`:102（常量引用） |
| `src/ui/_guide._platform.open_platform_dialog` | 1 | `src/bot/_main.py`:141（调用） |

补充口径说明：
- 上表 `gui_bridge` 的 76 点是**跨文件但同层或跨层**的真实发射点；`_bridge` 内 `SafeSignal` 描述符（21 点）已计入 3.10 OTHER，不在此重复。
- 块外消费高度集中：`gui_bridge` 占 76/99；`_guide` 对外只暴露 8 个入口（`open_panel`、`MODE_AUTO`、`open_platform_dialog`、`pick_profile`、`show_launch_wait`、`settle_runtime`、`show_popup`、`_startup`/`_panel` 的其余符号无块外消费者），说明 `_guide` 的公开面名义宽（门面表 15 项）、实际被 `bootstrap/_slot.py` 与 `bot/_main.py` 单点调用。
- 未被块外消费的本块定义 79 条（91 − 12），其中 53 条为同文件闭环（见第五节），其余为块内跨文件消费但无块外消费者。

## 四、重复候选

口径：先做「去 docstring/去注释 + 规范化空白」的 AST 精确比对（命中记 D0），再做人工近似与同用途判断。每条给 A 侧、B 侧（文件:行）、相似证据、D 档、建议宿主、置信度。「可并」只对同层同包内的 D0–D2 成立；D3 记数不并，D4 不是重复、单列。

### 4.1 规范化精确比对命中（D01 D0 / D02 D1；D19 D0 见 4.3）

#### D01 `closeEvent` 关窗保留线程

- A：`src/ui/_guide/_platform.py`:99-105（`_PlatformDialog.closeEvent`）
- B：`src/ui/_guide/_versions_dialog.py`:96-102（`VersionsDialog.closeEvent`）
- 相似证据：AST 规范化后（去 docstring、含注释一并剥离）两段字节级等价：`isRunning()` 判 `_task` 在跑 → 局部 `task` 别名 → 加入模块级集合 → `finished.connect(lambda: _RUNNING.discard(task))` → `super().closeEvent(event)`；连 docstring「关窗时取数未回则把线程交给模块级集合持有」都一样。
- D 档：D0
- 建议宿主：`src/ui/_guide` 内新开一个共享助手（如 `_thread_retention.py`，函数 `hold_if_running(task, registry)`），两侧改调；注册表随参数传入，不合并两个 `_RUNNING`（类型不同，见 D02）。
- 置信度：高

#### D02 模块级线程保留集合 `_RUNNING`

- A：`src/ui/_guide/_platform.py`:44-46（注释 + `_RUNNING: set[CatalogTask] = set()`）
- B：`src/ui/_guide/_versions_dialog.py`:38-39（注释 + `_RUNNING: set[VersionsTask] = set()`）
- 相似证据：集合名、注释文字（「关窗时仍在跑的取数线程，跑完自摘」）、用法三处（关闭时 `add` 与 `discard` 回调）全同；仅注解元素类型与所在模块不同。
- D 档：D1（同用途、同结构，元素类型不同 → 不宜合并为一个集合，应合并为「带命名的保留登记」结构或统一由 D01 的助手托管）
- 建议宿主：随 D01 一并收进 `src/ui/_guide/_thread_retention.py`
- 置信度：高

（本轮规范化精确比对只命中 D01/D02/D19 三组，其中 D02 的函数体有注解差异、落 D1。以下 4.2 的 10 条为人工判定的近似候选——D1 5 条、D2 5 条，函数体规范化后均有标识符/参数名差异，故不记 D0。）

### 4.2 同结构同用途候选（D04–D17）

#### D04 `CatalogTask.run` 与 `VersionsTask.run`

- A：`src/ui/_guide/_catalog_task.py`:24-40（`run`：`load_catalog` 失败 → `NetworkError` 分支 → `describe_error` → `reported.emit((), msg)` → `log_ops` 兜底）
- B：`src/ui/_guide/_versions_task.py`:27-45（`run`：`component_notes`/`version_entries` → `VersionError` 分支 → `describe_error` → `reported.emit(...)` → `log_ops` 兜底）
- 相似证据：同一骨架四段（取数 → 域异常分支 → `describe_error` 出人话 → `log_ops` 记原文 → `reported.emit(object, str)`）；差异只在取数函数与异常类。
- D 档：D1
- 建议宿主：`src/ui/_guide/_progress.py` 内的取数线程基类（与 D06 的 `_Task` 合流），子类只实现 `_fetch()`
- 置信度：高

#### D05 `VersionsTask` 与 `_ReleaseNotesWorker`

- A：`src/ui/_guide/_versions_task.py`:18-45（`VersionsTask(QThread)`，`reported = Signal(object, str)`，`run()` 组装版本条目）
- B：`src/ui/_windows/_controllers/_release_notes.py`:25-63（`_ReleaseNotesWorker(QThread)`，`reported = Signal(object, str)`，`run()` 组装版本条目）
- 相似证据：同信号签名 `Signal(object, str)`、同「取条目 → 异常转人话 → emit」流程；差异：B 侧内联日志与错误文案，A 侧走 `services.release_feed` + `VersionError`。
- D 档：D2（职责同、依赖层不同；A 在 `ui/_guide`，B 在 `ui/_windows/_controllers`，同属 `ui` 层但不同子包 → 仍在可并区间，需先确认两侧条目来源是否同一 `release_feed`）
- 建议宿主：`src/ui/_guide/_progress.py` 的线程基类 + `services.release_feed`（B 侧改为消费同一取数函数）
- 置信度：中

#### D06 `_Task` 与 `CatalogTask`/`VersionsTask`

- A：`src/ui/_guide/_progress.py`:45-75（`_Task(QThread)`，`reported = Signal(object, str)`，内部包一层 `self._work(on_line)`）
- B：`_catalog_task.py`:19-40、`_versions_task.py`:18-45（两个公开线程类，各自声明 `reported = Signal(object, str)`）
- 相似证据：三者同构：`QThread` 子类 + 同签名信号 + `run()` 内 try/except 收束。`_Task` 是通用包装，另外两个是专用变体。
- D 档：D2（`_Task` 已是通用壳，两个专用类可退回为「取数函数 + `_Task`」，见 D04）
- 建议宿主：`src/ui/_guide/_progress.py`（保留 `_Task` 为唯一线程壳）
- 置信度：中

#### D07 `run_with_progress` 与 `run_waiting_worker`

- A：`src/ui/_guide/_progress.py`:157-166（建 `_Task` → 开 `_ProgressDialog` → 启动 → 返回失败行列表）
- B：`src/ui/_windows/_controllers/_worker.py`:10-39（`run_waiting_worker`：建线程 → 开等待窗 → 启动 → 收失败行）
- 相似证据：同「工作线程 + 模态等待窗 + 逐行回调 + 返回 service 的失败列表」四件套；差异：UI 载体不同（`_ProgressDialog` vs `WaitDialog`，见 D09）。
- D 档：D2
- 建议宿主：`src/ui/_guide/_progress.py`（`run_with_progress` 为更完整实现，B 侧改调或改薄）
- 置信度：中

#### D08 `show_popup` 与 `NoticeDialog`

- A：`src/ui/_guide/_popup.py`:30-44（`show_popup(title, body, parent)`，`_box` 组装后 `exec`）
- B：`src/ui/_dialogs/_notice.py`:33 起（`NoticeDialog`，标题 + 正文 + 单个关闭钮）
- 相似证据：同「标题 + 纯文本正文 + 单钮关闭」的最简提示；A 侧另有 `confirm_popup`（双钮）在仓库内唯一，不在本候选内。
- D 档：D2
- 建议宿主：`src/ui/_dialogs/_notice.py`（`show_popup` 收敛为对 `NoticeDialog` 的一行包装）
- 置信度：中

#### D09 `_LaunchWaitDialog` 与 `WaitDialog`

- A：`src/ui/_guide/_launch.py`:27-95（`_LaunchWaitDialog`：图标 + 两行文案 + 正计时 + 事件泵）
- B：`src/ui/_dialogs/_wait.py`:23-107（`WaitDialog`：文案 + 计时 + `_advance` 推进）
- 相似证据：同「无按钮等待窗 + 秒表 + 定时推进」；差异：A 侧额外带图标与 `Ticker` 泵事件（`_launch.py`:70），B 侧用 `_advance` 自增。
- D 档：D2
- 建议宿主：`src/ui/_dialogs/_wait.py`（A 侧作为「带图标/正计时」变体参数化）
- 置信度：中

#### D10 `_label_of` 与 `_launch.py` 内联同式

- A：`src/ui/_guide/_picker.py`:37-42（`_label_of(code, remark)` → `f"{remark}（{code}）" if remark else code`）
- B：`src/ui/_guide/_launch.py`:36-37（`remark = remark_of(code)` 后内联 `label = f"{remark}（{code}）" if remark else code`）
- 相似证据：字面拼接式完全相同（全角括号、`remark` 真值判空）；A 侧 docstring 明写「列表行与删除确认共用同一套拼法」，B 侧未复用。
- D 档：D1
- 建议宿主：`src/ui/_guide/_picker.py` 的 `_label_of` 提为块内公用（或移入 `_platform_text` 类文案模块），`_launch.py` 改调
- 置信度：高

#### D12 `_sync_flow` 与 `_cache_flow`

- A：`src/ui/_guide/_maintain.py`:35-41（`confirm_popup(SETTLE_TITLE, SYNC_WARNING)` → `run_with_progress(PROGRESS_SYNC, _sync_task)`）
- B：`src/ui/_guide/_maintain.py`:50-56（`confirm_popup(SETTLE_TITLE, CACHE_WARNING)` → `run_with_progress(PROGRESS_CACHE, _cache_task)`）
- 相似证据：同文件同构两段，仅警告正文与任务函数不同；连「取消返回 `[]`」的出口都一样。
- D 档：D1
- 建议宿主：同文件内提一个 `_confirmed_flow(title, warning, message, task, parent)`，两侧各传参数
- 置信度：高

#### D13 `make_clash_button` 与 `make_command_button`

- A：`src/ui/_guide/_conflict.py`:118-125
- B：`src/ui/_guide/_conflict.py`:128-137
- 相似证据：同构：`make_button(label, ButtonStyle.X)` → （B 侧多一步 `_command_lines`）→ `clicked.connect(lambda: _show_conflicts(parent, button, lines))` → return。A 侧 `lines` 为入参，B 侧自算。
- D 档：D1
- 建议宿主：同文件内合成 `_detail_button(parent, lines, label, style)`
- 置信度：中高

#### D17 失败条目换行拼接

- A：`src/ui/_guide/_platform_flow.py`:46（安装失败分支）、`:90`（卸载失败分支）
- B：`src/ui/_guide/_startup.py`:79（启动补装失败）、`src/ui/_guide/_panel.py`:298（保存后补装失败）
- 相似证据：四处同为「`"\n".join(str/ map fail ...)` 拼成 items/notes 再塞进文案模板」；A 侧 46 与 90 连 `str(note) for note in failed` 都同式。
- D 档：D1
- 建议宿主：`src/ui/_guide/_platform_text.py`（已是块内文案拼装模块）
- 置信度：中

### 4.3 跨包/跨层候选（D03、D11、D16、D18–D21）

#### D03 本块两处 closeEvent 保留 vs `_threads.abandon`

- A：`src/ui/_guide/_platform.py`:46, 99-105；`src/ui/_guide/_versions_dialog.py`:39, 96-102（模块级集合 + 关窗时 `add`，`finished` 时 `discard`）
- B：`src/ui/_windows/_controllers/_threads.py`:11, 16-28（`abandon(workers)`：`requestInterruption` → `setParent(None)` → `_ORPHANS.add` → `finished` 自弃 + `deleteLater`）
- 相似证据：同一 Qt 陷阱的两种解法——都在「关窗不杀线程」上用模块级集合兜住；差异：B 侧多 `requestInterruption()` 与 `deleteLater()`，A 侧多「照跑自摘」语义。
- D 档：D2（机制同、语义略异：B 侧主动弃用，A 侧让任务跑完）
- 建议宿主：`src/ui/_windows/_controllers/_threads.py`（`ui` 层已有 `abandon`，`_guide` 可复用并补一个「跑完自摘」开关）
- 置信度：中高

#### D11 `_LaunchWaitDialog._tick` 与 `_PlatformDialog._waiting_text`

- A：`src/ui/_guide/_launch.py`:75-81（`sec = int(time.monotonic() - self._start)` → 文案 `.format(sec=sec)` → `setText`）
- B：`src/ui/_guide/_platform.py`:122-130（同式计算 + `WAIT_CATALOG.format(seconds=...)`）
- 相似证据：同「起窗时刻打点 → 单调钟差取整秒 → 文案模板 → 标签刷新」；差异在秒数入参名与所在文案族（`PickerMessage` vs `PlatformMessage`）。
- D 档：D2（同用途的工具差异小于语义差异，但跨两个文案族，合并需先统一文案归属）
- 建议宿主：`src/ui/_guide/_platform_text.py`（补一个 `elapsed_text(template, start)`）
- 置信度：中

#### D16 三张枚举→文案表

- A：`src/ui/_guide/_platform_text.py`:20（`_SOURCE_TEXT`，`ComponentSource` → 4 条文案）、`:28`（`_ORIGIN_TEXT`，`InstallOrigin` → 3 条文案）、`:84-88`（`version_state_text` 内联的字面 dict，`VersionState` → 3 条文案，**每次调用重建**）
- B：三条互为同构（enum 成员 → `PlatformMessage` 成员），只差 Enum 类与文案族成员
- 相似证据：表驱动、键为枚举、值为消息常量；A 侧两张是模块级常量，第三张在函数体内临时构造。
- D 档：D2（同用途三处可收成一张 `dict[Enum, str]` 注册表 + 一次查表）
- 建议宿主：`src/ui/_guide/_platform_text.py`（把内联那张提为 `_STATE_TEXT` 模块级常量，顺带去掉每次调用重建）
- 置信度：中

#### D18 `claims_of` 的命令推导与 `utils/plugin/_manifest._declared_commands`

- A：`src/ui/_guide/_conflict.py`:89-99（`claims_of` 内 `tuple(command.cmd for section in manifest.declaration.help for command in section.commands)` 构造 `PluginClaim`）
- B：`src/utils/plugin/_manifest.py`:163-169（`_declared_commands(manifest)` 同一段三层推导）+ `:201-204`（对 `manifests` 逐份构造 `PluginClaim`）
- 相似证据：推导式逐 token 对齐（`command.cmd` / `manifest.declaration.help` / `section.commands`），且 B 侧 `PluginClaim(name=..., commands=...)` 构造与本块 `:92` 同形。
- D 档：D3（边界副本：`.importlinter` 契约 `guide-pre-profile-safe` 禁止 `ui._guide` → `utils`，本块无法直接 import `_declared_commands`，故属受层禁约束的复制）
- 建议宿主：`src/system/plugin_roster.py`（`resolve_claims` 已在此，把「命令推导 + 组装 claims」一并上提为公开函数，`_guide` 与 `utils` 双向消费，绕开层禁）
- 置信度：中

#### D19 懒加载门面 `__getattr__` 与符号表

- A：`src/ui/__init__.py`:51-56（`__getattr__`）+ `:9`（`_SYMBOL_MODULES`，15 项）
- B：`src/utils/network/__init__.py`:47-52（`__getattr__`）+ `:11`（`_SYMBOL_MODULES` 同形表）
- 相似证据：函数体 5 行逐字节相同（`_SYMBOL_MODULES.get` → `AttributeError(f"module {__name__!r} has no attribute {name!r}")` → `importlib.import_module(module_path, __name__)` → `getattr`）；符号表同为「名字 → 相对模块路径」dict。
- D 档：D0（函数体精确相同）/ 表结构 D1
- 建议宿主：`src/utils/` 内一个懒导出助手（如 `utils.lazy_export.build_getattr(table, package)`），两个包各留 2 行接线
- 置信度：中高

#### D20 进度窗尺寸常量与 `skin.theme` 尺寸族

- A：`src/ui/_guide/_progress.py`:32（`_LOG_FONT_SIZE = 9`）、`:35`（`_WINDOW_WIDTH = 640`）、`:36`（`_LOG_HEIGHT = 320`）
- B：`skin.theme` 的尺寸族（`GLOBAL` 与各窗尺寸常量，本块消费点见 3.12.1）
- 相似证据：同「字号/窗宽/区高」三类数值常量，A 侧私有硬编码在块内，B 侧集中定义。
- D 档：D2（口径统一问题而非字面复制；数值是否与 theme 中同值需并查 07 块，故不升 D0）
- 建议宿主：`skin.theme`（新增进度窗尺寸分组，块内改引用）
- 置信度：低中

#### D21 `_fallback_font` 与 `_progress.py`:100 内联 `QFont`

- A：`src/ui/_font.py`:24-28（`QFont(FONT.mono_family, size)` + `setStyleHint(Monospace)`）
- B：`src/ui/_guide/_progress.py`:100（`QFont(FONT.mono_family, _LOG_FONT_SIZE)`，未设 style hint、未走 `_font` 模块）
- 相似证据：同一等宽族 + 同构造签名；B 侧绕过了本块自己的字体模块，且丢掉 `Monospace` 提示。
- D 档：D1
- 建议宿主：`src/ui/_font.py`（`fallback_font` 提为公开，`_progress.py` 改调）
- 置信度：中

### 4.4 同文件内派生（D14、D15）

#### D14 New/Edit 的「凭证探测 → 收起或装配」段

- A：`src/ui/_guide/_form.py`:138-142（`NewProfileDialog.__init__`：`super().__init__(NEW_TITLE)` → `_hide_credential()` → 接 `currentIndexChanged`）+ `:210-217`（`spec = credential_of(platform)` → `None` 则 `_hide_credential()` + `_warn(CREDENTIAL_MISSING)` → 否则 `_apply_credential(spec)` + `setFocus`）
- B：`src/ui/_guide/_form.py`:257-270（`EditProfileDialog.__init__`：`super().__init__(EDIT_TITLE)` → 回填三栏 → `platform_of_key(ProfileKey(code))` → `spec = credential_of(...)` → `None` 则 `_hide_credential()` 后返回 → 否则 `_apply_credential(spec)` + `setFocus`）
- 相似证据：同「取 spec → None 收块 → 有则装配并聚焦」；两处出口顺序一致，仅 B 侧无 `_warn`（编辑窗开窗即静默）、A 侧多清空与变更判定。
- D 档：D1
- 建议宿主：`_ProfileFormDialog` 基类补 `_probe_credential(platform, *, warn)`，两侧各一行调用
- 置信度：高

#### D15 New/Edit 的 `_on_ok` 提交段

- A：`src/ui/_guide/_form.py`:219-247（守卫平台 → `spec is None` → `instance_code` → `not code` → `create_profile` / `OSError` → 置 `self.code` → `accept()`）
- B：`src/ui/_guide/_form.py`:278-308（守卫平台（`:274`/`:284` 各查一次）→ `spec is None` → `instance_code` → `not code` → 码变则拒 → `update_profile` / `OSError` → 置 `self.code` → `accept()`）
- 相似证据：同六段骨架，连 `self._warn(PickerMessage.FORM_CREDENTIAL_MISSING)`、`self._warn(spec.invalid)`、`self._warn(PickerMessage.FORM_SAVE_FAIL)`、`self.code = ...; self.accept()` 全部对齐。
- D 档：D1
- 建议宿主：`_ProfileFormDialog` 基类补 `_commit(platform, save)`（`save` 回调区分新建/改写）
- 置信度：中高

### 4.5 D4 — 同字面不同义（5 条，**不并**）

#### D22 `0x0100`：`_ROLE_CODE` 与 `ROLE_MANIFEST`

- A：`src/ui/_guide/_picker.py`:30（`_ROLE_CODE = 0x0100`，注释「Qt.UserRole，列表项挂身份码」）
- B：`src/ui/_guide/_search.py`:27（`ROLE_MANIFEST = 0x0100`，可检索列表项挂清单）
- 相似证据：字面同为 `0x0100` 起的自定义角色值。
- 判定：D4——两侧挂的是不同对象（实例身份码 vs 插件清单），只是都占用 `Qt.UserRole` 起点；各自列表互不相干，数值相同不构成重复。
- 观察：两个角色号族（`_picker.py`:30/31 的 `0x0100/0x0101` 与 `_search.py`:27 的 `0x0100`、`_panel.py`:65/66 的 `0x0101/0x0102`）目前不冲突，但若日后把 picker 列表行塞进面板列表，`0x0100`/`0x0101` 会撞车；建议集中登记角色号。
- 置信度：高（判为不重复）

#### D23 `0x0101`：`_ROLE_REMARK` 与 `_ROLE_LINES`

- A：`src/ui/_guide/_picker.py`:31（`_ROLE_REMARK = 0x0101`，挂备注名）
- B：`src/ui/_guide/_panel.py`:65（`_ROLE_LINES = 0x0101`，挂冲突明细）
- 相似证据：字面同为 `0x0101`。
- 判定：D4——不同列表的不同载荷；同 D22 亦计入「角色号未集中登记」观察。
- 置信度：高（判为不重复）

#### D24 `_label_of`：实例显示名 vs 配置项标题

- A：`src/ui/_guide/_picker.py`:37（`_label_of(code, remark)` → `f"{remark}（{code}）"`，实例显示名）
- B：`src/bot/_managers/_settings.py`:49（`_label_of(schema, item)` → 遍历 `tab.fields` 取 `fld.label`，配置项界面标题）
- 相似证据：同名函数、同「按身份找给人看的名字」语义外壳。
- 判定：D4——A 侧拼字符串，B 侧查 schema 字段；签名与返回语义均不同，非重复。
- 置信度：高（判为不重复）

#### D25 `_Pending`：类型别名 vs 数据类

- A：`src/ui/_guide/_startup.py`:22（`_Pending = tuple[str, list[str], list[str]]`，补装计划条目类型别名）
- B：`finshin/adapter/tg/src/features/album.py`:50（`class _Pending`，`@dataclass(slots=True)` 在途分组）
- 相似证据：同名 `_Pending`，且都表示「待处理的一批东西」。
- 判定：D4——一个是 tuple 别名、一个是带 `items/handler/event/data` 的数据类，分属 `ui/_guide` 与 TG 适配器，无语义交集。
- 置信度：高（判为不重复）

#### D26 `_advance`：秒表跳秒 vs 动画帧轮转

- A：`src/ui/_guide/_platform.py`:91-97（`_advance`，docstring「等待读数跳秒」：停 `_ticker` 或刷 `_waiting_text()`，计时语义）
- B：`src/ui/_dialogs/_wait.py`:72-75（`_advance`，docstring「播放下一帧」：`self._idx` 轮转 `_frames`，动画语义；`_dialogs/_check.py` 亦有同名方法）
- 相似证据：同名内部方法，都由 `Ticker` 驱动（`_wait.py`:69 与本块 `_platform.py`:84 同为 `Ticker(...)`）。
- 判定：D4——名字相同、语义不同（计时刷新 vs 动画帧轮转）；两者都是私有方法，不在定义账总数内，合并无收益。
- 相似证据：同名方法，均为内部方法名，含义不同（任务推进 vs 计时推进）。
- 判定：D4——方法名冲突不影响语义，未跨文件消费，两者不可合并。
- 置信度：高（判为不重复）

### 4.6 D3 边界副本（1 条，记数不并）

已并入 4.3 的 **D18**（`claims_of` 的命令推导 ↔ `utils/plugin/_manifest._declared_commands`）：受 `.importlinter` 契约 `guide-pre-profile-safe`（禁止 `ui._guide` → `utils`）约束，无法在块内直接复用，故按 D3 记账、不判可并；建议宿主上提到 `src/system/plugin_roster.py`（该契约不拦 `system`）。

### 4.7 跨块观察（不计候选）

#### D27 `PROGRESS_SYNC`/`MENU_SYNC` 与 `PROGRESS_CACHE`/`MENU_CACHE` 同值

- A：`PluginMessage.PROGRESS_SYNC`（本块消费点 `src/ui/_guide/_maintain.py`:41）与 `PluginMessage.MENU_SYNC`（`:68`）
- B：`PluginMessage.PROGRESS_CACHE`（`_maintain.py`:56）与 `PluginMessage.MENU_CACHE`（`:70`）
- 证据：两对在 `skin/messages` 里取值相同（均为「同步重建环境」「清理下载缓存」），本块两处分别用作「菜单项文案」与「进度窗标题」。
- 处置：定义在 `skin.messages`（07 块），本块只记消费侧同值事实，交汇总窗与 07 块对齐——这属于**跨块文案冗余**，不是本块内重复，故不计入 26 条候选。
- 置信度：中高

## 五、孤儿候选

口径：除定义文件外**无任何生产消费者**（测试引用不算死码证据，但也不构成生产消费）。本块逐条比对结果：**孤儿 0 条**。

### 5.1 名义孤儿（1 条，有例外理由，不判死码）

| 对象 | 文件:行 | 为何无显式调用 | 处置 |
| :--- | :--- | :--- | :--- |
| `__getattr__` | `src/ui/__init__.py`:51 | 模块协议钩子，由 `from ui import 符号` 的导入语句触发，源码里不存在「调用 `__getattr__`」的表达式；生产侧经 `src/ui/_windows/_dashboard.py`:70-74、`src/bootstrap/_slot.py` 等以门面导入触发 | 保留，非死码 |

其余 37 个跨文件定义均有生产消费者（块内 457 点 + 块外 99 点）。

### 5.2 同文件闭环定义（52 名 / 53 条，按字面口径记账，不判死码）

这批定义只在定义文件内被使用（私有助手、对话框实现类、内部常量、回调协议别名）。按 00 文档口径「同文件私有助手不计调用点」，因此它们不会出现在第三节，但也**不是孤儿**——它们由本文件内的公开入口调用。逐条列出以保证账目不遗漏：

| 文件 | 行 | 对象 | 性质 |
| :--- | ---: | :--- | :--- |
| `src/ui/__init__.py` | 9 | `_SYMBOL_MODULES` | 门面符号表 |
| `src/ui/__init__.py` | 51 | `__getattr__` | 模块协议钩子（5.1） |
| `src/ui/_bridge/_mediator.py` | 15 | `_GUIBridge` | 信号中介实现类（单例 `gui_bridge` 即其唯一实例，见 3.13） |
| `src/ui/_bridge/_signal.py` | 11 | `_SafeSignalInstance` | 描述符实例持有类 |
| `src/ui/_font.py` | 21 | `_FAMILY_CACHE` | 字体族缓存 |
| `src/ui/_font.py` | 24 | `_fallback_font` | 等宽兜底（候选 D21） |
| `src/ui/_font.py` | 31 | `_family_of` | 族名归一 |
| `src/ui/_guide/_conflict.py` | 26 | `_fit_rows` | 行高适配 |
| `src/ui/_guide/_conflict.py` | 38 | `_show_conflicts` | 明细弹窗实现 |
| `src/ui/_guide/_conflict.py` | 104 | `_command_lines` | 命令明细拼装（`make_command_button` 调用） |
| `src/ui/_guide/_form.py` | 31 | `_platform_items` | 平台下拉项表 |
| `src/ui/_guide/_form.py` | 42 | `_ProfileFormDialog` | 新建/编辑共同基类（D14/D15 的宿主） |
| `src/ui/_guide/_launch.py` | 27 | `_LaunchWaitDialog` | 启动等待窗（候选 D09） |
| `src/ui/_guide/_maintain.py` | 26 | `_sync_task` | 同步任务体（`_sync_flow` 调用） |
| `src/ui/_guide/_maintain.py` | 35 | `_sync_flow` | 同步流程（D12） |
| `src/ui/_guide/_maintain.py` | 44 | `_cache_task` | 清缓存任务体 |
| `src/ui/_guide/_maintain.py` | 50 | `_cache_flow` | 清缓存流程（D12） |
| `src/ui/_guide/_panel.py` | 65 | `_ROLE_LINES` | 行角色号（D23） |
| `src/ui/_guide/_panel.py` | 66 | `_ROLE_NAME_TAKEN` | 行角色号 |
| `src/ui/_guide/_panel.py` | 69 | `_status_label` | 行尾状态标签 |
| `src/ui/_guide/_panel.py` | 83 | `_PluginPanelDialog` | 面板对话框实现（`open_panel` 实例化） |
| `src/ui/_guide/_picker.py` | 30 | `_ROLE_CODE` | 行角色号（D22） |
| `src/ui/_guide/_picker.py` | 31 | `_ROLE_REMARK` | 行角色号（D23） |
| `src/ui/_guide/_picker.py` | 34 | `_RUNNING_PROBE_MS` | 重探间隔 |
| `src/ui/_guide/_picker.py` | 37 | `_label_of` | 实例显示名（D10/D24） |
| `src/ui/_guide/_picker.py` | 45 | `_run_sync` | 运行态同步 |
| `src/ui/_guide/_picker.py` | 53 | `_ProfilePickerDialog` | 选档对话框实现（`pick_profile` 实例化） |
| `src/ui/_guide/_platform.py` | 38 | `_SECTIONS` | 面板分区表 |
| `src/ui/_guide/_platform.py` | 46 | `_RUNNING` | 线程保留集合（D02/D03） |
| `src/ui/_guide/_platform.py` | 49 | `_PlatformDialog` | 平台对话框实现（`open_platform_dialog` 实例化） |
| `src/ui/_guide/_platform_flow.py` | 101 | `_report_done` | 收尾回调分发 |
| `src/ui/_guide/_platform_text.py` | 20 | `_SOURCE_TEXT` | 来源文案表（D16） |
| `src/ui/_guide/_platform_text.py` | 28 | `_ORIGIN_TEXT` | 来路文案表（D16） |
| `src/ui/_guide/_popup.py` | 47 | `_box` | 弹窗组装 |
| `src/ui/_guide/_progress.py` | 32 | `_LOG_FONT_SIZE` | 字号常量（D20/D21） |
| `src/ui/_guide/_progress.py` | 35 | `_WINDOW_WIDTH` | 窗宽常量（D20） |
| `src/ui/_guide/_progress.py` | 36 | `_LOG_HEIGHT` | 日志区高（D20） |
| `src/ui/_guide/_progress.py` | 39 | `_LineCallback` | 回调协议别名 |
| `src/ui/_guide/_progress.py` | 42 | `_TaskCallback` | 回调协议别名 |
| `src/ui/_guide/_progress.py` | 45 | `_Task` | 通用线程壳（D06） |
| `src/ui/_guide/_progress.py` | 78 | `_ProgressDialog` | 进度窗实现（`run_with_progress` 实例化） |
| `src/ui/_guide/_search.py` | 22 | `_SCOPE_ALL` | 检索范围常量 |
| `src/ui/_guide/_search.py` | 23 | `_SCOPE_NAME` | 检索范围常量 |
| `src/ui/_guide/_search.py` | 24 | `_SCOPE_CMD` | 检索范围常量 |
| `src/ui/_guide/_search.py` | 30 | `_CMD_MARKS` | 命令名前缀标记表 |
| `src/ui/_guide/_search.py` | 33 | `_matches` | 匹配判定 |
| `src/ui/_guide/_search.py` | 45 | `_cmd_forms` | 命令名归一 |
| `src/ui/_guide/_search.py` | 55 | `_PluginSearch` | 可检索列表实现（`build_searchable_list` 实例化） |
| `src/ui/_guide/_startup.py` | 22 | `_Pending` | 补装条目类型别名（D25） |
| `src/ui/_guide/_startup.py` | 25 | `_collect_missing` | 缺件收集（`settle_runtime` 调用） |
| `src/ui/_guide/_startup.py` | 43 | `_install_missing` | 补装执行（`settle_runtime` 调用） |
| `src/ui/_lifecycle/_app.py` | 17 | `_apply_icon` | 图标装配（`ensure_app` 调用） |

> 计数口径：上表 52 行 + `_RUNNING` 的第二份定义（`src/ui/_guide/_versions_dialog.py`:39，与上表 `_platform.py`:46 同名）＝ 53 条「同文件闭环」定义，与第一章「91 − 38 跨文件 = 53」一致。**这 53 条均不判孤儿。**

### 5.3 结论

- 生产孤儿：**0**
- 名义孤儿：1（`__getattr__`，协议钩子，保留）
- 同文件闭环：53（按 00 口径不记调用点，不判死码）
- 跨文件有消费者：38（块内 457 点 / 块外 99 点）

## 六、本块计数

### 6.1 定义数（91 条，按主类分；与第二节逐条行首类别一致）

| 类别 | 条数 | 成员（文件:行省略前缀路径，均为本块内） |
| :--- | ---: | :--- |
| UI | 28 | `_fit_rows` _conflict.py:26；`_show_conflicts` _conflict.py:38；`_platform_items` _form.py:31；`_ProfileFormDialog` _form.py:42；`NewProfileDialog` _form.py:131；`EditProfileDialog` _form.py:250；`_LaunchWaitDialog` _launch.py:27；`show_launch_wait` _launch.py:97；`_sync_flow` _maintain.py:35；`_cache_flow` _maintain.py:50；`open_maintain_menu` _maintain.py:59；`_PluginPanelDialog` _panel.py:83；`_run_sync` _picker.py:45；`_ProfilePickerDialog` _picker.py:53；`pick_profile` _picker.py:236；`_PlatformDialog` _platform.py:49；`open_platform_dialog` _platform.py:176；`ComponentBlock` _platform_block.py:48；`_report_done` _platform_flow.py:101；`confirm_popup` _popup.py:16；`show_popup` _popup.py:30；`_box` _popup.py:47；`_ProgressDialog` _progress.py:78；`_PluginSearch` _search.py:55；`build_searchable_list` _search.py:119；`VersionsDialog` _versions_dialog.py:42；`_apply_icon` _app.py:17；`ensure_app` _app.py:23 |
| MSG | 14 | `clash_lines` _conflict.py:78；`_command_lines` _conflict.py:104；`_status_label` _panel.py:69；`_label_of` _picker.py:37；`_SECTIONS` _platform.py:38；`_SOURCE_TEXT` _platform_text.py:20；`_ORIGIN_TEXT` _platform_text.py:28；`name_text` :35；`source_text` :46；`origin_text` :54；`version_text` :63；`version_state_text` :79；`row_note` :91；`action_text` :105 |
| TOOL | 13 | `_FAMILY_CACHE` _font.py:21；`_fallback_font` _font.py:24；`_family_of` _font.py:31；`load_font` _font.py:61；`claims_of` _conflict.py:89；`_sync_task` _maintain.py:26；`_cache_task` _maintain.py:44；`install_flow` _platform_flow.py:27；`uninstall_flow` _platform_flow.py:60；`run_with_progress` _progress.py:157；`_matches` _search.py:33；`_cmd_forms` _search.py:45；`_collect_missing` _startup.py:25 |
| CFG | 10 | `MODE_AUTO` _panel.py:61；`MODE_EDIT` _panel.py:62；`_RUNNING_PROBE_MS` _picker.py:34；`_LOG_FONT_SIZE` _progress.py:32；`_WINDOW_WIDTH` _progress.py:35；`_LOG_HEIGHT` _progress.py:36；`_SCOPE_ALL` _search.py:22；`_SCOPE_NAME` :23；`_SCOPE_CMD` :24；`_CMD_MARKS` _search.py:30 |
| TASK | 8 | `CatalogTask` _catalog_task.py:19；`_RUNNING` _platform.py:46；`_Task` _progress.py:45；`_install_missing` _startup.py:43；`_RUNNING` _versions_dialog.py:39；`VersionsTask` _versions_task.py:18；`pump_events` _app.py:36；`Ticker` _ticker.py:13 |
| TYPE | 8 | `_ROLE_LINES` _panel.py:65；`_ROLE_NAME_TAKEN` _panel.py:66；`_ROLE_CODE` _picker.py:30；`_ROLE_REMARK` _picker.py:31；`_LineCallback` _progress.py:39；`_TaskCallback` _progress.py:42；`ROLE_MANIFEST` _search.py:27；`_Pending` _startup.py:22 |
| OTHER | 6 | `_SYMBOL_MODULES` `src/ui/__init__.py`:9；`__getattr__` :51；`_GUIBridge` _mediator.py:15；`gui_bridge` _mediator.py:82；`_SafeSignalInstance` _signal.py:11；`SafeSignal` _signal.py:47 |
| BTN | 2 | `make_clash_button` _conflict.py:118；`make_command_button` _conflict.py:128 |
| PLUGIN | 2 | `open_panel` _panel.py:304；`settle_runtime` _startup.py:57 |
| EX / LOG / PATH / MIGRATE | 0 | 本块不定义异常类、日志函数、路径常量、迁移表——这些全部从 `exceptions`/`services`/`system`/`finshin_sdk` 消费（EX 10 点、LOG 5 点、PATH 4 点见第三节） |

> 91 条合计与第二节定义账逐行核对一致；分类为「一个定义只归一个主类」，故 `_RUNNING` 两条、`_LOG_*` 三条各自单列而不并类。

### 6.2 调用点数（457 点，按主类分）

| 类别 | 点数 | 主要来源 |
| :--- | ---: | :--- |
| MSG | 140 | `PlatformMessage` 50、`PluginMessage` 42、`PickerMessage` 32、`DialogMessage` 5、块内文案函数 11 |
| UI | 123 | `skin.theme` 61、`skin.qss` 8、`ui._primitives` 25、`ui._lifecycle.ensure_app` 8、块内 UI 消费 21 |
| TOOL | 68 | `services` 47、`system` 6、`finshin_sdk.domain.platform_of_key` 3、块内流程 12 |
| BTN | 40 | `make_button` 18、`ButtonStyle` 18、`ButtonSize` 2、块内按钮工厂 2 |
| TYPE | 33 | 枚举成员与 DTO 引用（`PlatformCode` 5、`VersionState` 5、`ComponentSource` 5、`ComponentBucket` 4、`ProfileKey` 3、`InstallOrigin` 3、`ROLE_MANIFEST` 3、`ClosePolicy` 2、其余 3） |
| OTHER | 21 | `SafeSignal` 描述符 21 |
| EX | 10 | 字体异常 6、`describe_error` 2、`VersionError` 1、`NetworkError` 1 |
| PLUGIN | 7 | `BUNDLED_PLUGINS` 3、`resolve_claims` 2、`is_plugin_enabled` 1、`open_panel` 1 |
| LOG | 5 | `log_ops` 5 |
| TASK | 4 | `Ticker` 2、`CatalogTask` 1、`VersionsTask` 1 |
| PATH | 4 | `APP_ICON_PATH` 2、`state_path_of` 2 |
| CFG | 2 | `MODE_EDIT` 1、`StateKeys` 1 |
| **合计** | **457** | 131 个被调对象；块外另有 99 点、12 个对象、18 个文件 |

### 6.3 候选与孤儿

- 重复候选 26：D0 2（D01/D19）、D1 9（D02/D04/D10/D12/D13/D14/D15/D17/D21）、D2 9（D03/D05/D06/D07/D08/D09/D11/D16/D20）、D3 1（D18）、D4 5（D22–D26，不并）；另 1 条跨块观察 D27。D02 逐条为 D1，本节原写 D0 3／D1 8 有误，汇总窗按第一节与 4.1 判定修正。
- 孤儿 0（名义 1：`__getattr__`）。

### 6.4 观察项（不判、交汇总窗）

1. **角色号未集中登记**：`0x0100` 由 `_picker._ROLE_CODE` 与 `_search.ROLE_MANIFEST` 双占；`0x0101` 由 `_picker._ROLE_REMARK` 与 `_panel._ROLE_LINES` 双占。今日不冲突（列表互不相干），但无中央登记表，见 D22/D23。建议在 `skin.theme.ObjectName` 同族下补一份「行角色号」登记。
2. **进度窗尺寸绕开 `skin.theme`**：`_LOG_FONT_SIZE=9`、`_WINDOW_WIDTH=640`、`_LOG_HEIGHT=320` 硬编码在 `_progress.py`:32-36，其余窗口尺寸全部走 `skin.theme`（D20）。字号还被 `_progress.py`:100 直接塞进 `QFont`，绕开 `_font` 模块（D21）。
3. **两套门面机制并存**：`src/ui/_bridge/__init__.py`、`src/ui/_guide/__init__.py`、`src/ui/_lifecycle/__init__.py` 是纯转发式（`from ._x import y`），而 `src/ui/__init__.py` 与 `src/utils/network/__init__.py` 是懒加载式（`__getattr__` + 符号表）。同一仓库两种门面写法，且懒加载式的函数体精确重复（D19）。
4. **日志惯例分叉**：本块 5 处全用 `services.subprocess_ops.log_ops`，0 处 `get_logger`；`src/ui` 其余子包（`_windows`/`_dialogs`）多用 `get_logger`。本块任务线程把「给人看的失败行」与「给运维的原文」分开两条通道，属有意设计，但与整体惯例不一致，交汇总窗判断是否统一。
5. **`PluginMessage.PROGRESS_RUNTIME`（「正在结算插件依赖」）被两条流程共用**：`src/ui/_guide/_startup.py`:70（启动补装）与 `_panel.py`:292（保存后补装）。同标题同语义，可接受；若两处将来分化成不同阶段，需要拆文案。
6. **`_install_button(blocked: str)` 用空串真值判灰**：`src/ui/_guide/_platform_block.py`:157 `button.setEnabled(release is not None and not blocked)`，`blocked` 为 `str` 而非 `bool`；语义靠空串约定，非空即挡住。建议改 `blocked: bool | None` 或显式 `bool(blocked)`，以免以后传入带空白的字符串。
7. **异常携带用户文案**：`src/ui/_guide/_panel.py`:312 `raise ValueError(PluginMessage.PANEL_NEED_CODE)`，异常 message 直接是 UI 文案；调用方若按 message 展示则 UI 与异常耦合，若仅按异常判型则文案多余。列观察，不硬判。
8. **`EditProfileDialog._on_ok` 重复取平台**：`src/ui/_guide/_form.py`:274 与 `:284` 两次 `platform_of_key(ProfileKey(self._code))`，中间无状态变更；属冗余计算，可并成一次（与 D15 合并时顺手消掉）。
9. **`version_state_text` 每次调用重建 dict**：`src/ui/_guide/_platform_text.py`:84-88 的字面 dict 在函数体内构造，与同文件两张模块级文案表口径不一致（D16 建议一并上提）。
10. **`ui.__init__` 门面指向 `_windows`**：符号表 15 项里 5 项（`create_gui`/`BotGUI`/`BaseController`/`SettingsController`/`ShutdownController`）落在 `_windows`（03 块）。`ui` 顶层门面直接暴露窗口层实现类，使 `bootstrap` 得以 `from ui import create_gui`；属设计选择，但与 `.importlinter` 分层精神（`ui` 对外应是稳定面）存在张力，交 03 块与汇总窗评估。
11. **`_font.load_font` 块外仅一处消费**：`src/ui/_windows/_dashboard.py`:70, 74。其余 UI 窗口均未走统一字体注册，靠样式表族名；本块字体模块的注册能力实际只服务仪表盘。

### 6.5 未覆盖与口径声明

- 测试目录（`devtools/tests/**`、`finshin/sdk/tests/**`、`finshin/adapter/tg/tests/**`）仅用于校验「测试引用不算生产消费」，不进入任何计数。
- 方法级重复（如 D26 的 `_advance`、D11 的 `_tick`/`_waiting_text`）按 00 口径不进定义总数与调用总数，只在候选节写出两侧文件:行。
- 本块 3 个纯转发 `__init__.py` 不计定义（00 文档「纯转发门面不计」），只记观察 3。
- 第三节「块外消费」99 点中包含 `ui` 层级内（`_windows`/`_dialogs`）与 `bot`/`bootstrap` 的消费，统一标注为「块外」，用于区分「块内跨文件」的 457 点。
- 全部行号为本轮 `ast` + 现读结果；`__pycache__`、生成物、二进制不计。
