状态：待施工

# 07 块调查：skin 与 data

只读普查，窗口 07。口径照 `00-统计方案.md`：定义只归一类，调用只记「本文件用了另一份本地文件定义的对象」，标准库/第三方/import 行/类型注解/同文件私有助手不算，测试不算生产消费。

## 一、范围与基数

- 扫到文件 43 只（`src/skin/**/*.py` 29 只、`src/data/**/*.py` 14 只），排除 `__pycache__`，行数合计 3478。
- 顶层 class/def/async def 与模块级可复用绑定 179 条；文案类成员另按「每个成员各记一行」计 331 条（`ToolbarKey` 6 个成员按枚举惯例并入类行，不单列）。定义账合计 **510 行**。
- 跨文件使用点 **1213 处**：skin 主题 754（含 21 处令牌类实例化，即 `theme/__init__.py` 造单例）、skin 文案成员 392、skin QSS 构件 53（含 8 处 `Qss(...)` 转型调用）、data 层 14（另有 4 处 `apply` 经 `module.apply` 动态分发，属静态不可达，单列在第三节但不计入 1213）。
- 计数单位：一个引用表达式记 1 处。`类.成员` 归到成员行（枚举成员并入类行）；类名单独出现记到类行；`Qss(...)` 计为 1 处调用；注解里的引用不计（`Repositories`、`WindowTheme` 这类只作注解者标「仅注解」）。
- 未覆盖项：① `devtools/tests/**`、`finshin/*/tests/**` 的测试引用只作旁证，不计调用；② 本块定义的字段级使用（如 `SETTINGS_DIALOG.tab_min_width`）只在调用账里按「令牌」整体记，不逐个字段入账；③ 消费端文件多在他块（`src/ui/**`、`src/bot/**`、`src/services/**`、`src/utils/**`、`src/bootstrap/**`），其定义不由本块记账；④ `skin` 下无 `.qss`/`.css` 外部样式文件，样式全在 Python f-string 内；⑤ 本块无 `if __name__` 块、无生成物。

## 二、定义账

类型列：class/def/async def/const/enum/alias。公开度：名字不带下划线为公开，带下划线为私有。「同/跨文件」列取值：`跨文件(n)` 表示有 n 处跨文件使用点（与第三节逐条对应）、`跨文件（仅注解，不计）` 只被类型注解引用、`经成员取用（见成员行）` 该类仅作命名空间（枚举成员已并入类行，文案类成员各有独立行）、`同文件` 只在本文件被消费、`无消费（孤儿）` 见第五节。

### 2.1 `src/skin/theme`（55 行）

| 类别 | 对象 | 文件:行 | 类型 | 公开度 | 同/跨文件 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| BTN | ButtonStyle | src/skin/theme/_buttons.py:10 | enum | 公开 | 跨文件(72) | 8 成员：btn_primary/btn_danger/btn_neutral/btn_outline/btn_delete/btn_reset/btn_conflict/btn_command；成员值即 objectName 主干 |
| BTN | ButtonSize | src/skin/theme/_buttons.py:26 | enum | 公开 | 跨文件(25) | 4 成员：small/standard/large/compact；值作 objectName 后缀 |
| BTN | _FIXED_SHAPED | src/skin/theme/_buttons.py:39 | const | 私有 | 同文件 | 自带尺寸的用途词集合（RESET/CONFLICT/COMMAND），仅 button_object_name 用 |
| BTN | button_object_name | src/skin/theme/_buttons.py:44 | def | 公开 | 跨文件(3) | 拼 objectName；qss/_buttons.py:213,246 与 ui/_primitives/_factory.py:25 调用 |
| UI | ObjectName | src/skin/theme/_names.py:10 | enum | 公开 | 跨文件(59) | 25 成员；QSS 选择器与 setObjectName 两端共用，全仓无同字面硬写副本（正向单源） |
| UI | _PaletteTheme | src/skin/theme/_palette.py:10 | class | 私有 | 同文件 | 21 个颜色/圆角字段；仅 PALETTE 实例化 |
| UI | PALETTE | src/skin/theme/_palette.py:35 | const | 公开 | 跨文件(114) | 跨层调色板单例；qss 4 只文件与 ui 3 处消费 |
| UI | WindowTheme | src/skin/theme/_global.py:16 | class | 公开 | 跨文件(1) | 窗标题/宽高/最小宽高；theme/__init__.py:46 实例化，另被 ui/_windows/_main_window.py 作注解 |
| UI | GlobalTheme | src/skin/theme/_global.py:27 | class | 公开 | 跨文件(1) | 圆角/步进/勾选框边长 + 代理 MiscMessage.ALREADY_RUNNING |
| UI | FontTheme | src/skin/theme/_global.py:40 | class | 公开 | 跨文件(1) | 字体路径取自 system.profile_env；被 ui/_windows/_dashboard.py、_main_window.py 作注解，无实例化外消费 |
| UI | BodyTheme | src/skin/theme/_global.py:50 | class | 公开 | 跨文件(1) | 主窗底色/选中色，字段多为 PALETTE 代理 |
| UI | ToolbarTheme | src/skin/theme/_global.py:63 | class | 公开 | 跨文件(1) | 工具栏底色与分割线 |
| UI | ScrollbarTheme | src/skin/theme/_global.py:72 | class | 公开 | 跨文件(1) | 滚动条 9 字段；`#555555`/`#777777` 为硬写色值（见候选 24） |
| UI | PickerTheme | src/skin/theme/_guide.py:10 | class | 公开 | 跨文件(1) | 选窗 4 字段 |
| UI | FormTheme | src/skin/theme/_guide.py:20 | class | 公开 | 跨文件(1) | 表单窗 4 字段 |
| UI | PanelTheme | src/skin/theme/_guide.py:30 | class | 公开 | 跨文件(1) | 插件面板 15 字段，含列宽与行高 |
| UI | GuideFieldTheme | src/skin/theme/_guide.py:53 | class | 公开 | 跨文件(1) | 输入控件留白 2 字段；qss/_guide.py 4 处消费 |
| UI | LaunchTheme | src/skin/theme/_guide.py:61 | class | 公开 | 跨文件(1) | 启动提示卡 5 字段 |
| UI | SettingsDialogTheme | src/skin/theme/_settings.py:14 | class | 公开 | 跨文件(1) | 配置弹窗 50+ 字段，文案字段全为 DialogMessage 代理；`tab_bg="#2D2D2D"` 与 PALETTE 同值（候选 23） |
| UI | SettingsListTheme | src/skin/theme/_settings.py:119 | class | 公开 | 跨文件(1) | 列表项字段；次要色组未写类型注解（观察项）；`item_border_color="#3C3C3C"` 与 PALETTE.list_bg 同值 |
| UI | _PENDING_COLOR | src/skin/theme/_dialogs.py:19 | const | 私有 | 同文件 | 五态等待色 `#808080`；与 SettingsDialogTheme.pending_color 同名不同值（D4） |
| UI | _CHECKING_COLOR | src/skin/theme/_dialogs.py:20 | const | 私有 | 同文件 | 五态检测中色 |
| UI | _OK_COLOR | src/skin/theme/_dialogs.py:21 | const | 私有 | 同文件 | 五态通过色 `#4EC97B` |
| UI | _SKIP_COLOR | src/skin/theme/_dialogs.py:22 | const | 私有 | 同文件 | 与 _OK_COLOR 同值，注释声明「一处一源」（D4） |
| UI | _FAIL_COLOR | src/skin/theme/_dialogs.py:23 | const | 私有 | 同文件 | 五态异常色 `#F44E4E`；diag/check/change/link 四窗共用 |
| UI | ShutdownDialogTheme | src/skin/theme/_dialogs.py:27 | class | 公开 | 跨文件(1) | 退出拦截窗；`#2b2b2b`/`#ffffff` 与 LinkDialogTheme 同值（候选 9） |
| UI | FiveStateDialogTheme | src/skin/theme/_dialogs.py:52 | class | 公开 | 跨文件（仅注解，不计） | 五态表基类；仅 ui/_dialogs/_table.py 作类型注解与 CheckDialogTheme 继承，无属性取用 |
| UI | CheckDialogTheme | src/skin/theme/_dialogs.py:79 | class | 公开 | 跨文件(1) | 检查进度窗；spinner_frames/tick_ms 与 WaitDialogTheme 同值（候选 4） |
| UI | WaitDialogTheme | src/skin/theme/_dialogs.py:110 | class | 公开 | 跨文件(1) | 忙碌等待窗；ok_mark/fail_mark 硬写 ✓/✗（候选 17） |
| UI | NoticeDialogTheme | src/skin/theme/_dialogs.py:137 | class | 公开 | 跨文件(1) | 通知窗；title 与 file_title 同取 NOTICE_TITLE（候选 6） |
| UI | ReleaseNotesDialogTheme | src/skin/theme/_dialogs.py:166 | class | 公开 | 跨文件(1) | 版本变化窗尺寸与文案 |
| UI | LinkDialogTheme | src/skin/theme/_dialogs.py:189 | class | 公开 | 跨文件(1) | 断连计时窗；底色/文字色与退出窗同值 |
| UI | ChangeDialogTheme | src/skin/theme/_dialogs.py:218 | class | 公开 | 跨文件(1) | 变更确认窗；diff_del/diff_add 代理 _FAIL_COLOR/_OK_COLOR |
| UI | PlatformDialogTheme | src/skin/theme/_dialogs.py:251 | class | 公开 | 跨文件(1) | 平台组件面板；title 代理 PlatformMessage.TITLE |
| UI | WINDOW | src/skin/theme/__init__.py:46 | const | 公开 | 跨文件(5) | WindowTheme() 单例；bootstrap/_slot.py、bot/_main.py 消费 |
| UI | FONT | src/skin/theme/__init__.py:47 | const | 公开 | 跨文件(3) | FontTheme() 单例 |
| UI | GLOBAL | src/skin/theme/__init__.py:48 | const | 公开 | 跨文件(18) | GlobalTheme() 单例；圆角为主 |
| UI | BODY | src/skin/theme/__init__.py:49 | const | 公开 | 跨文件(43) | BodyTheme() 单例；qss 中复用最多之一 |
| UI | TOOLBAR | src/skin/theme/__init__.py:50 | const | 公开 | 跨文件(12) | ToolbarTheme() 单例 |
| UI | SCROLLBAR | src/skin/theme/__init__.py:51 | const | 公开 | 跨文件(16) | ScrollbarTheme() 单例 |
| UI | SETTINGS_DIALOG | src/skin/theme/__init__.py:54 | const | 公开 | 跨文件(148) | 本块被引最多令牌；qss 与 ui 弹窗两侧 |
| UI | LIST_DIALOG | src/skin/theme/__init__.py:55 | const | 公开 | 跨文件(17) | SettingsListTheme() 单例 |
| UI | SHUTDOWN_DIALOG | src/skin/theme/__init__.py:56 | const | 公开 | 跨文件(13) | 退出拦截窗令牌 |
| UI | CHANGE_DIALOG | src/skin/theme/__init__.py:57 | const | 公开 | 跨文件(26) | 变更确认窗令牌 |
| UI | CHECK_DIALOG | src/skin/theme/__init__.py:58 | const | 公开 | 跨文件(24) | 检查窗令牌 |
| UI | WAIT_DIALOG | src/skin/theme/__init__.py:59 | const | 公开 | 跨文件(16) | 等待窗令牌 |
| UI | NOTICE_DIALOG | src/skin/theme/__init__.py:60 | const | 公开 | 跨文件(27) | 通知窗令牌 |
| UI | PLATFORM_DIALOG | src/skin/theme/__init__.py:61 | const | 公开 | 跨文件(13) | 平台组件面板令牌 |
| UI | RELEASE_NOTES_DIALOG | src/skin/theme/__init__.py:62 | const | 公开 | 跨文件(16) | 版本变化窗令牌 |
| UI | LINK_DIALOG | src/skin/theme/__init__.py:63 | const | 公开 | 跨文件(16) | 断连计时窗令牌 |
| UI | PICKER | src/skin/theme/__init__.py:66 | const | 公开 | 跨文件(4) | 引导选窗令牌 |
| UI | FORM | src/skin/theme/__init__.py:67 | const | 公开 | 跨文件(4) | 引导表单窗令牌 |
| UI | PANEL | src/skin/theme/__init__.py:68 | const | 公开 | 跨文件(28) | 插件面板令牌；qss 与 ui/_guide 两处 |
| UI | GUIDE_FIELD | src/skin/theme/__init__.py:69 | const | 公开 | 跨文件(6) | 输入留白令牌；只 qss/_guide.py 消费 |
| UI | LAUNCH | src/skin/theme/__init__.py:70 | const | 公开 | 跨文件(5) | 启动提示卡令牌 |

### 2.2 `src/skin/messages`（342 行）

| 类别 | 对象 | 文件:行 | 类型 | 公开度 | 同/跨文件 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MSG | CatalogMessage | src/skin/messages/_catalog.py:4 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | BROKEN | src/skin/messages/_catalog.py:11 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 整份目录读不出内容时的说明行 |
| MSG | SDK_MISSING | src/skin/messages/_catalog.py:14 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 目录里没有接口包那一段时的说明行 |
| MSG | NOT_A_ROW | src/skin/messages/_catalog.py:17 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 条目行不是表时的说明行 |
| MSG | NO_NAME | src/skin/messages/_catalog.py:20 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 条目行没写分发名时的点名替身 |
| MSG | ITEM_REJECTED | src/skin/messages/_catalog.py:23 | const | 公开 | 跨文件(3) | services/adapter_catalog.py 点名某只发行件坏在哪一步的说明行 |
| MSG | MISS_FIELD | src/skin/messages/_catalog.py:26 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 必填键缺失或空值的原因句 |
| MSG | BAD_SHA | src/skin/messages/_catalog.py:29 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 指纹串形态不对的原因句 |
| MSG | BAD_URL | src/skin/messages/_catalog.py:32 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 下载地址形态不对的原因句 |
| MSG | PLATFORM_UNKNOWN | src/skin/messages/_catalog.py:35 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 平台码为空时的说明行 |
| MSG | PLATFORM_DUP | src/skin/messages/_catalog.py:38 | const | 公开 | 跨文件(1) | services/adapter_catalog.py 同一平台码出现第二行时的说明行 |
| MSG | BAD_FILE_NAME | src/skin/messages/_catalog.py:41 | const | 公开 | 跨文件(1) | services/env_setup/_wheel_fetch.py 直链末段取不出 w |
| MSG | FETCH_FAILED | src/skin/messages/_catalog.py:44 | const | 公开 | 跨文件(1) | services/env_setup/_wheel_fetch.py 某个源取不到件时的 |
| MSG | SHA_MISMATCH | src/skin/messages/_catalog.py:47 | const | 公开 | 跨文件(1) | services/env_setup/_wheel_fetch.py 落盘件与目录指纹不 |
| MSG | WRITE_FAILED | src/skin/messages/_catalog.py:50 | const | 公开 | 跨文件(1) | services/env_setup/_wheel_fetch.py 写不进盘时的原因句 |
| MSG | INSTALL_FAILED | src/skin/messages/_catalog.py:53 | const | 公开 | 跨文件(3) | services/env_setup/_wheel_install.py 某只 whee |
| MSG | CheckMessage | src/skin/messages/_check.py:6 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | ROW_LOCAL | src/skin/messages/_check.py:14 | const | 公开 | 跨文件(2) | 两轮表格的表尾行名 |
| MSG | ROW_ADVICE | src/skin/messages/_check.py:15 | const | 公开 | 跨文件(1) | 两轮表格的表尾行名 |
| MSG | VIA_DIRECT | src/skin/messages/_check.py:18 | const | 公开 | 跨文件(1) | 链路状态里的直连称谓 |
| MSG | SKIP | src/skin/messages/_check.py:21 | const | 公开 | 跨文件(1) | 未被单独探测的通道行绿色带过（前级已通/定案陪跑） |
| MSG | REACH | src/skin/messages/_check.py:24 | const | 公开 | 跨文件(1) | 通道行成败句模板与两态 |
| MSG | REACH_OK | src/skin/messages/_check.py:25 | const | 公开 | 跨文件(1) | 通道行成败句模板与两态 |
| MSG | REACH_FAIL | src/skin/messages/_check.py:26 | const | 公开 | 跨文件(1) | 通道行成败句模板与两态 |
| MSG | ADVICE_OK | src/skin/messages/_check.py:29 | const | 公开 | 跨文件(2) | 结论行成功句——两轮同款 |
| MSG | VERIFIED_OK | src/skin/messages/_check.py:32 | const | 公开 | 跨文件(1) | ui/_dialogs/_check.py 验证回调原地转绿的短句 |
| MSG | SELF_CRASH | src/skin/messages/_check.py:35 | const | 公开 | 跨文件(3) | 检查自身异常兜底句，原文与堆栈只进日志 |
| MSG | WEB_PAGE_EMPTY | src/skin/messages/_check.py:38 | const | 公开 | 跨文件(1) | utils/check/_advice.py 网页正文洗不出文字时的行上提示，原文只进日 |
| MSG | COUNTDOWN | src/skin/messages/_check.py:41 | const | 公开 | 跨文件(1) | ui/_dialogs/_table.py 进行中行独立计时后缀（已测秒/预算秒） |
| MSG | VERIFY_LOCAL_OK | src/skin/messages/_check.py:44 | const | 公开 | 跨文件(1) | 本地配置行——类型校验全过 |
| MSG | VERIFY_LOCAL_FAIL | src/skin/messages/_check.py:47 | const | 公开 | 跨文件(1) | 本地配置行——存在本地校验失败项，明细靠字段标红承载 |
| MSG | VERIFY_ADVICE_FAIL | src/skin/messages/_check.py:50 | const | 公开 | 跨文件(1) | 结论行失败汇总——表格走 HTML 渲染，多行明细会被吞，只留一句计数 |
| MSG | TOKEN_FATAL | src/skin/messages/_check.py:53 | const | 公开 | 跨文件(1) | bot/_managers token 探测失败的致命弹窗，确认后退出重开选窗编辑 |
| MSG | VERIFY_START | src/skin/messages/_check.py:58 | const | 公开 | 跨文件(2) | 校验发起（reason 为 启动/保存/复验），debug 级，出窗即已说明在校验 |
| MSG | LOCAL_ONLY | src/skin/messages/_check.py:61 | const | 公开 | 无消费（孤儿） | 免测轮的收尾句，未发探测包故不记用时（面板可见） |
| MSG | REASON_STARTUP | src/skin/messages/_check.py:64 | const | 公开 | 跨文件(1) | VERIFY_START 的三个触发原因 |
| MSG | REASON_SAVE | src/skin/messages/_check.py:65 | const | 公开 | 跨文件(1) | VERIFY_START 的三个触发原因 |
| MSG | REASON_RECHECK | src/skin/messages/_check.py:66 | const | 公开 | 无消费（孤儿） | VERIFY_START 的三个触发原因 |
| MSG | RETRY_HEAD | src/skin/messages/_check.py:69 | const | 公开 | 跨文件(4) | bot/_managers/_settings.py 与 utils/check/_di |
| MSG | READY_COST | src/skin/messages/_check.py:72 | const | 公开 | 跨文件(1) | bot/_main.py 主窗就绪时的启动用时反馈（面板可见，等待有回音） |
| MSG | ROUND_COST | src/skin/messages/_check.py:75 | const | 公开 | 跨文件(1) | 联网轮收尾的整轮用时（面板可见，免测轮一个包没发不记用时） |
| MSG | FAIL | src/skin/messages/_check.py:78 | const | 公开 | 跨文件(1) | 字段级失败的日志句 |
| MSG | WRITTEN | src/skin/messages/_check.py:81 | const | 公开 | 无消费（孤儿） | 校验通过后的真正落盘（文案避"配置"与结果词，归 💾） |
| MSG | WRITE_FAILED | src/skin/messages/_check.py:84 | const | 公开 | 跨文件(1) | 落盘失败的面板日志与提示（面板与日志同一句） |
| MSG | CONFIG_APPLY_FAILED | src/skin/messages/_check.py:87 | const | 公开 | 跨文件(3) | 配置已写盘但订阅应用失败，留待关闭面板重试 |
| MSG | NOT_READY | src/skin/messages/_check.py:92 | const | 公开 | 跨文件(1) | 配置与诊断入口未就绪时的门控提示 |
| MSG | STARTUP_BUSY | src/skin/messages/_check.py:95 | const | 公开 | 跨文件(1) | 面板单行日志：启动校验未出结论时点诊断的拦截 |
| MSG | BUSY | src/skin/messages/_check.py:98 | const | 公开 | 跨文件(4) | 面板单行日志：他轮在途时开新轮的拦截（唯一窗互斥守卫） |
| MSG | VERIFY_ABORTED | src/skin/messages/_check.py:101 | const | 公开 | 跨文件(1) | 面板单行日志：保存流点"取消"，候选作废未落盘 |
| MSG | VERIFY_STOPPED | src/skin/messages/_check.py:104 | const | 公开 | 跨文件(1) | 复验流点"取消"，无候选，仅中止后台轮 |
| MSG | ConfigMessage | src/skin/messages/_config.py:4 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | REQUIRED_MARK | src/skin/messages/_config.py:11 | const | 公开 | 跨文件(3) | utils/config/_validator.py 必填项缺键或留空文案 |
| MSG | LIST_EDIT_TEXT | src/skin/messages/_config.py:14 | const | 公开 | 跨文件(1) | ui/_dialogs/_settings/_list_widget.py 列表入口与增 |
| MSG | LIST_EDIT_TIP | src/skin/messages/_config.py:15 | const | 公开 | 跨文件(1) | ui/_dialogs/_settings/_list_widget.py 列表入口与增 |
| MSG | LIST_ADD_TEXT | src/skin/messages/_config.py:16 | const | 公开 | 跨文件(1) | ui/_dialogs/_settings/_list_widget.py 列表入口与增 |
| MSG | LIST_DEL_TEXT | src/skin/messages/_config.py:17 | const | 公开 | 跨文件(1) | ui/_dialogs/_settings/_list_widget.py 列表入口与增 |
| MSG | DialogMessage | src/skin/messages/_dialog.py:6 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | SETUP_TITLE | src/skin/messages/_dialog.py:14 | const | 公开 | 跨文件(2) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_TIP | src/skin/messages/_dialog.py:15 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_VERIFIED_OK | src/skin/messages/_dialog.py:16 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_ALL_PASSED | src/skin/messages/_dialog.py:17 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_RECHECK_OK | src/skin/messages/_dialog.py:18 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_RESET | src/skin/messages/_dialog.py:19 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_RESET_ICON | src/skin/messages/_dialog.py:20 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_SAVE_SOURCE | src/skin/messages/_dialog.py:21 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_SOURCE_SAVED | src/skin/messages/_dialog.py:22 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETUP_DISCARD | src/skin/messages/_dialog.py:23 | const | 公开 | 跨文件(1) | skin/theme/_settings.py 配置编辑弹窗的文案字段 |
| MSG | SETTINGS_SIGNAL_SOURCE_DONE | src/skin/messages/_dialog.py:26 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| MSG | SETTINGS_SIGNAL_FINISH | src/skin/messages/_dialog.py:27 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| MSG | SETUP_NO_CHANGE | src/skin/messages/_dialog.py:28 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| MSG | SETUP_DISCARDED | src/skin/messages/_dialog.py:29 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| MSG | SETUP_UNSAVED | src/skin/messages/_dialog.py:30 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| MSG | SETUP_EXIT_UNFINISHED | src/skin/messages/_dialog.py:31 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| MSG | SETUP_EXIT_UNSAVED | src/skin/messages/_dialog.py:32 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| BTN | BTN_RETURN | src/skin/messages/_dialog.py:33 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| BTN | BTN_DISCARD | src/skin/messages/_dialog.py:34 | const | 公开 | 跨文件(1) | 保存与关闭流程直读的提示 |
| MSG | SETUP_FILE_PREVIEW_TITLE | src/skin/messages/_dialog.py:37 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_PREVIEW | src/skin/messages/_dialog.py:38 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_EDIT | src/skin/messages/_dialog.py:39 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_OPEN_FILE | src/skin/messages/_dialog.py:40 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_OPEN_FILE_TIP | src/skin/messages/_dialog.py:41 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_OPEN_DIR_FAIL | src/skin/messages/_dialog.py:44 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_CREATE_FAIL | src/skin/messages/_dialog.py:45 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_READ_FAIL | src/skin/messages/_dialog.py:46 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_EDITOR_TITLE | src/skin/messages/_dialog.py:47 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_EDITOR_TIP | src/skin/messages/_dialog.py:48 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_USE_TEMPLATE | src/skin/messages/_dialog.py:49 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_NO_TEMPLATE | src/skin/messages/_dialog.py:50 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_NO_CHANGE | src/skin/messages/_dialog.py:51 | const | 公开 | 跨文件(1) | 文件型配置项入口行、预览窗与正文编辑窗 |
| MSG | SETUP_FILE_RESOLVE_TITLE | src/skin/messages/_dialog.py:54 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_RESOLVE_TEXT | src/skin/messages/_dialog.py:55 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_RESOLVE_USE | src/skin/messages/_dialog.py:56 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_RESOLVE_BACK | src/skin/messages/_dialog.py:57 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_RESOLVE_CONFIRM_TEXT | src/skin/messages/_dialog.py:58 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_RESOLVE_SAME | src/skin/messages/_dialog.py:59 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_RESOLVE_SKIP | src/skin/messages/_dialog.py:60 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_RESOLVE_EXPAND | src/skin/messages/_dialog.py:61 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_RESOLVE_COLLAPSE | src/skin/messages/_dialog.py:62 | const | 公开 | 跨文件(1) | 文件型配置项正文拍板窗 |
| MSG | SETUP_FILE_LABEL_SAVED | src/skin/messages/_dialog.py:65 | const | 公开 | 跨文件(1) | 拍板窗栏名，兼作「已生效」提示里的来源词 |
| MSG | SETUP_FILE_LABEL_ACTIVE | src/skin/messages/_dialog.py:66 | const | 公开 | 跨文件(1) | 拍板窗栏名，兼作「已生效」提示里的来源词 |
| MSG | SETUP_FILE_LABEL_FILE | src/skin/messages/_dialog.py:67 | const | 公开 | 跨文件(2) | 拍板窗栏名，兼作「已生效」提示里的来源词 |
| MSG | SETUP_FILE_LABEL_EDITED | src/skin/messages/_dialog.py:68 | const | 公开 | 跨文件(1) | 拍板窗栏名，兼作「已生效」提示里的来源词 |
| MSG | SETUP_FILE_LABEL_TEMPLATE | src/skin/messages/_dialog.py:69 | const | 公开 | 跨文件(2) | 拍板窗栏名，兼作「已生效」提示里的来源词 |
| MSG | FILE_APPLIED | src/skin/messages/_dialog.py:72 | const | 公开 | 跨文件(1) | 文件型配置项落盘后的「已生效」提示 |
| MSG | FILES_APPLIED | src/skin/messages/_dialog.py:75 | const | 公开 | 跨文件(1) | 启动复核攒到最后的汇总，{lines} 一行一项「字段名：来源」 |
| BTN | BTN_CANCEL | src/skin/messages/_dialog.py:78 | const | 公开 | 跨文件(4) | 主窗弹窗与引导期选窗共用的按钮字段 |
| BTN | BTN_CLOSE | src/skin/messages/_dialog.py:79 | const | 公开 | 跨文件(2) | 主窗弹窗与引导期选窗共用的按钮字段 |
| BTN | BTN_SAVE | src/skin/messages/_dialog.py:80 | const | 公开 | 跨文件(1) | 主窗弹窗与引导期选窗共用的按钮字段 |
| BTN | BTN_EXIT | src/skin/messages/_dialog.py:81 | const | 公开 | 跨文件(1) | 主窗弹窗与引导期选窗共用的按钮字段 |
| BTN | BTN_DONE | src/skin/messages/_dialog.py:82 | const | 公开 | 跨文件(1) | 主窗弹窗与引导期选窗共用的按钮字段 |
| BTN | BTN_CLOSE_PANEL | src/skin/messages/_dialog.py:83 | const | 公开 | 跨文件(2) | 主窗弹窗与引导期选窗共用的按钮字段 |
| BTN | BTN_CONFIRM | src/skin/messages/_dialog.py:84 | const | 公开 | 跨文件(2) | 主窗弹窗与引导期选窗共用的按钮字段 |
| BTN | BTN_VALIDATING | src/skin/messages/_dialog.py:85 | const | 公开 | 跨文件(1) | 主窗弹窗与引导期选窗共用的按钮字段 |
| MSG | SHUTDOWN_TITLE | src/skin/messages/_dialog.py:88 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 退出拦截弹窗的文案字段 |
| MSG | SHUTDOWN_MSG | src/skin/messages/_dialog.py:89 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 退出拦截弹窗的文案字段 |
| MSG | NOTICE_TITLE | src/skin/messages/_dialog.py:92 | const | 公开 | 跨文件(2) | 通知弹窗的文案字段，主题令牌与引导期弹窗两侧都取这一份 |
| MSG | NOTICE_OK | src/skin/messages/_dialog.py:93 | const | 公开 | 跨文件(5) | 通知弹窗的文案字段，主题令牌与引导期弹窗两侧都取这一份 |
| MSG | NOTICE_FATAL_TITLE | src/skin/messages/_dialog.py:94 | const | 公开 | 跨文件(1) | 通知弹窗的文案字段，主题令牌与引导期弹窗两侧都取这一份 |
| MSG | NOTICE_FATAL_HEAD | src/skin/messages/_dialog.py:95 | const | 公开 | 跨文件(1) | 通知弹窗的文案字段，主题令牌与引导期弹窗两侧都取这一份 |
| MSG | NOTICE_FATAL_OK | src/skin/messages/_dialog.py:96 | const | 公开 | 跨文件(1) | 通知弹窗的文案字段，主题令牌与引导期弹窗两侧都取这一份 |
| MSG | CONFIRM_YES | src/skin/messages/_dialog.py:99 | const | 公开 | 跨文件(1) | ui._guide._popup 二次确认窗的两只按钮 |
| MSG | CONFIRM_NO | src/skin/messages/_dialog.py:100 | const | 公开 | 跨文件(1) | ui._guide._popup 二次确认窗的两只按钮 |
| MSG | FILE_APPLY | src/skin/messages/_dialog.py:103 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 文件模板对账弹窗的文案字段 |
| MSG | FILE_KEEP | src/skin/messages/_dialog.py:104 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 文件模板对账弹窗的文案字段 |
| MSG | RELEASE_NOTES_TITLE | src/skin/messages/_dialog.py:107 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 版本变化弹窗的文案字段 |
| MSG | RELEASE_NOTES_LOADING | src/skin/messages/_dialog.py:108 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 版本变化弹窗的文案字段 |
| MSG | RELEASE_NOTES_READY | src/skin/messages/_dialog.py:109 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 版本变化弹窗的文案字段 |
| MSG | WAIT_TITLE | src/skin/messages/_dialog.py:112 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 忙碌等待弹窗的文案字段 |
| MSG | CHECK_VERIFY_TITLE | src/skin/messages/_dialog.py:115 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的校验轮字段 |
| MSG | CHECK_VERIFY_HEAD | src/skin/messages/_dialog.py:116 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的校验轮字段 |
| MSG | CHECK_VERIFY_HEAD_PASS | src/skin/messages/_dialog.py:117 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的校验轮字段 |
| MSG | CHECK_VERIFY_HEAD_FAIL | src/skin/messages/_dialog.py:118 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的校验轮字段 |
| MSG | CHECK_DIAG_TITLE | src/skin/messages/_dialog.py:121 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的诊断轮字段 |
| MSG | CHECK_DIAG_HEAD | src/skin/messages/_dialog.py:122 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的诊断轮字段 |
| MSG | CHECK_DIAG_HEAD_PASS | src/skin/messages/_dialog.py:123 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的诊断轮字段 |
| MSG | CHECK_DIAG_HEAD_FAIL | src/skin/messages/_dialog.py:124 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的诊断轮字段 |
| MSG | CHECK_PROBE_TITLE | src/skin/messages/_dialog.py:127 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的来源检测轮字段 |
| MSG | CHECK_PROBE_HEAD | src/skin/messages/_dialog.py:128 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的来源检测轮字段 |
| MSG | CHECK_PROBE_HEAD_PASS | src/skin/messages/_dialog.py:129 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 检查进度窗的来源检测轮字段 |
| MSG | CHECK_PROBE_HEAD_FAIL | src/skin/messages/_dialog.py:130 | const | 公开 | 跨文件(2) | skin/theme/_dialogs.py 检查进度窗的来源检测轮字段 |
| MSG | MARK_PENDING | src/skin/messages/_dialog.py:133 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 诊断窗与校验窗共用基类的符号字段 |
| MSG | MARK_CHECKING | src/skin/messages/_dialog.py:134 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 诊断窗与校验窗共用基类的符号字段 |
| MSG | MARK_OK | src/skin/messages/_dialog.py:135 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 诊断窗与校验窗共用基类的符号字段 |
| MSG | MARK_SKIP | src/skin/messages/_dialog.py:136 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 诊断窗与校验窗共用基类的符号字段 |
| MSG | MARK_FAIL | src/skin/messages/_dialog.py:137 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 诊断窗与校验窗共用基类的符号字段 |
| MSG | CHANGE_TITLE | src/skin/messages/_dialog.py:140 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 配置变更二次确认弹窗的文案字段 |
| MSG | CHANGE_TIP | src/skin/messages/_dialog.py:141 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 配置变更二次确认弹窗的文案字段 |
| MSG | CHANGE_COL_KEY | src/skin/messages/_dialog.py:142 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 配置变更二次确认弹窗的文案字段 |
| MSG | CHANGE_COL_ORI | src/skin/messages/_dialog.py:143 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 配置变更二次确认弹窗的文案字段 |
| MSG | CHANGE_COL_MOD | src/skin/messages/_dialog.py:144 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 配置变更二次确认弹窗的文案字段 |
| MSG | CHANGE_RETURN | src/skin/messages/_dialog.py:145 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 配置变更二次确认弹窗的文案字段 |
| MSG | CHANGE_CONFIRM | src/skin/messages/_dialog.py:146 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 配置变更二次确认弹窗的文案字段 |
| MSG | LINK_TITLE | src/skin/messages/_dialog.py:149 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 断连计时弹窗的文案字段 |
| MSG | LINK_HEAD | src/skin/messages/_dialog.py:150 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 断连计时弹窗的文案字段 |
| MSG | LINK_ELAPSED | src/skin/messages/_dialog.py:151 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 断连计时弹窗的文案字段 |
| MSG | LINK_RETRIES | src/skin/messages/_dialog.py:152 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 断连计时弹窗的文案字段 |
| MSG | LINK_MUTE | src/skin/messages/_dialog.py:153 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 断连计时弹窗的文案字段 |
| MSG | EngineMessage | src/skin/messages/_engine.py:4 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | CREATING | src/skin/messages/_engine.py:11 | const | 公开 | 跨文件(1) | bot/_managers/_service.py 构建适配器前 |
| MSG | STARTING | src/skin/messages/_engine.py:14 | const | 公开 | 跨文件(1) | bot/_service.py 拉起服务线程前 |
| MSG | STARTED | src/skin/messages/_engine.py:17 | const | 公开 | 跨文件(1) | bot/_managers/_service.py 服务线程就绪后的收尾行 |
| MSG | ALREADY_RUNNING | src/skin/messages/_engine.py:20 | const | 公开 | 跨文件(1) | bot/_service.py 重复启动的拦截行 |
| MSG | STOPPING | src/skin/messages/_engine.py:23 | const | 公开 | 跨文件(1) | bot/_managers/_service.py 停旧服务前的面板行 |
| MSG | RESTARTING | src/skin/messages/_engine.py:26 | const | 公开 | 跨文件(1) | ui/_dialogs/_restart.py 热重启等待窗正文 |
| MSG | POLLING_START | src/skin/messages/_engine.py:29 | const | 公开 | 跨文件(1) | bot/_service.py 轮询任务开场行 |
| MSG | POLLING_CANCELLED | src/skin/messages/_engine.py:32 | const | 公开 | 跨文件(1) | bot/_service.py 轮询被外部取消行 |
| MSG | PLUGINS_DONE | src/skin/messages/_engine.py:35 | const | 公开 | 跨文件(1) | bot/_managers/_service.py 插件注册结算行 |
| MSG | PLUGIN_OK | src/skin/messages/_engine.py:38 | const | 公开 | 跨文件(1) | bot/_managers/_service.py 逐插件成功行，module 为插件导 |
| MSG | PLUGIN_FAIL | src/skin/messages/_engine.py:41 | const | 公开 | 跨文件(1) | bot/_managers/_service.py 逐插件失败行，reason 取自插件 |
| MSG | TASK_FAULT | src/skin/messages/_engine.py:44 | const | 公开 | 跨文件(1) | bot/_managers/_service.py 任务派发报错行，kind 为任务类型 |
| MSG | TASK_LEDGER_FAULT | src/skin/messages/_engine.py:47 | const | 公开 | 跨文件(1) | bot/_managers/_service.py 任务状态账写失败行，kind 为任务 |
| MSG | DOWN | src/skin/messages/_engine.py:50 | const | 公开 | 跨文件(1) | utils/network/_link.py 断连周期首行，n 为连续失败次数、chan |
| MSG | RETRYING | src/skin/messages/_engine.py:53 | const | 公开 | 跨文件(1) | utils/network/_link.py 重连进度行，span 为面板时长短串、n  |
| MSG | RECOVERED | src/skin/messages/_engine.py:56 | const | 公开 | 跨文件(1) | utils/network/_link.py 断连周期收尾行，span 为面板时长短串、 |
| MSG | BLOCK_MUTED | src/skin/messages/_engine.py:59 | const | 公开 | 跨文件(1) | ui/_windows/_link_watcher.py 压住计时窗的三种原因 |
| MSG | BLOCK_DISMISSED | src/skin/messages/_engine.py:60 | const | 公开 | 跨文件(1) | ui/_windows/_link_watcher.py 压住计时窗的三种原因 |
| MSG | BLOCK_ROUND_OPEN | src/skin/messages/_engine.py:61 | const | 公开 | 跨文件(1) | ui/_windows/_link_watcher.py 压住计时窗的三种原因 |
| BTN | ToolbarKey | src/skin/messages/_misc.py:10 | enum | 公开 | 跨文件（仅注解，不计） | 6 成员：settings/diagnose/log/release_notes/clear/shutdown；成员值即按钮键，工具栏表与控制器共用 |
| MSG | SETTINGS | src/skin/messages/_misc.py:16 | const | 公开 | 跨文件(2) |  |
| MSG | DIAGNOSE | src/skin/messages/_misc.py:17 | const | 公开 | 跨文件(1) |  |
| MSG | LOG | src/skin/messages/_misc.py:18 | const | 公开 | 跨文件(1) |  |
| MSG | RELEASE_NOTES | src/skin/messages/_misc.py:19 | const | 公开 | 跨文件(1) |  |
| MSG | CLEAR | src/skin/messages/_misc.py:20 | const | 公开 | 跨文件(2) |  |
| MSG | SHUTDOWN | src/skin/messages/_misc.py:21 | const | 公开 | 跨文件(5) |  |
| MSG | MiscMessage | src/skin/messages/_misc.py:24 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | STARTUP_FAIL_HINT | src/skin/messages/_misc.py:31 | const | 公开 | 跨文件(1) | bot/_main.py 启动失败那两弹窗的正文，调用链另落调试日志 |
| MSG | STARTUP_CRASH | src/skin/messages/_misc.py:34 | const | 公开 | 跨文件(1) | bootstrap 引导层最后兜底的原生弹窗正文，日志器还没挂上，屏幕是唯一出口 |
| MSG | GUARD_EXEC_ERROR | src/skin/messages/_misc.py:37 | const | 公开 | 跨文件(1) | bot/error_guard.py 与界面控制器包的报错正文 |
| MSG | OPEN_LOGS_FAIL | src/skin/messages/_misc.py:38 | const | 公开 | 跨文件(1) | bot/error_guard.py 与界面控制器包的报错正文 |
| MSG | UNKNOWN_ERROR | src/skin/messages/_misc.py:39 | const | 公开 | 跨文件(1) | bot/error_guard.py 与界面控制器包的报错正文 |
| MSG | ENTRY_SETTINGS | src/skin/messages/_misc.py:42 | const | 公开 | 跨文件(1) | 功能入口名：工具栏按钮与它打开的窗口标题共用一词 |
| MSG | ENTRY_DIAGNOSE | src/skin/messages/_misc.py:43 | const | 公开 | 跨文件(1) | 功能入口名：工具栏按钮与它打开的窗口标题共用一词 |
| MSG | ENTRY_NOTES | src/skin/messages/_misc.py:44 | const | 公开 | 跨文件(1) | 功能入口名：工具栏按钮与它打开的窗口标题共用一词 |
| BTN | BTN_EDIT | src/skin/messages/_misc.py:47 | const | 公开 | 跨文件(2) | 只作按钮文案，不挂窗口标题 |
| BTN | BTN_CLEAR | src/skin/messages/_misc.py:48 | const | 公开 | 同文件 | 只作按钮文案，不挂窗口标题 |
| BTN | BTN_LOG | src/skin/messages/_misc.py:49 | const | 公开 | 同文件 | 只作按钮文案，不挂窗口标题 |
| BTN | BTN_SHUTDOWN | src/skin/messages/_misc.py:50 | const | 公开 | 同文件 | 只作按钮文案，不挂窗口标题 |
| MSG | ALREADY_RUNNING | src/skin/messages/_misc.py:53 | const | 公开 | 跨文件(1) | bootstrap 单实例冲突弹窗 |
| MSG | FILE_OUTDATED | src/skin/messages/_misc.py:56 | const | 公开 | 跨文件(1) | ui/_dialogs/_file 模板对账判不出未改动时的一键覆盖弹窗正文 |
| MSG | FILE_APPLY_FAIL | src/skin/messages/_misc.py:63 | const | 公开 | 跨文件(1) | ui/_dialogs/_file 一键覆盖失败时弹窗 |
| BTN | TOOLBAR_BUTTONS | src/skin/messages/_misc.py:66 | table | 公开 | 跨文件(1) | ui/_windows/_assembly.py 主窗口工具栏（文案, 按钮键），顺序即 |
| MSG | PickerMessage | src/skin/messages/_picker.py:6 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | TITLE | src/skin/messages/_picker.py:14 | const | 公开 | 跨文件(3) | ui._guide 选择窗、启动提示卡与引导期弹窗标题 |
| MSG | HINT | src/skin/messages/_picker.py:15 | const | 公开 | 跨文件(1) | ui._guide 选择窗、启动提示卡与引导期弹窗标题 |
| MSG | DELETE_CONFIRM | src/skin/messages/_picker.py:16 | const | 公开 | 跨文件(1) | ui._guide 选择窗、启动提示卡与引导期弹窗标题 |
| MSG | DELETE_FAIL | src/skin/messages/_picker.py:17 | const | 公开 | 跨文件(1) | ui._guide 选择窗、启动提示卡与引导期弹窗标题 |
| MSG | RUNNING | src/skin/messages/_picker.py:20 | const | 公开 | 跨文件(1) | ui._guide._picker 实例在跑时编辑、删除与插件设置的拦截提示 |
| MSG | BUSY | src/skin/messages/_picker.py:23 | const | 公开 | 跨文件(1) | bootstrap._slot 引导锁被占弹窗 |
| MSG | LAUNCHING | src/skin/messages/_picker.py:26 | const | 公开 | 跨文件(1) | ui._guide._launch 启动提示卡正文 |
| MSG | LAUNCHING_ELAPSED | src/skin/messages/_picker.py:29 | const | 公开 | 跨文件(1) | ui._guide._launch 提示卡正计时行 |
| BTN | BTN_NEW | src/skin/messages/_picker.py:32 | const | 公开 | 跨文件(1) | ui._guide._picker 窗底部按钮行 |
| BTN | BTN_EDIT | src/skin/messages/_picker.py:33 | const | 公开 | 跨文件(1) | ui._guide._picker 窗底部按钮行 |
| BTN | BTN_DELETE | src/skin/messages/_picker.py:34 | const | 公开 | 跨文件(1) | ui._guide._picker 窗底部按钮行 |
| BTN | BTN_START | src/skin/messages/_picker.py:35 | const | 公开 | 跨文件(1) | ui._guide._picker 窗底部按钮行 |
| BTN | BTN_PLUGINS | src/skin/messages/_picker.py:36 | const | 公开 | 跨文件(1) | ui._guide._picker 窗底部按钮行 |
| BTN | BTN_SYNC | src/skin/messages/_picker.py:37 | const | 公开 | 跨文件(1) | ui._guide._picker 窗底部按钮行 |
| BTN | BTN_OK | src/skin/messages/_picker.py:38 | const | 公开 | 跨文件(1) | ui._guide._picker 窗底部按钮行 |
| MSG | FORM_REMARK_LABEL | src/skin/messages/_picker.py:41 | const | 公开 | 跨文件(1) | ui._guide._form 新建与编辑共用的表单 |
| MSG | FORM_OWNER_LABEL | src/skin/messages/_picker.py:42 | const | 公开 | 跨文件(1) | ui._guide._form 新建与编辑共用的表单 |
| MSG | FORM_CREDENTIAL_MISSING | src/skin/messages/_picker.py:43 | const | 公开 | 跨文件(3) | ui._guide._form 新建与编辑共用的表单 |
| MSG | FORM_SAVE_FAIL | src/skin/messages/_picker.py:46 | const | 公开 | 跨文件(2) | ui._guide._form 新建与编辑共用的表单 |
| MSG | NEW_TITLE | src/skin/messages/_picker.py:49 | const | 公开 | 跨文件(1) | ui._guide._form 新建窗 |
| MSG | NEW_PLATFORM_LABEL | src/skin/messages/_picker.py:50 | const | 公开 | 跨文件(1) | ui._guide._form 新建窗 |
| MSG | NEW_PLATFORM_PLACEHOLDER | src/skin/messages/_picker.py:51 | const | 公开 | 跨文件(1) | ui._guide._form 新建窗 |
| MSG | NEW_NEED_PLATFORM | src/skin/messages/_picker.py:52 | const | 公开 | 跨文件(1) | ui._guide._form 新建窗 |
| MSG | PLATFORM_NAMES | src/skin/messages/_picker.py:55 | const | 公开 | 跨文件(1) | ui._guide._form 平台下拉项的显示名，按平台码取，没登记的显平台码 |
| MSG | NEW_NEED_ADAPTER | src/skin/messages/_picker.py:56 | const | 公开 | 跨文件(1) | ui._guide._form 平台下拉项的显示名，按平台码取，没登记的显平台码 |
| MSG | EDIT_TITLE | src/skin/messages/_picker.py:59 | const | 公开 | 跨文件(1) | ui._guide._form 编辑窗 |
| MSG | EDIT_PLATFORM_UNKNOWN | src/skin/messages/_picker.py:60 | const | 公开 | 跨文件(2) | ui._guide._form 编辑窗 |
| MSG | EDIT_CODE_FIXED | src/skin/messages/_picker.py:61 | const | 公开 | 跨文件(1) | ui._guide._form 编辑窗 |
| MSG | PlatformMessage | src/skin/messages/_platform.py:4 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | TITLE | src/skin/messages/_platform.py:13 | const | 公开 | 跨文件(1) | skin.theme 平台组件面板的窗名与弹窗标题 |
| MSG | HEAD_LOCAL | src/skin/messages/_platform.py:16 | const | 公开 | 跨文件(1) | ui._guide._platform 三档的段名，按此次序排 |
| MSG | HEAD_UPGRADABLE | src/skin/messages/_platform.py:17 | const | 公开 | 跨文件(1) | ui._guide._platform 三档的段名，按此次序排 |
| MSG | HEAD_ONLINE | src/skin/messages/_platform.py:18 | const | 公开 | 跨文件(1) | ui._guide._platform 三档的段名，按此次序排 |
| MSG | SOURCE_TREE_INSTALLED | src/skin/messages/_platform.py:21 | const | 公开 | 跨文件(1) | ui._guide._platform_block 来源行的四种取值 |
| MSG | SOURCE_TREE_ONLY | src/skin/messages/_platform.py:22 | const | 公开 | 跨文件(1) | ui._guide._platform_block 来源行的四种取值 |
| MSG | SOURCE_NONE | src/skin/messages/_platform.py:23 | const | 公开 | 跨文件(1) | ui._guide._platform_block 来源行的四种取值 |
| MSG | LOCAL_INSTALLED | src/skin/messages/_platform.py:26 | const | 公开 | 跨文件(1) | ui._guide._platform_block 来源行写那一句 |
| MSG | LABEL_ORIGIN | src/skin/messages/_platform.py:29 | const | 公开 | 跨文件(1) | ui._guide._platform_block 来路行的三种取值 |
| MSG | ORIGIN_WHEEL | src/skin/messages/_platform.py:30 | const | 公开 | 跨文件(1) | ui._guide._platform_block 来路行的三种取值 |
| MSG | ORIGIN_CATALOG | src/skin/messages/_platform.py:31 | const | 公开 | 跨文件(1) | ui._guide._platform_block 来路行的三种取值 |
| MSG | ORIGIN_TREE | src/skin/messages/_platform.py:32 | const | 公开 | 跨文件(1) | ui._guide._platform_block 来路行的三种取值 |
| MSG | LABEL_SOURCE | src/skin/messages/_platform.py:35 | const | 公开 | 跨文件(1) | ui._guide._platform_block 每行的栏名 |
| MSG | LABEL_VERSION | src/skin/messages/_platform.py:36 | const | 公开 | 跨文件(2) | ui._guide._platform_block 每行的栏名 |
| MSG | LABEL_DEPS | src/skin/messages/_platform.py:37 | const | 公开 | 跨文件(1) | ui._guide._platform_block 每行的栏名 |
| MSG | LABEL_ACTION | src/skin/messages/_platform.py:38 | const | 公开 | 跨文件(1) | ui._guide._platform_block 每行的栏名 |
| MSG | NAME_SDK | src/skin/messages/_platform.py:41 | const | 公开 | 跨文件(1) | ui._guide._platform_block 每块首行的组件名，两类都接发行件名 |
| MSG | NAME_ADAPTER | src/skin/messages/_platform.py:42 | const | 公开 | 跨文件(1) | ui._guide._platform_block 每块首行的组件名，两类都接发行件名 |
| MSG | LINE_VERSIONS | src/skin/messages/_platform.py:45 | const | 公开 | 跨文件(1) | ui._guide._platform_block 版本行正文 |
| MSG | LINE_VERSIONS_ABSENT | src/skin/messages/_platform.py:46 | const | 公开 | 跨文件(1) | ui._guide._platform_block 版本行正文 |
| MSG | LINE_ABSENT | src/skin/messages/_platform.py:47 | const | 公开 | 跨文件(1) | ui._guide._platform_block 版本行正文 |
| MSG | REQUIRES_NONE | src/skin/messages/_platform.py:50 | const | 公开 | 跨文件(1) | services.env_setup.platform_state 接口包要求行五态，行 |
| MSG | REQUIRES_NO_SDK | src/skin/messages/_platform.py:51 | const | 公开 | 跨文件(1) | services.env_setup.platform_state 接口包要求行五态，行 |
| MSG | REQUIRES_MET | src/skin/messages/_platform.py:52 | const | 公开 | 跨文件(1) | services.env_setup.platform_state 接口包要求行五态，行 |
| MSG | REQUIRES_GAP | src/skin/messages/_platform.py:53 | const | 公开 | 跨文件(1) | services.env_setup.platform_state 接口包要求行五态，行 |
| MSG | REQUIRES_UNREADABLE | src/skin/messages/_platform.py:54 | const | 公开 | 跨文件(1) | services.env_setup.platform_state 接口包要求行五态，行 |
| MSG | NEED_SDK_INSTALL | src/skin/messages/_platform.py:57 | const | 公开 | 跨文件(1) | services.env_setup.platform_state 适配器那颗置灰时那句 |
| MSG | NEED_SDK_UPDATE | src/skin/messages/_platform.py:58 | const | 公开 | 跨文件(1) | services.env_setup.platform_state 适配器那颗置灰时那句 |
| MSG | SDK_TOO_NEW | src/skin/messages/_platform.py:59 | const | 公开 | 跨文件(1) | services.env_setup.platform_state 适配器那颗置灰时那句 |
| BTN | BTN_INSTALL | src/skin/messages/_platform.py:62 | const | 公开 | 跨文件(1) | ui._guide._platform_block 动作栏两态 |
| BTN | BTN_APPLY | src/skin/messages/_platform.py:63 | const | 公开 | 跨文件(1) | ui._guide._platform_block 动作栏两态 |
| BTN | BTN_OTHER_VERSIONS | src/skin/messages/_platform.py:66 | const | 公开 | 跨文件(1) | ui._guide._platform_block 每只组件那颗版本窗按钮 |
| MSG | VERSIONS_TITLE | src/skin/messages/_platform.py:69 | const | 公开 | 跨文件(1) | ui._guide._versions_dialog 窗名与底部那颗安装钮 |
| BTN | BTN_INSTALL_THIS | src/skin/messages/_platform.py:70 | const | 公开 | 跨文件(2) | ui._guide._versions_dialog 窗名与底部那颗安装钮 |
| BTN | BTN_CANNOT_INSTALL | src/skin/messages/_platform.py:71 | const | 公开 | 跨文件(3) | ui._guide._versions_dialog 窗名与底部那颗安装钮 |
| MSG | WAIT_VERSIONS | src/skin/messages/_platform.py:74 | const | 公开 | 跨文件(1) | ui._guide._versions_dialog 取数中的状态行与取不到时那一行 |
| MSG | VERSIONS_FETCH_FAILED | src/skin/messages/_platform.py:75 | const | 公开 | 跨文件(2) | ui._guide._versions_dialog 取数中的状态行与取不到时那一行 |
| MSG | VERSION_CURRENT | src/skin/messages/_platform.py:78 | const | 公开 | 跨文件(1) | ui._guide._versions_dialog 左清单每版的状态 |
| MSG | VERSION_LOCAL | src/skin/messages/_platform.py:79 | const | 公开 | 跨文件(1) | ui._guide._versions_dialog 左清单每版的状态 |
| MSG | VERSION_NETWORK | src/skin/messages/_platform.py:80 | const | 公开 | 跨文件(1) | ui._guide._versions_dialog 左清单每版的状态 |
| BTN | BTN_UPDATE_ALL | src/skin/messages/_platform.py:83 | const | 公开 | 跨文件(1) | ui._guide._platform 底部一键与目录拒收段的行名 |
| MSG | REJECTS_HEAD | src/skin/messages/_platform.py:84 | const | 公开 | 跨文件(1) | ui._guide._platform 底部一键与目录拒收段的行名 |
| MSG | WAIT_CATALOG | src/skin/messages/_platform.py:87 | const | 公开 | 跨文件(1) | ui._guide._platform 取数中的状态行 |
| MSG | WAIT_INSTALL | src/skin/messages/_platform.py:90 | const | 公开 | 跨文件(1) | ui._guide._platform_flow 装卸的进度窗标题 |
| MSG | WAIT_REMOVE | src/skin/messages/_platform.py:91 | const | 公开 | 跨文件(1) | ui._guide._platform_flow 装卸的进度窗标题 |
| MSG | APPLY_MISMATCH | src/skin/messages/_platform.py:94 | const | 公开 | 跨文件(1) | services.env_setup._wheel_install 装完复核版本对不上 |
| MSG | INSTALL_SDK_GAP | src/skin/messages/_platform.py:97 | const | 公开 | 跨文件(1) | services.env_setup.platform_apply 这一版要的接口包本机 |
| MSG | INSTALL_SDK_ABSENT | src/skin/messages/_platform.py:98 | const | 公开 | 跨文件(1) | services.env_setup.platform_apply 这一版要的接口包本机 |
| MSG | FETCH_FAILED | src/skin/messages/_platform.py:101 | const | 公开 | 跨文件(2) | ui._guide._catalog_task 目录读不出时的那一行状态 |
| MSG | INSTALL_DONE | src/skin/messages/_platform.py:104 | const | 公开 | 跨文件(1) | ui._guide._platform_flow 装完后的结果文案 |
| MSG | INSTALL_PART_FAIL | src/skin/messages/_platform.py:105 | const | 公开 | 跨文件(1) | ui._guide._platform_flow 装完后的结果文案 |
| MSG | INSTALL_BLANK | src/skin/messages/_platform.py:106 | const | 公开 | 跨文件(1) | ui._guide._platform_flow 装完后的结果文案 |
| BTN | BTN_UNINSTALL | src/skin/messages/_platform.py:109 | const | 公开 | 跨文件(1) | ui._guide._platform_block 已装包那一行的卸载按钮 |
| MSG | UNINSTALL_ASK | src/skin/messages/_platform.py:112 | const | 公开 | 跨文件(1) | ui._guide._platform_flow 卸载前的确认与拦路文案 |
| MSG | UNINSTALL_BLOCKED | src/skin/messages/_platform.py:115 | const | 公开 | 跨文件(1) | ui._guide._platform_flow 卸载前的确认与拦路文案 |
| MSG | UNINSTALL_DONE | src/skin/messages/_platform.py:116 | const | 公开 | 跨文件(1) | ui._guide._platform_flow 卸载前的确认与拦路文案 |
| MSG | REMOVE_FAILED | src/skin/messages/_platform.py:119 | const | 公开 | 跨文件(2) | services.env_setup.deps_install 逐只点名的卸不掉那句 |
| MSG | PluginMessage | src/skin/messages/_plugin.py:6 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | TITLE | src/skin/messages/_plugin.py:13 | const | 公开 | 跨文件(1) | ui._guide._panel 窗口标题 |
| MSG | ROW_BUNDLED | src/skin/messages/_plugin.py:16 | const | 公开 | 跨文件(1) | ui._guide._panel 随包行勾选位替代文字 |
| BTN | BTN_CONFLICT | src/skin/messages/_plugin.py:19 | const | 公开 | 跨文件(2) | ui._guide._panel 命令被抢行的勾选位按钮与明细行 |
| BTN | BTN_DUP_NAME | src/skin/messages/_plugin.py:22 | const | 公开 | 跨文件(1) | ui._guide._panel 重名行的勾选位按钮 |
| MSG | CONFLICT_NAME | src/skin/messages/_plugin.py:23 | const | 公开 | 跨文件(1) | ui._guide._panel 重名行的勾选位按钮 |
| MSG | CONFLICT_TAKEN | src/skin/messages/_plugin.py:24 | const | 公开 | 跨文件(1) | ui._guide._panel 重名行的勾选位按钮 |
| MSG | STATUS_INSTALLED | src/skin/messages/_plugin.py:27 | const | 公开 | 跨文件(1) | ui._guide._panel 行尾状态标签 |
| MSG | STATUS_MISSING | src/skin/messages/_plugin.py:28 | const | 公开 | 跨文件(1) | ui._guide._panel 行尾状态标签 |
| MSG | STATUS_DEV_SKIP | src/skin/messages/_plugin.py:29 | const | 公开 | 跨文件(1) | ui._guide._panel 行尾状态标签 |
| BTN | BTN_COMMAND | src/skin/messages/_plugin.py:32 | const | 公开 | 跨文件(1) | ui._guide._panel 行尾看命令按钮与明细行 |
| MSG | COMMAND_LINE | src/skin/messages/_plugin.py:33 | const | 公开 | 跨文件(1) | ui._guide._panel 行尾看命令按钮与明细行 |
| MSG | COMMAND_NONE | src/skin/messages/_plugin.py:34 | const | 公开 | 跨文件(1) | ui._guide._panel 行尾看命令按钮与明细行 |
| MSG | SEARCH_PLACEHOLDER | src/skin/messages/_plugin.py:37 | const | 公开 | 跨文件(1) | ui._guide._search 搜索行占位、筛选档与空命中提示 |
| MSG | SEARCH_SCOPE_ALL | src/skin/messages/_plugin.py:38 | const | 公开 | 跨文件(1) | ui._guide._search 搜索行占位、筛选档与空命中提示 |
| MSG | SEARCH_SCOPE_NAME | src/skin/messages/_plugin.py:39 | const | 公开 | 跨文件(1) | ui._guide._search 搜索行占位、筛选档与空命中提示 |
| MSG | SEARCH_SCOPE_CMD | src/skin/messages/_plugin.py:40 | const | 公开 | 跨文件(1) | ui._guide._search 搜索行占位、筛选档与空命中提示 |
| MSG | SEARCH_EMPTY | src/skin/messages/_plugin.py:41 | const | 公开 | 跨文件(1) | ui._guide._search 搜索行占位、筛选档与空命中提示 |
| MSG | PANEL_NEED_CODE | src/skin/messages/_plugin.py:44 | const | 公开 | 跨文件(1) | ui._guide._panel 空身份码防呆 |
| MSG | PROGRESS_RUNTIME | src/skin/messages/_plugin.py:47 | const | 公开 | 跨文件(2) | ui._guide._startup 启动结算进度窗标题 |
| MSG | STAGE_COMPILE | src/skin/messages/_plugin.py:50 | const | 公开 | 跨文件(1) | services.env_setup.deps_install 同步两阶段提示行 |
| MSG | STAGE_SYNC | src/skin/messages/_plugin.py:51 | const | 公开 | 跨文件(1) | services.env_setup.deps_install 同步两阶段提示行 |
| MSG | STARTUP_INSTALL | src/skin/messages/_plugin.py:54 | const | 公开 | 跨文件(1) | ui._guide._startup 启动结算逐插件安装行 |
| MSG | SETTLE_TITLE | src/skin/messages/_plugin.py:57 | const | 公开 | 跨文件(4) | ui._guide._startup 结算失败弹窗，_maintain 同引标题 |
| MSG | STARTUP_FAIL | src/skin/messages/_plugin.py:58 | const | 公开 | 跨文件(1) | ui._guide._startup 结算失败弹窗，_maintain 同引标题 |
| MSG | SAVE_FAIL | src/skin/messages/_plugin.py:61 | const | 公开 | 跨文件(1) | ui._guide._panel 保存后补缺失败 |
| BTN | BTN_SAVE_START | src/skin/messages/_plugin.py:64 | const | 公开 | 跨文件(1) | ui._guide._panel 底栏按钮行 |
| MSG | INDEX_RETRY | src/skin/messages/_plugin.py:67 | const | 公开 | 跨文件(1) | services.env_setup.subprocess_ops 换源重试行 |
| MSG | INDEX_RETRY_NOTE | src/skin/messages/_plugin.py:68 | const | 公开 | 跨文件(1) | services.env_setup.subprocess_ops 换源重试行 |
| MSG | HEARTBEAT_MARK | src/skin/messages/_plugin.py:71 | const | 公开 | 跨文件(2) | services.env_setup.subprocess_ops 与 ui._guid |
| MSG | HEARTBEAT | src/skin/messages/_plugin.py:74 | const | 公开 | 跨文件(1) | services.env_setup.subprocess_ops 无输出静默期心跳行（ |
| MSG | PROC_FAIL | src/skin/messages/_plugin.py:77 | const | 公开 | 跨文件(1) | services.env_setup.subprocess_ops 子进程失败摘要行 |
| MSG | PROC_FAIL_FALLBACK | src/skin/messages/_plugin.py:78 | const | 公开 | 跨文件(1) | services.env_setup.subprocess_ops 子进程失败摘要行 |
| MSG | RESOLVE_FAIL | src/skin/messages/_plugin.py:81 | const | 公开 | 跨文件(2) | services.env_setup.subprocess_ops 依赖解析无解时替代原 |
| MSG | TASK_FAIL | src/skin/messages/_plugin.py:84 | const | 公开 | 跨文件(1) | ui._guide._progress 任务异常中止行 |
| MSG | ASSET_BAD | src/skin/messages/_plugin.py:87 | const | 公开 | 跨文件(1) | services.env_setup.assets 资源声明非法行 |
| MSG | DEV_MANUAL | src/skin/messages/_plugin.py:90 | const | 公开 | 跨文件(1) | services.env_setup.subprocess_ops 开发模式降级手动命令 |
| MSG | DEV_SYNC | src/skin/messages/_plugin.py:91 | const | 公开 | 跨文件(1) | services.env_setup.subprocess_ops 开发模式降级手动命令 |
| MSG | SYNC_WARNING | src/skin/messages/_plugin.py:94 | const | 公开 | 跨文件(1) | ui._guide._maintain 全局同步大警告 |
| MSG | KEEP_CONFLICT | src/skin/messages/_plugin.py:99 | const | 公开 | 跨文件(1) | services.env_setup.deps_manifest 保留清单里同一只库被钉 |
| MSG | PROGRESS_SYNC | src/skin/messages/_plugin.py:104 | const | 公开 | 跨文件(1) | ui._guide._maintain 同步进度窗标题 |
| MSG | MENU_PLATFORM | src/skin/messages/_plugin.py:107 | const | 公开 | 跨文件(2) | ui._guide._maintain 环境维护下拉三项，ui._guide._form |
| MSG | MENU_SYNC | src/skin/messages/_plugin.py:108 | const | 公开 | 跨文件(1) | ui._guide._maintain 环境维护下拉三项，ui._guide._form |
| MSG | MENU_CACHE | src/skin/messages/_plugin.py:109 | const | 公开 | 跨文件(1) | ui._guide._maintain 环境维护下拉三项，ui._guide._form |
| MSG | CACHE_WARNING | src/skin/messages/_plugin.py:112 | const | 公开 | 跨文件(1) | ui._guide._maintain 清缓存大警告 |
| MSG | PROGRESS_CACHE | src/skin/messages/_plugin.py:117 | const | 公开 | 跨文件(1) | ui._guide._maintain 清缓存进度窗标题 |
| BTN | BTN_RUNNING | src/skin/messages/_plugin.py:120 | const | 公开 | 跨文件(1) | ui._guide._progress 进度窗底栏按钮两态 |
| BTN | BTN_DONE | src/skin/messages/_plugin.py:121 | const | 公开 | 跨文件(1) | ui._guide._progress 进度窗底栏按钮两态 |
| MSG | VersionMessage | src/skin/messages/_version.py:7 | class | 公开 | 经成员取用（见成员行） |  |
| MSG | CRASH | src/skin/messages/_version.py:14 | const | 公开 | 跨文件(1) | skin/theme/_dialogs.py 等待窗的兜底字段 |
| MSG | LOCAL_MISS | src/skin/messages/_version.py:17 | const | 公开 | 跨文件(1) | services.release_feed 抛版本异常时的错误正文填充值 |
| MSG | LOCAL_BROKEN | src/skin/messages/_version.py:18 | const | 公开 | 跨文件(2) | services.release_feed 抛版本异常时的错误正文填充值 |
| MSG | REMOTE_BROKEN | src/skin/messages/_version.py:19 | const | 公开 | 跨文件(5) | services.release_feed 抛版本异常时的错误正文填充值 |
| MSG | REMOTE_ADDRESS | src/skin/messages/_version.py:20 | const | 公开 | 跨文件(1) | services.release_feed 抛版本异常时的错误正文填充值 |

### 2.3 `src/skin/qss`（72 行）

| 类别 | 对象 | 文件:行 | 类型 | 公开度 | 同/跨文件 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | Qss | src/skin/qss/_base.py:13 | alias | 公开 | 跨文件(8) | NewType 包装 str，各成品串出口类型；全仓唯一，无第二处定义 |
| UI | DIALOG_BASE_QSS | src/skin/qss/_base.py:16 | const | 公开 | 跨文件(1) | 弹窗底 QDialog 底色取 BODY.bg；qss/_settings.py:181 复用 |
| UI | DIALOG_LABEL_QSS | src/skin/qss/_base.py:22 | const | 公开 | 跨文件(1) | 标签取 BODY.color；qss/_settings.py:184 复用 |
| UI | DIALOG_PREVIEW_QSS | src/skin/qss/_base.py:28 | const | 公开 | 跨文件(1) | 文件预览区；qss/_settings.py:185 复用 |
| UI | WAIT_QSS | src/skin/qss/_base.py:34 | const | 公开 | 跨文件(2) | 忙碌窗转轮样式；_business.py:76 与 _dialog.py:128 复用 |
| UI | with_dialog_base | src/skin/qss/_base.py:41 | def | 公开 | 跨文件(6) | 弹窗拼装模板：基础+标签+预览+按钮规则+尾巴 |
| UI | _ERROR_LABEL_QSS | src/skin/qss/_business.py:20 | const | 私有 | 同文件 | 字段标红一条 color 片段，供 build_error_label_qss |
| UI | _CHANGE_TABLE_QSS | src/skin/qss/_business.py:23 | const | 私有 | 同文件 | 变更确认三列表格段 |
| UI | _CHECK_TABLE_QSS | src/skin/qss/_business.py:52 | const | 私有 | 同文件 | 检查窗表格段；首段 QDialog 与 DIALOG_BASE_QSS 同规则（候选 3） |
| UI | build_change_dialog_qss | src/skin/qss/_business.py:66 | def | 公开 | 跨文件(2) | _file/_resolve.py:57 与 _settings/_change.py:39 |
| UI | build_check_dialog_qss | src/skin/qss/_business.py:71 | def | 公开 | 跨文件(1) | ui/_dialogs/_check.py:91 |
| UI | build_error_label_qss | src/skin/qss/_business.py:79 | def | 公开 | 跨文件(2) | _settings/_field.py:48 与 _settings/__init__.py:117 |
| BTN | _BORDER_WIDTH | src/skin/qss/_buttons.py:22 | const | 私有 | 同文件 | 描边宽 1；与 qss/_guide.py:19 的 _BORDER_PX 同值（候选 16） |
| BTN | _Metrics | src/skin/qss/_buttons.py:26 | class | 私有 | 同文件 | 单档留白与最小宽高 DTO |
| BTN | _Look | src/skin/qss/_buttons.py:37 | class | 私有 | 同文件 | 单词/档配色 DTO，空串表示不立规则 |
| BTN | _METRICS | src/skin/qss/_buttons.py:52 | const | 私有 | 同文件 | 4 档尺寸表 small/standard/large/compact |
| BTN | _SOLID_PRIMARY | src/skin/qss/_buttons.py:59 | const | 私有 | 同文件 | 主按钮实底 |
| BTN | _SOLID_DANGER | src/skin/qss/_buttons.py:66 | const | 私有 | 同文件 | 危险按钮实底 |
| BTN | _SOLID_NEUTRAL | src/skin/qss/_buttons.py:73 | const | 私有 | 同文件 | 中性按钮实底 |
| BTN | _COMPACT_NEUTRAL | src/skin/qss/_buttons.py:76 | const | 私有 | 同文件 | 工具栏小档中性 |
| BTN | _COMPACT_DANGER | src/skin/qss/_buttons.py:84 | const | 私有 | 同文件 | 工具栏小档危险 |
| BTN | _OUTLINE | src/skin/qss/_buttons.py:92 | const | 私有 | 同文件 | 描边按钮 |
| BTN | _DELETE | src/skin/qss/_buttons.py:101 | const | 私有 | 同文件 | 删除按钮，取 LIST_DIALOG 次要色 |
| BTN | _COMBOS | src/skin/qss/_buttons.py:111 | const | 私有 | 同文件 | 实际用到的 10 组词/档组合，新增组合在此加一行 |
| BTN | _RESET_QSS | src/skin/qss/_buttons.py:125 | const | 私有 | 同文件 | 恢复默认方形钮，尺寸取自 SETTINGS_DIALOG |
| BTN | _SHAPED_QSS | src/skin/qss/_buttons.py:150 | const | 私有 | 同文件 | 冲突标记与命令格两段 |
| BTN | _base_block | src/skin/qss/_buttons.py:186 | def | 私有 | 同文件 | 单组合常态规则 |
| BTN | _state_block | src/skin/qss/_buttons.py:205 | def | 私有 | 同文件 | 单组合单态规则 |
| BTN | _combo_qss | src/skin/qss/_buttons.py:211 | def | 私有 | 同文件 | 单组合常态/悬停/按下拼装 |
| BTN | _disabled_qss | src/skin/qss/_buttons.py:230 | def | 私有 | 同文件 | 查表组合共用置灰规则 |
| BTN | build_button_qss | src/skin/qss/_buttons.py:242 | def | 公开 | 跨文件(7) | 全仓按钮规则唯一出处，本包 6 处调用；外块无硬写按钮样式（正向单源） |
| UI | build_combo_qss | src/skin/qss/_combo.py:6 | def | 公开 | 跨文件(2) | 参数化下拉框样式；_guide.py:49 与 _settings.py:110 两处调用，无硬写副本 |
| UI | _SHUTDOWN_WINDOW_QSS | src/skin/qss/_dialog.py:23 | const | 私有 | 同文件 | 退出窗底色与文字色，自成一套 |
| UI | _LINK_WINDOW_QSS | src/skin/qss/_dialog.py:33 | const | 私有 | 同文件 | 断连计时窗三行文字 |
| UI | _RELEASE_NOTES_LIST_QSS | src/skin/qss/_dialog.py:48 | const | 私有 | 同文件 | 版本清单，两窗共用；与 _guide.py:86 列表段近似（候选 13） |
| UI | _RELEASE_NOTES_VIEW_QSS | src/skin/qss/_dialog.py:75 | const | 私有 | 同文件 | 正文区，两窗共用；与 _CHECK_TABLE_QSS 的 ROW_VIEW 段同值（候选 11） |
| UI | _PLATFORM_BLOCK_QSS | src/skin/qss/_dialog.py:86 | const | 私有 | 同文件 | 平台组件段名与块；两段 QLabel 规则同体（候选 19） |
| UI | _NOTICE_SCROLL_QSS | src/skin/qss/_dialog.py:105 | const | 私有 | 同文件 | 通知窗滚动区透明底 |
| UI | build_notice_dialog_qss | src/skin/qss/_dialog.py:116 | def | 公开 | 跨文件(2) | _notice.py:58 与 _file/_sync.py:36 |
| UI | build_release_notes_dialog_qss | src/skin/qss/_dialog.py:121 | def | 公开 | 跨文件(2) | _release_notes.py:37 与 _guide/_versions_dialog.py:57 |
| UI | build_wait_dialog_qss | src/skin/qss/_dialog.py:126 | def | 公开 | 跨文件(1) | _wait.py:39 |
| UI | build_shutdown_dialog_qss | src/skin/qss/_dialog.py:131 | def | 公开 | 跨文件(1) | _shutdown.py:31 |
| UI | build_link_dialog_qss | src/skin/qss/_dialog.py:136 | def | 公开 | 跨文件(1) | _link.py:34 |
| UI | build_platform_dialog_qss | src/skin/qss/_dialog.py:141 | def | 公开 | 跨文件(1) | _guide/_platform.py:63 |
| UI | _BODY_QSS | src/skin/qss/_global.py:16 | const | 私有 | 同文件 | 主窗与中央容器底色 |
| UI | _TOOLBAR_QSS | src/skin/qss/_global.py:22 | const | 私有 | 同文件 | 工具栏底色与底线 |
| UI | _DASHBOARD_QSS | src/skin/qss/_global.py:29 | const | 私有 | 同文件 | 仪表盘文本区 |
| UI | _SCROLLBAR_QSS | src/skin/qss/_global.py:40 | const | 私有 | 同文件 | 主窗滚动条，全令牌化；与 _settings.py:124、_guide.py:118 同用途（候选 10） |
| UI | _GLOBAL_QSS | src/skin/qss/_global.py:66 | const | 私有 | 同文件 | 主窗成品串拼装 |
| UI | build_global_qss | src/skin/qss/_global.py:77 | def | 公开 | 跨文件(1) | ui/_windows/_assembly.py:25 |
| UI | _BORDER_PX | src/skin/qss/_guide.py:19 | const | 私有 | 同文件 | 引导期描边宽 1；与 _BORDER_WIDTH 同值（候选 16） |
| UI | _DARK_QSS | src/skin/qss/_guide.py:22 | const | 私有 | 同文件 | 引导窗底与标签；与 _base 两条基础段同值（候选 15） |
| UI | _INPUT_QSS | src/skin/qss/_guide.py:33 | const | 私有 | 同文件 | QLineEdit；与 _settings.py:80 近似（候选 14） |
| UI | _COMBO_QSS | src/skin/qss/_guide.py:49 | const | 私有 | 同文件 | 由 build_combo_qss 生成，值非硬写 |
| UI | _MENU_QSS | src/skin/qss/_guide.py:63 | const | 私有 | 同文件 | 下拉菜单四段，全仓唯一 |
| UI | _LIST_QSS | src/skin/qss/_guide.py:86 | const | 私有 | 同文件 | 引导列表；与 _RELEASE_NOTES_LIST_QSS 同值（候选 13） |
| UI | _SCROLL_QSS | src/skin/qss/_guide.py:118 | const | 私有 | 同文件 | 引导滚动条，10/20/5 与色值硬写，与 ScrollbarTheme 同值（候选 10b） |
| UI | _PROGRESS_QSS | src/skin/qss/_guide.py:144 | const | 私有 | 同文件 | 进度日志区 |
| UI | _LAUNCH_QSS | src/skin/qss/_guide.py:153 | const | 私有 | 同文件 | 启动提示卡两行文字 |
| UI | _BOOTSTRAP_QSS | src/skin/qss/_guide.py:165 | const | 私有 | 同文件 | 引导期成品串拼装 |
| UI | build_bootstrap_qss | src/skin/qss/_guide.py:180 | def | 公开 | 跨文件(6) | 引导 6 窗共用（_form/_launch/_panel/_picker/_popup/_progress） |
| UI | _TAB_QSS | src/skin/qss/_settings.py:22 | const | 私有 | 同文件 | 标签页容器与页签四态 |
| UI | _CATEGORY_QSS | src/skin/qss/_settings.py:56 | const | 私有 | 同文件 | 左侧大类列表 |
| UI | _LINEEDIT_QSS | src/skin/qss/_settings.py:80 | const | 私有 | 同文件 | 单行输入与聚焦态 |
| UI | _TEXTEDIT_QSS | src/skin/qss/_settings.py:94 | const | 私有 | 同文件 | 文字编辑与选中/聚焦；与正文区两段近似（候选 12） |
| UI | _COMBO_QSS | src/skin/qss/_settings.py:110 | const | 私有 | 同文件 | 由 build_combo_qss 生成 |
| UI | _SCROLL_QSS | src/skin/qss/_settings.py:124 | const | 私有 | 同文件 | 弹窗滚动条，QScrollArea 前缀，令牌与 _global 同值（候选 10a） |
| UI | _LIST_ITEM_QSS | src/skin/qss/_settings.py:152 | const | 私有 | 同文件 | 配置列表项；与另两处列表段近似（候选 14b） |
| UI | _SETTINGS_DIALOG_QSS | src/skin/qss/_settings.py:179 | const | 私有 | 同文件 | 配置编辑弹窗成品串 |
| UI | _SETTINGS_LIST_QSS | src/skin/qss/_settings.py:195 | const | 私有 | 同文件 | 配置列表成品串 |
| UI | build_settings_dialog_qss | src/skin/qss/_settings.py:198 | def | 公开 | 跨文件(4) | _file/_edit.py、_file/_panel.py、_list_widget.py、_settings/__init__.py |
| UI | build_settings_list_qss | src/skin/qss/_settings.py:203 | def | 公开 | 跨文件(1) | _list_widget.py:36 |

### 2.4 `src/data`（41 行）

| 类别 | 对象 | 文件:行 | 类型 | 公开度 | 同/跨文件 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| MIGRATE | _TABLES | src/data/_migrations/_0001_baseline.py:10 | const | 私有 | 同文件 | 14 条 DDL（7 建表 + 7 建索引）基线单源，含 TaskStatus 枚举插值 |
| MIGRATE | apply | src/data/_migrations/_0001_baseline.py:115 | async def | 公开 | 跨文件(1，动态分发) | 由 _runner.py:65 按模块名动态分发调用 |
| MIGRATE | _DEAD_COLUMNS | src/data/_migrations/_0002_purge_task_surplus.py:11 | const | 私有 | 同文件 | 8 条 (表,列) 待删 |
| MIGRATE | _DROPPED_INDEXES | src/data/_migrations/_0002_purge_task_surplus.py:22 | const | 私有 | 同文件 | 3 条待撤索引 |
| MIGRATE | _TASK_INDEX | src/data/_migrations/_0002_purge_task_surplus.py:29 | const | 私有 | 同文件 | 删列后重建任务索引的 DDL |
| MIGRATE | apply | src/data/_migrations/_0002_purge_task_surplus.py:34 | async def | 公开 | 跨文件(1，动态分发) | 同上动态分发 |
| MIGRATE | _has_column | src/data/_migrations/_0002_purge_task_surplus.py:46 | async def | 私有 | 同文件 | 三份同体之一（候选 1） |
| MIGRATE | _DEAD_COLUMNS | src/data/_migrations/_0003_purge_session_surplus.py:9 | const | 私有 | 同文件 | 3 条 (表,列) 待删 |
| MIGRATE | apply | src/data/_migrations/_0003_purge_session_surplus.py:16 | async def | 公开 | 跨文件(1，动态分发) | 同上动态分发 |
| MIGRATE | _has_column | src/data/_migrations/_0003_purge_session_surplus.py:23 | async def | 私有 | 同文件 | 三份同体之二（候选 1） |
| MIGRATE | apply | src/data/_migrations/_0004_drop_session_summary.py:9 | async def | 公开 | 跨文件(1，动态分发) | 同上动态分发 |
| MIGRATE | _has_column | src/data/_migrations/_0004_drop_session_summary.py:15 | async def | 私有 | 同文件 | 三份同体之三（候选 1） |
| MIGRATE | SUPPORTED_SCHEMA | src/data/_migrations/_runner.py:29 | const | 公开 | 跨文件(1) | 结构版本 4；bot/_managers/_initialization.py:149 报错句引用 |
| MIGRATE | _MIGRATIONS | src/data/_migrations/_runner.py:32 | const | 私有 | 同文件 | 版本号与脚本模块对照表，新增迁移须在此登记 |
| MIGRATE | _BACKUP_KEEP | src/data/_migrations/_runner.py:39 | const | 私有 | 同文件 | 备份保留 3 份 |
| PATH | _BACKUP_STAMP | src/data/_migrations/_runner.py:42 | const | 私有 | 同文件 | 备份文件名时间格式（含微秒）；与 system/migrations 各留一份 |
| PATH | _BACKUP_SUFFIX | src/data/_migrations/_runner.py:44 | const | 私有 | 同文件 | 值为 .db；system/migrations/_runner.py:28 同名 .bak（D4） |
| MIGRATE | _VERSION_TABLE | src/data/_migrations/_runner.py:45 | const | 私有 | 同文件 | 值为 schema_version；与 _0001_baseline.py:106 建表串同字面（D4 级耦合） |
| MIGRATE | run_migrations | src/data/_migrations/_runner.py:48 | async def | 公开 | 跨文件(1) | bot/_managers/_initialization.py:146 |
| MIGRATE | check_schema_compatible | src/data/_migrations/_runner.py:73 | async def | 公开 | 跨文件(1) | _initialization.py:147 |
| TASK | purge_dead_tasks | src/data/_migrations/_runner.py:78 | async def | 公开 | 跨文件(1) | services/tasks/_ledger.py:116 判死半途任务 |
| MIGRATE | _current_version | src/data/_migrations/_runner.py:93 | async def | 私有 | 同文件 | 读最高已应用版本 |
| MIGRATE | _has_tables | src/data/_migrations/_runner.py:110 | async def | 私有 | 同文件 | 判断库是否建过表 |
| MIGRATE | _backup | src/data/_migrations/_runner.py:119 | async def | 私有 | 同文件 | WAL 落盘后复制整库，保留最近三份 |
| MIGRATE | _checksum | src/data/_migrations/_runner.py:141 | def | 私有 | 同文件 | 取脚本源码哈希（system.digest.text_digest） |
| TOOL | _connections | src/data/_sqlite/_connection.py:15 | const | 私有 | 同文件 | 连接缓存，键含事件循环与库路径 |
| TOOL | get_connection | src/data/_sqlite/_connection.py:18 | async def | 公开 | 跨文件(3) | bot/_access_host.py:22、_initialization.py:144、services/tasks/_ledger.py:122 |
| TOOL | close_all | src/data/_sqlite/_connection.py:37 | async def | 公开 | 跨文件(1) | _initialization.py:145 注册为关机钩子 |
| TYPE | Repositories | src/data/_sqlite/_factory.py:24 | class | 公开 | 跨文件（仅注解，不计） | 四仓储集合 DTO，构造在同文件；外块仅取类型 |
| TOOL | build_repositories | src/data/_sqlite/_factory.py:33 | def | 公开 | 跨文件(2) | bot/_access_host.py:23、_ledger.py:123 |
| TOOL | SqliteGrantRepository | src/data/_sqlite/_grant.py:14 | class | 公开 | 跨文件(1) | _factory.py:39 实例化 |
| TOOL | SqliteMediaRepository | src/data/_sqlite/_media.py:16 | class | 公开 | 跨文件(1) | _factory.py:38 实例化 |
| OTHER | _split_container_segment | src/data/_sqlite/_media.py:84 | def | 私有 | 同文件 | 拆主体键的平台/容器段 |
| TOOL | SqlitePrincipalRepository | src/data/_sqlite/_principal.py:15 | class | 公开 | 跨文件(1) | _factory.py:36 实例化 |
| OTHER | _to_dto | src/data/_sqlite/_principal.py:47 | def | 私有 | 无消费（孤儿） | 行转主体快照；与 _task.py 同名方法不同体（D4 同名） |
| OTHER | _TASK_COLUMNS | src/data/_sqlite/_task.py:30 | const | 私有 | 同文件 | 任务行读取列串，多处 f-string 拼接 |
| TYPE | _ALLOWED_TRANSITIONS | src/data/_sqlite/_task.py:33 | const | 私有 | 同文件 | 状态迁移表，终态不出边；领域常量单源 |
| TOOL | SqliteTaskRepository | src/data/_sqlite/_task.py:41 | class | 公开 | 跨文件(1) | _factory.py:37 实例化 |
| TOOL | _encode_payload | src/data/_sqlite/_task.py:151 | def | 私有 | 同文件 | 对话轮次转 JSON |
| TOOL | _decode_payload | src/data/_sqlite/_task.py:156 | def | 私有 | 同文件 | JSON 转对话轮次 |
| TOOL | _encode_ref | src/data/_sqlite/_task.py:161 | def | 私有 | 同文件 | 消息定位三元组转 JSON |



## 三、调用账

口径：只记「消费文件用了本块定义的对象」。标准库/第三方/import 行/类型注解/同文件私有助手调用不计；测试引用不计。同一对象的消费点按文件列出，同一文件内连续行压成区间（`91,121` 为两处，`12-14` 为三行各一处）。

### 3.1 `src/skin/theme`

| 对象 | 定义处 | 形态 | 该处消费点 |
| :--- | :--- | :--- | :--- |
| ButtonStyle | src/skin/theme/_buttons.py:10 | 引用 | src/skin/qss/_buttons.py:112-121,126,139,145,151,160,165,170,179；src/ui/_dialogs/_check.py:111；src/ui/_dialogs/_file/_edit.py:63,76,81；src/ui/_dialogs/_file/_panel.py:54；src/ui/_dialogs/_file/_resolve.py:120,135,140,241,244；src/ui/_dialogs/_file/_sync.py:91,94；src/ui/_dialogs/_file_row.py:47,53,59；src/ui/_dialogs/_link.py:62；src/ui/_dialogs/_notice.py:75；src/ui/_dialogs/_release_notes.py:47；src/ui/_dialogs/_settings/_change.py:112,114；src/ui/_dialogs/_settings/_chrome.py:276,281,289,294；src/ui/_dialogs/_settings/_list_widget.py:72,75,140,143,185；src/ui/_dialogs/_settings/_reset.py:45；src/ui/_dialogs/_settings/_source_button.py:32；src/ui/_dialogs/_shutdown.py:44,48；src/ui/_dialogs/_wait.py:58；src/ui/_guide/_conflict.py:123,134；src/ui/_guide/_form.py:68,157；src/ui/_guide/_panel.py:119；src/ui/_guide/_picker.py:78,80,82,85,88,94；src/ui/_guide/_platform.py:75；src/ui/_guide/_platform_block.py:138,156,165；src/ui/_guide/_progress.py:103；src/ui/_guide/_versions_dialog.py:75,78；src/ui/_windows/_main_window.py:131,131 |
| ButtonSize | src/skin/theme/_buttons.py:26 | 引用 | src/skin/qss/_buttons.py:53-56,112-121；src/ui/_dialogs/_file_row.py:48,54,60；src/ui/_dialogs/_settings/_list_widget.py:72,75；src/ui/_dialogs/_settings/_source_button.py:33；src/ui/_guide/_picker.py:95；src/ui/_guide/_platform_block.py:139；src/ui/_primitives/_buttons.py:23；src/ui/_primitives/_factory.py:19；src/ui/_windows/_main_window.py:137 |
| _FIXED_SHAPED | src/skin/theme/_buttons.py:39 | 引用 | —（仅同文件消费，见 2.x） |
| button_object_name | src/skin/theme/_buttons.py:44 | 引用 | src/skin/qss/_buttons.py:213,246；src/ui/_primitives/_factory.py:25 |
| ObjectName | src/skin/theme/_names.py:10 | 引用 | src/skin/qss/_base.py:29,35；src/skin/qss/_business.py:24,33,37,57；src/skin/qss/_dialog.py:38,39,43,49,57,64,69,76,87,92,98；src/skin/qss/_global.py:17,23,30；src/skin/qss/_guide.py:112,145,154,160；src/skin/qss/_settings.py:23,57,65,69,74,153,162,169,174；src/ui/_dialogs/_check.py:101；src/ui/_dialogs/_diff.py:214,228；src/ui/_dialogs/_file/_edit.py:46；src/ui/_dialogs/_file/_panel.py:42；src/ui/_dialogs/_link.py:44,49,54；src/ui/_dialogs/_settings/_change.py:78；src/ui/_dialogs/_settings/_chrome.py:130,207；src/ui/_dialogs/_settings/_list_widget.py:46；src/ui/_dialogs/_table.py:76；src/ui/_dialogs/_wait.py:47；src/ui/_guide/_launch.py:61,64；src/ui/_guide/_panel.py:214；src/ui/_guide/_platform.py:156；src/ui/_guide/_platform_block.py:68,81；src/ui/_guide/_progress.py:99；src/ui/_primitives/_release_panes.py:54,67；src/ui/_windows/_dashboard.py:68；src/ui/_windows/_main_window.py:100,118 |
| _PaletteTheme | src/skin/theme/_palette.py:10 | 引用 | —（仅同文件消费，见 2.x） |
| PALETTE | src/skin/theme/_palette.py:35 | 引用 | src/skin/qss/_buttons.py:60-63,67-70,73,73,77-81,85-89,94-98,130,140-142,146,153,155,166,167,172-174,180-182,193,236；src/skin/qss/_dialog.py:50-52,58,59,65,66,70,71；src/skin/qss/_guide.py:24,28,35-38,40,41,45,50-52,54,57-59,65-67,73,77,78,82,88-91,96,97,103,104,108,109,113,120,126,132,146-149,155,161；src/skin/qss/_settings.py:47；src/skin/theme/_global.py:33,53-58,66,68,75；src/skin/theme/_settings.py:42；src/ui/_primitives/_check.py:64,66,68,72,72,83,83；src/ui/_primitives/_release_panes.py:56 |
| WindowTheme | src/skin/theme/_global.py:16 | 引用 | src/skin/theme/__init__.py:46 |
| GlobalTheme | src/skin/theme/_global.py:27 | 引用 | src/skin/theme/__init__.py:48 |
| FontTheme | src/skin/theme/_global.py:40 | 引用 | src/skin/theme/__init__.py:47 |
| BodyTheme | src/skin/theme/_global.py:50 | 引用 | src/skin/theme/__init__.py:49 |
| ToolbarTheme | src/skin/theme/_global.py:63 | 引用 | src/skin/theme/__init__.py:50 |
| ScrollbarTheme | src/skin/theme/_global.py:72 | 引用 | src/skin/theme/__init__.py:51 |
| PickerTheme | src/skin/theme/_guide.py:10 | 引用 | src/skin/theme/__init__.py:66 |
| FormTheme | src/skin/theme/_guide.py:20 | 引用 | src/skin/theme/__init__.py:67 |
| PanelTheme | src/skin/theme/_guide.py:30 | 引用 | src/skin/theme/__init__.py:68 |
| GuideFieldTheme | src/skin/theme/_guide.py:53 | 引用 | src/skin/theme/__init__.py:69 |
| LaunchTheme | src/skin/theme/_guide.py:61 | 引用 | src/skin/theme/__init__.py:70 |
| SettingsDialogTheme | src/skin/theme/_settings.py:14 | 引用 | src/skin/theme/__init__.py:54 |
| SettingsListTheme | src/skin/theme/_settings.py:119 | 引用 | src/skin/theme/__init__.py:55 |
| _PENDING_COLOR | src/skin/theme/_dialogs.py:19 | 引用 | —（仅同文件消费，见 2.x） |
| _CHECKING_COLOR | src/skin/theme/_dialogs.py:20 | 引用 | —（仅同文件消费，见 2.x） |
| _OK_COLOR | src/skin/theme/_dialogs.py:21 | 引用 | —（仅同文件消费，见 2.x） |
| _SKIP_COLOR | src/skin/theme/_dialogs.py:22 | 引用 | —（仅同文件消费，见 2.x） |
| _FAIL_COLOR | src/skin/theme/_dialogs.py:23 | 引用 | —（仅同文件消费，见 2.x） |
| ShutdownDialogTheme | src/skin/theme/_dialogs.py:27 | 引用 | src/skin/theme/__init__.py:56 |
| FiveStateDialogTheme | src/skin/theme/_dialogs.py:52 | 引用 | —（仅类型注解，不算使用点） |
| CheckDialogTheme | src/skin/theme/_dialogs.py:79 | 引用 | src/skin/theme/__init__.py:58 |
| WaitDialogTheme | src/skin/theme/_dialogs.py:110 | 引用 | src/skin/theme/__init__.py:59 |
| NoticeDialogTheme | src/skin/theme/_dialogs.py:137 | 引用 | src/skin/theme/__init__.py:60 |
| ReleaseNotesDialogTheme | src/skin/theme/_dialogs.py:166 | 引用 | src/skin/theme/__init__.py:62 |
| LinkDialogTheme | src/skin/theme/_dialogs.py:189 | 引用 | src/skin/theme/__init__.py:63 |
| ChangeDialogTheme | src/skin/theme/_dialogs.py:218 | 引用 | src/skin/theme/__init__.py:57 |
| PlatformDialogTheme | src/skin/theme/_dialogs.py:251 | 引用 | src/skin/theme/__init__.py:61 |
| WINDOW | src/skin/theme/__init__.py:46 | 引用 | src/bootstrap/_slot.py:136,247；src/bot/_main.py:94,150；src/ui/_windows/_assembly.py:27 |
| FONT | src/skin/theme/__init__.py:47 | 引用 | src/ui/_font.py:26；src/ui/_guide/_progress.py:100；src/ui/_windows/_assembly.py:27 |
| GLOBAL | src/skin/theme/__init__.py:48 | 引用 | src/bootstrap/_slot.py:136；src/skin/qss/_business.py:29,61；src/skin/qss/_dialog.py:53,80,95；src/skin/qss/_settings.py:37,38,61,85,99,115,157；src/ui/_dialogs/_settings/_chrome.py:299；src/ui/_dialogs/_wait.py:45；src/ui/_guide/_launch.py:70；src/ui/_guide/_panel.py:216；src/ui/_guide/_platform.py:84 |
| BODY | src/skin/theme/__init__.py:49 | 引用 | src/skin/qss/_base.py:18,24；src/skin/qss/_business.py:25,27,39,46,54,59；src/skin/qss/_dialog.py:78；src/skin/qss/_global.py:18,31,32,34-36；src/skin/qss/_settings.py:29,34,42,43,51,52,59,70,71,75,76,83,90,97,101,102,106,112,118-120,126,155,164,170,171,175；src/ui/_windows/_assembly.py:27 |
| TOOLBAR | src/skin/theme/__init__.py:50 | 引用 | src/skin/qss/_business.py:58；src/skin/qss/_buttons.py:235；src/skin/qss/_dialog.py:77,93；src/skin/qss/_global.py:24,25,25；src/skin/qss/_settings.py:82,96,111,130,163 |
| SCROLLBAR | src/skin/theme/__init__.py:51 | 引用 | src/skin/qss/_global.py:42,43,45,49-51,55,59；src/skin/qss/_settings.py:131,133,137-139,143,148；src/ui/_primitives/_list.py:20 |
| SETTINGS_DIALOG | src/skin/theme/__init__.py:54 | 引用 | src/skin/qss/_base.py:30；src/skin/qss/_business.py:20,28,28,45,60,60,62,62；src/skin/qss/_buttons.py:132-136；src/skin/qss/_dialog.py:79,79,81,81,94,94；src/skin/qss/_settings.py:24,28,28,33,35,35,36,58,60,60,66,66,84,84,86,86,90,98,98,100,100,106,113,114,116,117,156,156；src/ui/_dialogs/_file/_edit.py:33,42,43,48,49,54,62,75,80,110,117,118；src/ui/_dialogs/_file/_panel.py:30,38,39,45,46,54；src/ui/_dialogs/_file/_resolve.py:56,65,66,80,81,108,117,120,133,135,139,157,169,173,183,185,237,241,244,264；src/ui/_dialogs/_file/_sync.py:83；src/ui/_dialogs/_file_row.py:36,37,46,52,58,66,105,110,111,124,134,142,147,158,165,170,171；src/ui/_dialogs/_settings/__init__.py:53,53,94,125,125,227,227；src/ui/_dialogs/_settings/_change.py:63；src/ui/_dialogs/_settings/_chrome.py:102,102,104,131,151,199,209,275,280,288,293；src/ui/_dialogs/_settings/_field.py:78,79,79,198,199；src/ui/_dialogs/_settings/_list_widget.py:43,44,68,69,129,130,140,143,183,184；src/ui/_dialogs/_settings/_reset.py:42,43,45,46；src/ui/_dialogs/_settings/_source_button.py:31；src/ui/_windows/_controllers/_settings.py:92,119,121,123,125 |
| LIST_DIALOG | src/skin/theme/__init__.py:55 | 引用 | src/skin/qss/_business.py:34,34,48,48；src/skin/qss/_buttons.py:103-107,128,129；src/skin/qss/_settings.py:154,159,165,166,166；src/ui/_dialogs/_settings/_list_widget.py:49 |
| SHUTDOWN_DIALOG | src/skin/theme/__init__.py:56 | 引用 | src/skin/qss/_dialog.py:25,29；src/ui/_dialogs/_shutdown.py:21,23,29,29,34,35,39,39,44,48；src/ui/_windows/_controllers/_shutdown.py:81 |
| CHANGE_DIALOG | src/skin/theme/__init__.py:57 | 引用 | src/skin/qss/_business.py:26,30,38,41,41；src/ui/_dialogs/_diff.py:18-21；src/ui/_dialogs/_file/_resolve.py:159,178；src/ui/_dialogs/_settings/_change.py:33-36,40,40,77,80,80,80,91,92,101,102,104 |
| CHECK_DIALOG | src/skin/theme/__init__.py:58 | 引用 | src/ui/_dialogs/_check.py:78,90,94,96,99,108,111,118,159,184-187,191-194,197-200,266,266,269 |
| WAIT_DIALOG | src/skin/theme/__init__.py:59 | 引用 | src/skin/qss/_base.py:36,37；src/ui/_dialogs/_wait.py:31,38,40,40,42,57,57,69,88,88,92,93,93；src/ui/_windows/_controllers/_release_notes.py:43 |
| NOTICE_DIALOG | src/skin/theme/__init__.py:60 | 引用 | src/ui/_dialogs/_file/_sync.py:35,44,45,47,48,57,58,75,91,94；src/ui/_dialogs/_file_row.py:150；src/ui/_dialogs/_notice.py:54,54,61,62,64,68,68,74,74,81-83,122,122,128；src/ui/_guide/_popup.py:63 |
| PLATFORM_DIALOG | src/skin/theme/__init__.py:61 | 引用 | src/skin/qss/_dialog.py:88,99；src/ui/_guide/_platform.py:57,66,67,81,81；src/ui/_guide/_platform_block.py:70；src/ui/_guide/_platform_flow.py:53,70,79,94,103 |
| RELEASE_NOTES_DIALOG | src/skin/theme/__init__.py:62 | 引用 | src/skin/qss/_dialog.py:61,61；src/ui/_dialogs/_release_notes.py:36,40,41,47,53,53；src/ui/_guide/_versions_dialog.py:66,67,89,89；src/ui/_primitives/_release_panes.py:55,72；src/ui/_windows/_controllers/_release_notes.py:55,74 |
| LINK_DIALOG | src/skin/theme/__init__.py:63 | 引用 | src/skin/qss/_dialog.py:35,40,44；src/ui/_dialogs/_link.py:33,39,40,44,44,49,54,62,70,71,75,76,94 |
| PICKER | src/skin/theme/__init__.py:66 | 引用 | src/ui/_guide/_picker.py:67,67,68,68 |
| FORM | src/skin/theme/__init__.py:67 | 引用 | src/ui/_guide/_form.py:57,57,58,58 |
| PANEL | src/skin/theme/__init__.py:68 | 引用 | src/skin/qss/_buttons.py:156,156,157,157,176,176；src/skin/qss/_guide.py:99,99；src/ui/_guide/_conflict.py:46,56,56,62,62；src/ui/_guide/_panel.py:106,106,107,107,172,194,198,198,198,198,200,203,206,216,220 |
| GUIDE_FIELD | src/skin/theme/__init__.py:69 | 引用 | src/skin/qss/_guide.py:39,39,55,56,72,72 |
| LAUNCH | src/skin/theme/__init__.py:70 | 引用 | src/ui/_guide/_launch.py:39,39,52,55,59 |

小计 754 处。

### 3.2 `src/skin/messages`

| 对象 | 定义处 | 形态 | 该处消费点 |
| :--- | :--- | :--- | :--- |
| CatalogMessage | src/skin/messages/_catalog.py:4 | 引用 | —（该类只作命名空间，用量见其成员行） |
| BROKEN | src/skin/messages/_catalog.py:11 | 引用 | src/services/adapter_catalog.py:234 |
| SDK_MISSING | src/skin/messages/_catalog.py:14 | 引用 | src/services/adapter_catalog.py:181 |
| NOT_A_ROW | src/skin/messages/_catalog.py:17 | 引用 | src/services/adapter_catalog.py:204 |
| NO_NAME | src/skin/messages/_catalog.py:20 | 引用 | src/services/adapter_catalog.py:98 |
| ITEM_REJECTED | src/skin/messages/_catalog.py:23 | 引用 | src/services/adapter_catalog.py:101,112；src/services/env_setup/_wheel_fetch.py:114 |
| MISS_FIELD | src/skin/messages/_catalog.py:26 | 引用 | src/services/adapter_catalog.py:102 |
| BAD_SHA | src/skin/messages/_catalog.py:29 | 引用 | src/services/adapter_catalog.py:106 |
| BAD_URL | src/skin/messages/_catalog.py:32 | 引用 | src/services/adapter_catalog.py:108 |
| PLATFORM_UNKNOWN | src/skin/messages/_catalog.py:35 | 引用 | src/services/adapter_catalog.py:213 |
| PLATFORM_DUP | src/skin/messages/_catalog.py:38 | 引用 | src/services/adapter_catalog.py:219 |
| BAD_FILE_NAME | src/skin/messages/_catalog.py:41 | 引用 | src/services/env_setup/_wheel_fetch.py:129 |
| FETCH_FAILED | src/skin/messages/_catalog.py:44 | 引用 | src/services/env_setup/_wheel_fetch.py:144 |
| SHA_MISMATCH | src/skin/messages/_catalog.py:47 | 引用 | src/services/env_setup/_wheel_fetch.py:154 |
| WRITE_FAILED | src/skin/messages/_catalog.py:50 | 引用 | src/services/env_setup/_wheel_fetch.py:150 |
| INSTALL_FAILED | src/skin/messages/_catalog.py:53 | 引用 | src/services/env_setup/_wheel_install.py:75,88,101 |
| CheckMessage | src/skin/messages/_check.py:6 | 引用 | —（该类只作命名空间，用量见其成员行） |
| ROW_LOCAL | src/skin/messages/_check.py:14 | 引用 | src/utils/check/_verify.py:225；src/utils/network/_probe.py:72 |
| ROW_ADVICE | src/skin/messages/_check.py:15 | 引用 | src/utils/network/_probe.py:118 |
| VIA_DIRECT | src/skin/messages/_check.py:18 | 引用 | src/utils/network/_link.py:88 |
| SKIP | src/skin/messages/_check.py:21 | 引用 | src/utils/check/_verify.py:165 |
| REACH | src/skin/messages/_check.py:24 | 引用 | src/utils/check/_verify.py:74 |
| REACH_OK | src/skin/messages/_check.py:25 | 引用 | src/utils/check/_verify.py:76 |
| REACH_FAIL | src/skin/messages/_check.py:26 | 引用 | src/utils/check/_verify.py:76 |
| ADVICE_OK | src/skin/messages/_check.py:29 | 引用 | src/bot/_managers/_settings.py:260；src/utils/check/_diagnose.py:106 |
| VERIFIED_OK | src/skin/messages/_check.py:32 | 引用 | src/ui/_windows/_controllers/_diagnose.py:168 |
| SELF_CRASH | src/skin/messages/_check.py:35 | 引用 | src/ui/_windows/_controllers/_diagnose.py:70；src/ui/_windows/_controllers/_source_probe.py:80；src/utils/check/_verify.py:63 |
| WEB_PAGE_EMPTY | src/skin/messages/_check.py:38 | 引用 | src/utils/check/_advice.py:149 |
| COUNTDOWN | src/skin/messages/_check.py:41 | 引用 | src/skin/theme/_dialogs.py:61 |
| VERIFY_LOCAL_OK | src/skin/messages/_check.py:44 | 引用 | src/utils/check/_verify.py:228 |
| VERIFY_LOCAL_FAIL | src/skin/messages/_check.py:47 | 引用 | src/utils/check/_verify.py:230 |
| VERIFY_ADVICE_FAIL | src/skin/messages/_check.py:50 | 引用 | src/utils/check/_advice.py:74 |
| TOKEN_FATAL | src/skin/messages/_check.py:53 | 引用 | src/bot/_managers/_apply.py:266 |
| VERIFY_START | src/skin/messages/_check.py:58 | 引用 | src/ui/_windows/_controllers/_save.py:110；src/ui/_windows/_controllers/_verify.py:199 |
| LOCAL_ONLY | src/skin/messages/_check.py:61 | 引用 | —（无生产消费者，见第五节） |
| REASON_STARTUP | src/skin/messages/_check.py:64 | 引用 | src/ui/_windows/_controllers/_verify.py:199 |
| REASON_SAVE | src/skin/messages/_check.py:65 | 引用 | src/ui/_windows/_controllers/_save.py:110 |
| REASON_RECHECK | src/skin/messages/_check.py:66 | 引用 | —（无生产消费者，见第五节） |
| RETRY_HEAD | src/skin/messages/_check.py:69 | 引用 | src/bot/_managers/_settings.py:218；src/ui/_windows/_controllers/_source_probe.py:69；src/utils/check/_diagnose.py:93,97 |
| READY_COST | src/skin/messages/_check.py:72 | 引用 | src/bot/_main.py:258 |
| ROUND_COST | src/skin/messages/_check.py:75 | 引用 | src/bot/_managers/_settings.py:173 |
| FAIL | src/skin/messages/_check.py:78 | 引用 | src/bot/_managers/_settings.py:267 |
| WRITTEN | src/skin/messages/_check.py:81 | 引用 | —（无生产消费者，见第五节） |
| WRITE_FAILED | src/skin/messages/_check.py:84 | 引用 | src/bot/_managers/_apply.py:219 |
| CONFIG_APPLY_FAILED | src/skin/messages/_check.py:87 | 引用 | src/bot/_managers/_apply.py:104；src/bot/_managers/_file_apply.py:58；src/ui/_windows/_controllers/_save.py:69 |
| NOT_READY | src/skin/messages/_check.py:92 | 引用 | src/ui/_windows/_controllers/_settings.py:134 |
| STARTUP_BUSY | src/skin/messages/_check.py:95 | 引用 | src/ui/_windows/_controllers/_diagnose.py:106 |
| BUSY | src/skin/messages/_check.py:98 | 引用 | src/ui/_windows/_controllers/_diagnose.py:111；src/ui/_windows/_controllers/_source_probe.py:115；src/ui/_windows/_controllers/_verify.py:68,70 |
| VERIFY_ABORTED | src/skin/messages/_check.py:101 | 引用 | src/ui/_windows/_controllers/_verify.py:128 |
| VERIFY_STOPPED | src/skin/messages/_check.py:104 | 引用 | src/ui/_windows/_controllers/_verify.py:138 |
| ConfigMessage | src/skin/messages/_config.py:4 | 引用 | —（该类只作命名空间，用量见其成员行） |
| REQUIRED_MARK | src/skin/messages/_config.py:11 | 引用 | src/bot/error_guard.py:29；src/utils/config/_validator.py:52,57 |
| LIST_EDIT_TEXT | src/skin/messages/_config.py:14 | 引用 | src/ui/_dialogs/_settings/_list_widget.py:219 |
| LIST_EDIT_TIP | src/skin/messages/_config.py:15 | 引用 | src/ui/_dialogs/_settings/_list_widget.py:135 |
| LIST_ADD_TEXT | src/skin/messages/_config.py:16 | 引用 | src/ui/_dialogs/_settings/_list_widget.py:72 |
| LIST_DEL_TEXT | src/skin/messages/_config.py:17 | 引用 | src/ui/_dialogs/_settings/_list_widget.py:75 |
| DialogMessage | src/skin/messages/_dialog.py:6 | 引用 | —（该类只作命名空间，用量见其成员行） |
| SETUP_TITLE | src/skin/messages/_dialog.py:14 | 引用 | src/skin/theme/_settings.py:109；src/ui/_windows/_controllers/_save.py:146 |
| SETUP_TIP | src/skin/messages/_dialog.py:15 | 引用 | src/skin/theme/_settings.py:106 |
| SETUP_VERIFIED_OK | src/skin/messages/_dialog.py:16 | 引用 | src/skin/theme/_settings.py:57 |
| SETUP_ALL_PASSED | src/skin/messages/_dialog.py:17 | 引用 | src/skin/theme/_settings.py:58 |
| SETUP_RECHECK_OK | src/skin/messages/_dialog.py:18 | 引用 | src/skin/theme/_settings.py:59 |
| SETUP_RESET | src/skin/messages/_dialog.py:19 | 引用 | src/skin/theme/_settings.py:68 |
| SETUP_RESET_ICON | src/skin/messages/_dialog.py:20 | 引用 | src/skin/theme/_settings.py:69 |
| SETUP_SAVE_SOURCE | src/skin/messages/_dialog.py:21 | 引用 | src/skin/theme/_settings.py:70 |
| SETUP_SOURCE_SAVED | src/skin/messages/_dialog.py:22 | 引用 | src/skin/theme/_settings.py:71 |
| SETUP_DISCARD | src/skin/messages/_dialog.py:23 | 引用 | src/skin/theme/_settings.py:66 |
| SETTINGS_SIGNAL_SOURCE_DONE | src/skin/messages/_dialog.py:26 | 引用 | src/ui/_windows/_controllers/_settings.py:64 |
| SETTINGS_SIGNAL_FINISH | src/skin/messages/_dialog.py:27 | 引用 | src/ui/_windows/_controllers/_settings.py:67 |
| SETUP_NO_CHANGE | src/skin/messages/_dialog.py:28 | 引用 | src/ui/_windows/_controllers/_save.py:83 |
| SETUP_DISCARDED | src/skin/messages/_dialog.py:29 | 引用 | src/ui/_dialogs/_settings/__init__.py:267 |
| SETUP_UNSAVED | src/skin/messages/_dialog.py:30 | 引用 | src/ui/_windows/_controllers/_save.py:142 |
| SETUP_EXIT_UNFINISHED | src/skin/messages/_dialog.py:31 | 引用 | src/ui/_windows/_controllers/_shutdown.py:78 |
| SETUP_EXIT_UNSAVED | src/skin/messages/_dialog.py:32 | 引用 | src/ui/_windows/_controllers/_shutdown.py:76 |
| BTN_RETURN | src/skin/messages/_dialog.py:33 | 引用 | src/ui/_windows/_controllers/_save.py:148 |
| BTN_DISCARD | src/skin/messages/_dialog.py:34 | 引用 | src/ui/_windows/_controllers/_save.py:149 |
| SETUP_FILE_PREVIEW_TITLE | src/skin/messages/_dialog.py:37 | 引用 | src/skin/theme/_settings.py:74 |
| SETUP_FILE_PREVIEW | src/skin/messages/_dialog.py:38 | 引用 | src/skin/theme/_settings.py:75 |
| SETUP_FILE_EDIT | src/skin/messages/_dialog.py:39 | 引用 | src/skin/theme/_settings.py:76 |
| SETUP_FILE_OPEN_FILE | src/skin/messages/_dialog.py:40 | 引用 | src/skin/theme/_settings.py:77 |
| SETUP_FILE_OPEN_FILE_TIP | src/skin/messages/_dialog.py:41 | 引用 | src/skin/theme/_settings.py:78 |
| SETUP_FILE_OPEN_DIR_FAIL | src/skin/messages/_dialog.py:44 | 引用 | src/skin/theme/_settings.py:79 |
| SETUP_FILE_CREATE_FAIL | src/skin/messages/_dialog.py:45 | 引用 | src/bot/_managers/_file_apply.py:46 |
| SETUP_FILE_READ_FAIL | src/skin/messages/_dialog.py:46 | 引用 | src/skin/theme/_settings.py:80 |
| SETUP_FILE_EDITOR_TITLE | src/skin/messages/_dialog.py:47 | 引用 | src/skin/theme/_settings.py:82 |
| SETUP_FILE_EDITOR_TIP | src/skin/messages/_dialog.py:48 | 引用 | src/skin/theme/_settings.py:83 |
| SETUP_FILE_USE_TEMPLATE | src/skin/messages/_dialog.py:49 | 引用 | src/skin/theme/_settings.py:84 |
| SETUP_FILE_NO_TEMPLATE | src/skin/messages/_dialog.py:50 | 引用 | src/skin/theme/_settings.py:85 |
| SETUP_FILE_NO_CHANGE | src/skin/messages/_dialog.py:51 | 引用 | src/skin/theme/_settings.py:86 |
| SETUP_FILE_RESOLVE_TITLE | src/skin/messages/_dialog.py:54 | 引用 | src/skin/theme/_settings.py:89 |
| SETUP_FILE_RESOLVE_TEXT | src/skin/messages/_dialog.py:55 | 引用 | src/skin/theme/_settings.py:90 |
| SETUP_FILE_RESOLVE_USE | src/skin/messages/_dialog.py:56 | 引用 | src/skin/theme/_settings.py:91 |
| SETUP_FILE_RESOLVE_BACK | src/skin/messages/_dialog.py:57 | 引用 | src/skin/theme/_settings.py:92 |
| SETUP_FILE_RESOLVE_CONFIRM_TEXT | src/skin/messages/_dialog.py:58 | 引用 | src/skin/theme/_settings.py:93 |
| SETUP_FILE_RESOLVE_SAME | src/skin/messages/_dialog.py:59 | 引用 | src/skin/theme/_settings.py:94 |
| SETUP_FILE_RESOLVE_SKIP | src/skin/messages/_dialog.py:60 | 引用 | src/skin/theme/_settings.py:95 |
| SETUP_FILE_RESOLVE_EXPAND | src/skin/messages/_dialog.py:61 | 引用 | src/skin/theme/_settings.py:96 |
| SETUP_FILE_RESOLVE_COLLAPSE | src/skin/messages/_dialog.py:62 | 引用 | src/skin/theme/_settings.py:97 |
| SETUP_FILE_LABEL_SAVED | src/skin/messages/_dialog.py:65 | 引用 | src/bot/_managers/_initialization.py:128 |
| SETUP_FILE_LABEL_ACTIVE | src/skin/messages/_dialog.py:66 | 引用 | src/skin/theme/_settings.py:100 |
| SETUP_FILE_LABEL_FILE | src/skin/messages/_dialog.py:67 | 引用 | src/bot/_managers/_initialization.py:129；src/skin/theme/_settings.py:101 |
| SETUP_FILE_LABEL_EDITED | src/skin/messages/_dialog.py:68 | 引用 | src/skin/theme/_settings.py:102 |
| SETUP_FILE_LABEL_TEMPLATE | src/skin/messages/_dialog.py:69 | 引用 | src/bot/_managers/_manager.py:66；src/skin/theme/_settings.py:103 |
| FILE_APPLIED | src/skin/messages/_dialog.py:72 | 引用 | src/bot/_managers/_file_apply.py:63 |
| FILES_APPLIED | src/skin/messages/_dialog.py:75 | 引用 | src/bot/_managers/_file_apply.py:81 |
| BTN_CANCEL | src/skin/messages/_dialog.py:78 | 引用 | src/skin/theme/_dialogs.py:43,88,127；src/skin/theme/_settings.py:62 |
| BTN_CLOSE | src/skin/messages/_dialog.py:79 | 引用 | src/skin/theme/_settings.py:81；src/ui/_guide/_versions_dialog.py:75 |
| BTN_SAVE | src/skin/messages/_dialog.py:80 | 引用 | src/ui/_guide/_panel.py:118 |
| BTN_EXIT | src/skin/messages/_dialog.py:81 | 引用 | src/skin/theme/_settings.py:64 |
| BTN_DONE | src/skin/messages/_dialog.py:82 | 引用 | src/skin/messages/_plugin.py:121 |
| BTN_CLOSE_PANEL | src/skin/messages/_dialog.py:83 | 引用 | src/skin/messages/_check.py:88；src/skin/theme/_settings.py:65 |
| BTN_CONFIRM | src/skin/messages/_dialog.py:84 | 引用 | src/skin/theme/_dialogs.py:44；src/skin/theme/_settings.py:63 |
| BTN_VALIDATING | src/skin/messages/_dialog.py:85 | 引用 | src/skin/theme/_settings.py:67 |
| SHUTDOWN_TITLE | src/skin/messages/_dialog.py:88 | 引用 | src/skin/theme/_dialogs.py:41 |
| SHUTDOWN_MSG | src/skin/messages/_dialog.py:89 | 引用 | src/skin/theme/_dialogs.py:42 |
| NOTICE_TITLE | src/skin/messages/_dialog.py:92 | 引用 | src/skin/theme/_dialogs.py:151,158 |
| NOTICE_OK | src/skin/messages/_dialog.py:93 | 引用 | src/skin/theme/_dialogs.py:87,126,152,185；src/ui/_guide/_popup.py:43 |
| NOTICE_FATAL_TITLE | src/skin/messages/_dialog.py:94 | 引用 | src/skin/theme/_dialogs.py:153 |
| NOTICE_FATAL_HEAD | src/skin/messages/_dialog.py:95 | 引用 | src/skin/theme/_dialogs.py:154 |
| NOTICE_FATAL_OK | src/skin/messages/_dialog.py:96 | 引用 | src/skin/theme/_dialogs.py:155 |
| CONFIRM_YES | src/skin/messages/_dialog.py:99 | 引用 | src/ui/_guide/_popup.py:22 |
| CONFIRM_NO | src/skin/messages/_dialog.py:100 | 引用 | src/ui/_guide/_popup.py:23 |
| FILE_APPLY | src/skin/messages/_dialog.py:103 | 引用 | src/skin/theme/_dialogs.py:160 |
| FILE_KEEP | src/skin/messages/_dialog.py:104 | 引用 | src/skin/theme/_dialogs.py:161 |
| RELEASE_NOTES_TITLE | src/skin/messages/_dialog.py:107 | 引用 | src/skin/theme/_dialogs.py:182 |
| RELEASE_NOTES_LOADING | src/skin/messages/_dialog.py:108 | 引用 | src/skin/theme/_dialogs.py:183 |
| RELEASE_NOTES_READY | src/skin/messages/_dialog.py:109 | 引用 | src/skin/theme/_dialogs.py:184 |
| WAIT_TITLE | src/skin/messages/_dialog.py:112 | 引用 | src/skin/theme/_dialogs.py:125 |
| CHECK_VERIFY_TITLE | src/skin/messages/_dialog.py:115 | 引用 | src/skin/theme/_dialogs.py:91 |
| CHECK_VERIFY_HEAD | src/skin/messages/_dialog.py:116 | 引用 | src/skin/theme/_dialogs.py:92 |
| CHECK_VERIFY_HEAD_PASS | src/skin/messages/_dialog.py:117 | 引用 | src/skin/theme/_dialogs.py:93 |
| CHECK_VERIFY_HEAD_FAIL | src/skin/messages/_dialog.py:118 | 引用 | src/skin/theme/_dialogs.py:94 |
| CHECK_DIAG_TITLE | src/skin/messages/_dialog.py:121 | 引用 | src/skin/theme/_dialogs.py:97 |
| CHECK_DIAG_HEAD | src/skin/messages/_dialog.py:122 | 引用 | src/skin/theme/_dialogs.py:98 |
| CHECK_DIAG_HEAD_PASS | src/skin/messages/_dialog.py:123 | 引用 | src/skin/theme/_dialogs.py:99 |
| CHECK_DIAG_HEAD_FAIL | src/skin/messages/_dialog.py:124 | 引用 | src/skin/theme/_dialogs.py:100 |
| CHECK_PROBE_TITLE | src/skin/messages/_dialog.py:127 | 引用 | src/skin/theme/_dialogs.py:103 |
| CHECK_PROBE_HEAD | src/skin/messages/_dialog.py:128 | 引用 | src/skin/theme/_dialogs.py:104 |
| CHECK_PROBE_HEAD_PASS | src/skin/messages/_dialog.py:129 | 引用 | src/skin/theme/_dialogs.py:105 |
| CHECK_PROBE_HEAD_FAIL | src/skin/messages/_dialog.py:130 | 引用 | src/skin/theme/_dialogs.py:106；src/utils/check/_advice.py:75 |
| MARK_PENDING | src/skin/messages/_dialog.py:133 | 引用 | src/skin/theme/_dialogs.py:64 |
| MARK_CHECKING | src/skin/messages/_dialog.py:134 | 引用 | src/skin/theme/_dialogs.py:65 |
| MARK_OK | src/skin/messages/_dialog.py:135 | 引用 | src/skin/theme/_dialogs.py:66 |
| MARK_SKIP | src/skin/messages/_dialog.py:136 | 引用 | src/skin/theme/_dialogs.py:67 |
| MARK_FAIL | src/skin/messages/_dialog.py:137 | 引用 | src/skin/theme/_dialogs.py:68 |
| CHANGE_TITLE | src/skin/messages/_dialog.py:140 | 引用 | src/skin/theme/_dialogs.py:233 |
| CHANGE_TIP | src/skin/messages/_dialog.py:141 | 引用 | src/skin/theme/_dialogs.py:235 |
| CHANGE_COL_KEY | src/skin/messages/_dialog.py:142 | 引用 | src/skin/theme/_dialogs.py:236 |
| CHANGE_COL_ORI | src/skin/messages/_dialog.py:143 | 引用 | src/skin/theme/_dialogs.py:237 |
| CHANGE_COL_MOD | src/skin/messages/_dialog.py:144 | 引用 | src/skin/theme/_dialogs.py:238 |
| CHANGE_RETURN | src/skin/messages/_dialog.py:145 | 引用 | src/skin/theme/_dialogs.py:239 |
| CHANGE_CONFIRM | src/skin/messages/_dialog.py:146 | 引用 | src/skin/theme/_dialogs.py:240 |
| LINK_TITLE | src/skin/messages/_dialog.py:149 | 引用 | src/skin/theme/_dialogs.py:205 |
| LINK_HEAD | src/skin/messages/_dialog.py:150 | 引用 | src/skin/theme/_dialogs.py:206 |
| LINK_ELAPSED | src/skin/messages/_dialog.py:151 | 引用 | src/skin/theme/_dialogs.py:207 |
| LINK_RETRIES | src/skin/messages/_dialog.py:152 | 引用 | src/skin/theme/_dialogs.py:208 |
| LINK_MUTE | src/skin/messages/_dialog.py:153 | 引用 | src/skin/theme/_dialogs.py:209 |
| EngineMessage | src/skin/messages/_engine.py:4 | 引用 | —（该类只作命名空间，用量见其成员行） |
| CREATING | src/skin/messages/_engine.py:11 | 引用 | src/bot/_managers/_service.py:78 |
| STARTING | src/skin/messages/_engine.py:14 | 引用 | src/bot/_service.py:69 |
| STARTED | src/skin/messages/_engine.py:17 | 引用 | src/bot/_managers/_service.py:94 |
| ALREADY_RUNNING | src/skin/messages/_engine.py:20 | 引用 | src/bot/_service.py:66 |
| STOPPING | src/skin/messages/_engine.py:23 | 引用 | src/bot/_managers/_service.py:177 |
| RESTARTING | src/skin/messages/_engine.py:26 | 引用 | src/ui/_dialogs/_restart.py:28 |
| POLLING_START | src/skin/messages/_engine.py:29 | 引用 | src/bot/_service.py:186 |
| POLLING_CANCELLED | src/skin/messages/_engine.py:32 | 引用 | src/bot/_service.py:193 |
| PLUGINS_DONE | src/skin/messages/_engine.py:35 | 引用 | src/bot/_managers/_service.py:137 |
| PLUGIN_OK | src/skin/messages/_engine.py:38 | 引用 | src/bot/_managers/_service.py:141 |
| PLUGIN_FAIL | src/skin/messages/_engine.py:41 | 引用 | src/bot/_managers/_service.py:147 |
| TASK_FAULT | src/skin/messages/_engine.py:44 | 引用 | src/bot/_managers/_service.py:161 |
| TASK_LEDGER_FAULT | src/skin/messages/_engine.py:47 | 引用 | src/bot/_managers/_service.py:170 |
| DOWN | src/skin/messages/_engine.py:50 | 引用 | src/utils/network/_link.py:91 |
| RETRYING | src/skin/messages/_engine.py:53 | 引用 | src/utils/network/_link.py:94 |
| RECOVERED | src/skin/messages/_engine.py:56 | 引用 | src/utils/network/_link.py:104 |
| BLOCK_MUTED | src/skin/messages/_engine.py:59 | 引用 | src/ui/_windows/_link_watcher.py:76 |
| BLOCK_DISMISSED | src/skin/messages/_engine.py:60 | 引用 | src/ui/_windows/_link_watcher.py:78 |
| BLOCK_ROUND_OPEN | src/skin/messages/_engine.py:61 | 引用 | src/ui/_windows/_link_watcher.py:80 |
| ToolbarKey | src/skin/messages/_misc.py:10 | 引用 | —（仅类型注解，不算使用点） |
| SETTINGS | src/skin/messages/_misc.py:16 | 引用 | src/bot/_main.py:156；src/ui/_windows/_controllers/_settings.py:41 |
| DIAGNOSE | src/skin/messages/_misc.py:17 | 引用 | src/ui/_windows/_controllers/_diagnose.py:77 |
| LOG | src/skin/messages/_misc.py:18 | 引用 | src/ui/_windows/_controllers/_system.py:21 |
| RELEASE_NOTES | src/skin/messages/_misc.py:19 | 引用 | src/ui/_windows/_controllers/_release_notes.py:64 |
| CLEAR | src/skin/messages/_misc.py:20 | 引用 | src/ui/_windows/_controllers/_dashboard.py:16；src/ui/_windows/_main_window.py:40 |
| SHUTDOWN | src/skin/messages/_misc.py:21 | 引用 | src/bot/_main.py:157；src/ui/_windows/_controllers/_shutdown.py:34；src/ui/_windows/_main_window.py:40,77,166 |
| MiscMessage | src/skin/messages/_misc.py:24 | 引用 | —（该类只作命名空间，用量见其成员行） |
| STARTUP_FAIL_HINT | src/skin/messages/_misc.py:31 | 引用 | src/bot/_main.py:120 |
| STARTUP_CRASH | src/skin/messages/_misc.py:34 | 引用 | src/bootstrap/_slot.py:247 |
| GUARD_EXEC_ERROR | src/skin/messages/_misc.py:37 | 引用 | src/ui/_windows/_controllers/_decorator.py:35 |
| OPEN_LOGS_FAIL | src/skin/messages/_misc.py:38 | 引用 | src/ui/_windows/_controllers/_system.py:32 |
| UNKNOWN_ERROR | src/skin/messages/_misc.py:39 | 引用 | src/bot/error_guard.py:73 |
| ENTRY_SETTINGS | src/skin/messages/_misc.py:42 | 引用 | src/skin/messages/_dialog.py:14 |
| ENTRY_DIAGNOSE | src/skin/messages/_misc.py:43 | 引用 | src/skin/messages/_dialog.py:121 |
| ENTRY_NOTES | src/skin/messages/_misc.py:44 | 引用 | src/skin/messages/_dialog.py:107 |
| BTN_EDIT | src/skin/messages/_misc.py:47 | 引用 | src/skin/messages/_dialog.py:39；src/skin/messages/_picker.py:33 |
| BTN_CLEAR | src/skin/messages/_misc.py:48 | 引用 | —（仅同文件消费，见 2.x） |
| BTN_LOG | src/skin/messages/_misc.py:49 | 引用 | —（仅同文件消费，见 2.x） |
| BTN_SHUTDOWN | src/skin/messages/_misc.py:50 | 引用 | —（仅同文件消费，见 2.x） |
| ALREADY_RUNNING | src/skin/messages/_misc.py:53 | 引用 | src/skin/theme/_global.py:36 |
| FILE_OUTDATED | src/skin/messages/_misc.py:56 | 引用 | src/skin/theme/_dialogs.py:159 |
| FILE_APPLY_FAIL | src/skin/messages/_misc.py:63 | 引用 | src/skin/theme/_dialogs.py:162 |
| TOOLBAR_BUTTONS | src/skin/messages/_misc.py:66 | 引用 | src/ui/_windows/_assembly.py:26 |
| PickerMessage | src/skin/messages/_picker.py:6 | 引用 | —（该类只作命名空间，用量见其成员行） |
| TITLE | src/skin/messages/_picker.py:14 | 引用 | src/bootstrap/_slot.py:130；src/ui/_guide/_launch.py:35；src/ui/_guide/_picker.py:60 |
| HINT | src/skin/messages/_picker.py:15 | 引用 | src/ui/_guide/_picker.py:71 |
| DELETE_CONFIRM | src/skin/messages/_picker.py:16 | 引用 | src/ui/_guide/_picker.py:214 |
| DELETE_FAIL | src/skin/messages/_picker.py:17 | 引用 | src/ui/_guide/_picker.py:224 |
| RUNNING | src/skin/messages/_picker.py:20 | 引用 | src/ui/_guide/_picker.py:161 |
| BUSY | src/skin/messages/_picker.py:23 | 引用 | src/bootstrap/_slot.py:130 |
| LAUNCHING | src/skin/messages/_picker.py:26 | 引用 | src/ui/_guide/_launch.py:60 |
| LAUNCHING_ELAPSED | src/skin/messages/_picker.py:29 | 引用 | src/ui/_guide/_launch.py:81 |
| BTN_NEW | src/skin/messages/_picker.py:32 | 引用 | src/ui/_guide/_picker.py:78 |
| BTN_EDIT | src/skin/messages/_picker.py:33 | 引用 | src/ui/_guide/_picker.py:80 |
| BTN_DELETE | src/skin/messages/_picker.py:34 | 引用 | src/ui/_guide/_picker.py:82 |
| BTN_START | src/skin/messages/_picker.py:35 | 引用 | src/ui/_guide/_picker.py:93 |
| BTN_PLUGINS | src/skin/messages/_picker.py:36 | 引用 | src/ui/_guide/_picker.py:85 |
| BTN_SYNC | src/skin/messages/_picker.py:37 | 引用 | src/ui/_guide/_picker.py:88 |
| BTN_OK | src/skin/messages/_picker.py:38 | 引用 | src/ui/_guide/_form.py:68 |
| FORM_REMARK_LABEL | src/skin/messages/_picker.py:41 | 引用 | src/ui/_guide/_form.py:101 |
| FORM_OWNER_LABEL | src/skin/messages/_picker.py:42 | 引用 | src/ui/_guide/_form.py:97 |
| FORM_CREDENTIAL_MISSING | src/skin/messages/_picker.py:43 | 引用 | src/ui/_guide/_form.py:213,230,280 |
| FORM_SAVE_FAIL | src/skin/messages/_picker.py:46 | 引用 | src/ui/_guide/_form.py:243,304 |
| NEW_TITLE | src/skin/messages/_picker.py:49 | 引用 | src/ui/_guide/_form.py:140 |
| NEW_PLATFORM_LABEL | src/skin/messages/_picker.py:50 | 引用 | src/ui/_guide/_form.py:149 |
| NEW_PLATFORM_PLACEHOLDER | src/skin/messages/_picker.py:51 | 引用 | src/ui/_guide/_form.py:151 |
| NEW_NEED_PLATFORM | src/skin/messages/_picker.py:52 | 引用 | src/ui/_guide/_form.py:225 |
| PLATFORM_NAMES | src/skin/messages/_picker.py:55 | 引用 | src/ui/_guide/_form.py:37 |
| NEW_NEED_ADAPTER | src/skin/messages/_picker.py:56 | 引用 | src/ui/_guide/_form.py:222 |
| EDIT_TITLE | src/skin/messages/_picker.py:59 | 引用 | src/ui/_guide/_form.py:259 |
| EDIT_PLATFORM_UNKNOWN | src/skin/messages/_picker.py:60 | 引用 | src/ui/_guide/_form.py:275,286 |
| EDIT_CODE_FIXED | src/skin/messages/_picker.py:61 | 引用 | src/ui/_guide/_form.py:293 |
| PlatformMessage | src/skin/messages/_platform.py:4 | 引用 | —（该类只作命名空间，用量见其成员行） |
| TITLE | src/skin/messages/_platform.py:13 | 引用 | src/skin/theme/_dialogs.py:266 |
| HEAD_LOCAL | src/skin/messages/_platform.py:16 | 引用 | src/ui/_guide/_platform.py:39 |
| HEAD_UPGRADABLE | src/skin/messages/_platform.py:17 | 引用 | src/ui/_guide/_platform.py:40 |
| HEAD_ONLINE | src/skin/messages/_platform.py:18 | 引用 | src/ui/_guide/_platform.py:41 |
| SOURCE_TREE_INSTALLED | src/skin/messages/_platform.py:21 | 引用 | src/ui/_guide/_platform_text.py:21 |
| SOURCE_TREE_ONLY | src/skin/messages/_platform.py:22 | 引用 | src/ui/_guide/_platform_text.py:22 |
| SOURCE_NONE | src/skin/messages/_platform.py:23 | 引用 | src/ui/_guide/_platform_text.py:24 |
| LOCAL_INSTALLED | src/skin/messages/_platform.py:26 | 引用 | src/ui/_guide/_platform_text.py:23 |
| LABEL_ORIGIN | src/skin/messages/_platform.py:29 | 引用 | src/ui/_guide/_platform_block.py:93 |
| ORIGIN_WHEEL | src/skin/messages/_platform.py:30 | 引用 | src/ui/_guide/_platform_text.py:29 |
| ORIGIN_CATALOG | src/skin/messages/_platform.py:31 | 引用 | src/ui/_guide/_platform_text.py:30 |
| ORIGIN_TREE | src/skin/messages/_platform.py:32 | 引用 | src/ui/_guide/_platform_text.py:31 |
| LABEL_SOURCE | src/skin/messages/_platform.py:35 | 引用 | src/ui/_guide/_platform_block.py:89 |
| LABEL_VERSION | src/skin/messages/_platform.py:36 | 引用 | src/ui/_guide/_platform_block.py:85,94 |
| LABEL_DEPS | src/skin/messages/_platform.py:37 | 引用 | src/ui/_guide/_platform_block.py:98 |
| LABEL_ACTION | src/skin/messages/_platform.py:38 | 引用 | src/ui/_guide/_platform_block.py:132 |
| NAME_SDK | src/skin/messages/_platform.py:41 | 引用 | src/ui/_guide/_platform_text.py:41 |
| NAME_ADAPTER | src/skin/messages/_platform.py:42 | 引用 | src/ui/_guide/_platform_text.py:41 |
| LINE_VERSIONS | src/skin/messages/_platform.py:45 | 引用 | src/ui/_guide/_platform_text.py:74 |
| LINE_VERSIONS_ABSENT | src/skin/messages/_platform.py:46 | 引用 | src/ui/_guide/_platform_text.py:72 |
| LINE_ABSENT | src/skin/messages/_platform.py:47 | 引用 | src/ui/_guide/_platform_text.py:70 |
| REQUIRES_NONE | src/skin/messages/_platform.py:50 | 引用 | src/services/env_setup/platform_state.py:170 |
| REQUIRES_NO_SDK | src/skin/messages/_platform.py:51 | 引用 | src/services/env_setup/platform_state.py:174 |
| REQUIRES_MET | src/skin/messages/_platform.py:52 | 引用 | src/services/env_setup/platform_state.py:181 |
| REQUIRES_GAP | src/skin/messages/_platform.py:53 | 引用 | src/services/env_setup/platform_state.py:181 |
| REQUIRES_UNREADABLE | src/skin/messages/_platform.py:54 | 引用 | src/services/env_setup/platform_state.py:178 |
| NEED_SDK_INSTALL | src/skin/messages/_platform.py:57 | 引用 | src/services/env_setup/platform_state.py:104 |
| NEED_SDK_UPDATE | src/skin/messages/_platform.py:58 | 引用 | src/services/env_setup/platform_state.py:111 |
| SDK_TOO_NEW | src/skin/messages/_platform.py:59 | 引用 | src/services/env_setup/platform_state.py:109 |
| BTN_INSTALL | src/skin/messages/_platform.py:62 | 引用 | src/ui/_guide/_platform_text.py:108 |
| BTN_APPLY | src/skin/messages/_platform.py:63 | 引用 | src/ui/_guide/_platform_text.py:108 |
| BTN_OTHER_VERSIONS | src/skin/messages/_platform.py:66 | 引用 | src/ui/_guide/_platform_block.py:137 |
| VERSIONS_TITLE | src/skin/messages/_platform.py:69 | 引用 | src/ui/_guide/_versions_dialog.py:56 |
| BTN_INSTALL_THIS | src/skin/messages/_platform.py:70 | 引用 | src/ui/_guide/_versions_dialog.py:78,154 |
| BTN_CANNOT_INSTALL | src/skin/messages/_platform.py:71 | 引用 | src/ui/_guide/_versions_dialog.py:110,145,152 |
| WAIT_VERSIONS | src/skin/messages/_platform.py:74 | 引用 | src/ui/_guide/_versions_dialog.py:70 |
| VERSIONS_FETCH_FAILED | src/skin/messages/_platform.py:75 | 引用 | src/ui/_guide/_versions_task.py:38,44 |
| VERSION_CURRENT | src/skin/messages/_platform.py:78 | 引用 | src/ui/_guide/_platform_text.py:85 |
| VERSION_LOCAL | src/skin/messages/_platform.py:79 | 引用 | src/ui/_guide/_platform_text.py:86 |
| VERSION_NETWORK | src/skin/messages/_platform.py:80 | 引用 | src/ui/_guide/_platform_text.py:87 |
| BTN_UPDATE_ALL | src/skin/messages/_platform.py:83 | 引用 | src/ui/_guide/_platform.py:75 |
| REJECTS_HEAD | src/skin/messages/_platform.py:84 | 引用 | src/ui/_guide/_platform.py:163 |
| WAIT_CATALOG | src/skin/messages/_platform.py:87 | 引用 | src/ui/_guide/_platform.py:128 |
| WAIT_INSTALL | src/skin/messages/_platform.py:90 | 引用 | src/ui/_guide/_platform_flow.py:39 |
| WAIT_REMOVE | src/skin/messages/_platform.py:91 | 引用 | src/ui/_guide/_platform_flow.py:86 |
| APPLY_MISMATCH | src/skin/messages/_platform.py:94 | 引用 | src/services/env_setup/_wheel_install.py:112 |
| INSTALL_SDK_GAP | src/skin/messages/_platform.py:97 | 引用 | src/services/env_setup/platform_apply.py:100 |
| INSTALL_SDK_ABSENT | src/skin/messages/_platform.py:98 | 引用 | src/services/env_setup/platform_apply.py:102 |
| FETCH_FAILED | src/skin/messages/_platform.py:101 | 引用 | src/ui/_guide/_catalog_task.py:34,39 |
| INSTALL_DONE | src/skin/messages/_platform.py:104 | 引用 | src/ui/_guide/_platform_flow.py:54 |
| INSTALL_PART_FAIL | src/skin/messages/_platform.py:105 | 引用 | src/ui/_guide/_platform_flow.py:45 |
| INSTALL_BLANK | src/skin/messages/_platform.py:106 | 引用 | src/ui/_guide/_platform_flow.py:47 |
| BTN_UNINSTALL | src/skin/messages/_platform.py:109 | 引用 | src/ui/_guide/_platform_block.py:165 |
| UNINSTALL_ASK | src/skin/messages/_platform.py:112 | 引用 | src/ui/_guide/_platform_flow.py:80 |
| UNINSTALL_BLOCKED | src/skin/messages/_platform.py:115 | 引用 | src/ui/_guide/_platform_flow.py:71 |
| UNINSTALL_DONE | src/skin/messages/_platform.py:116 | 引用 | src/ui/_guide/_platform_flow.py:95 |
| REMOVE_FAILED | src/skin/messages/_platform.py:119 | 引用 | src/services/env_setup/deps_install.py:46,56 |
| PluginMessage | src/skin/messages/_plugin.py:6 | 引用 | —（该类只作命名空间，用量见其成员行） |
| TITLE | src/skin/messages/_plugin.py:13 | 引用 | src/ui/_guide/_panel.py:91 |
| ROW_BUNDLED | src/skin/messages/_plugin.py:16 | 引用 | src/ui/_guide/_panel.py:213 |
| BTN_CONFLICT | src/skin/messages/_plugin.py:19 | 引用 | src/ui/_guide/_panel.py:163,184 |
| BTN_DUP_NAME | src/skin/messages/_plugin.py:22 | 引用 | src/ui/_guide/_panel.py:155 |
| CONFLICT_NAME | src/skin/messages/_plugin.py:23 | 引用 | src/ui/_guide/_panel.py:154 |
| CONFLICT_TAKEN | src/skin/messages/_plugin.py:24 | 引用 | src/ui/_guide/_conflict.py:84 |
| STATUS_INSTALLED | src/skin/messages/_plugin.py:27 | 引用 | src/ui/_guide/_panel.py:77 |
| STATUS_MISSING | src/skin/messages/_plugin.py:28 | 引用 | src/ui/_guide/_panel.py:80 |
| STATUS_DEV_SKIP | src/skin/messages/_plugin.py:29 | 引用 | src/ui/_guide/_panel.py:79 |
| BTN_COMMAND | src/skin/messages/_plugin.py:32 | 引用 | src/ui/_guide/_conflict.py:134 |
| COMMAND_LINE | src/skin/messages/_plugin.py:33 | 引用 | src/ui/_guide/_conflict.py:111 |
| COMMAND_NONE | src/skin/messages/_plugin.py:34 | 引用 | src/ui/_guide/_conflict.py:115 |
| SEARCH_PLACEHOLDER | src/skin/messages/_plugin.py:37 | 引用 | src/ui/_guide/_search.py:70 |
| SEARCH_SCOPE_ALL | src/skin/messages/_plugin.py:38 | 引用 | src/ui/_guide/_search.py:74 |
| SEARCH_SCOPE_NAME | src/skin/messages/_plugin.py:39 | 引用 | src/ui/_guide/_search.py:75 |
| SEARCH_SCOPE_CMD | src/skin/messages/_plugin.py:40 | 引用 | src/ui/_guide/_search.py:76 |
| SEARCH_EMPTY | src/skin/messages/_plugin.py:41 | 引用 | src/ui/_guide/_search.py:79 |
| PANEL_NEED_CODE | src/skin/messages/_plugin.py:44 | 引用 | src/ui/_guide/_panel.py:312 |
| PROGRESS_RUNTIME | src/skin/messages/_plugin.py:47 | 引用 | src/ui/_guide/_panel.py:292；src/ui/_guide/_startup.py:70 |
| STAGE_COMPILE | src/skin/messages/_plugin.py:50 | 引用 | src/services/env_setup/deps_install.py:173 |
| STAGE_SYNC | src/skin/messages/_plugin.py:51 | 引用 | src/services/env_setup/deps_install.py:184 |
| STARTUP_INSTALL | src/skin/messages/_plugin.py:54 | 引用 | src/ui/_guide/_startup.py:49 |
| SETTLE_TITLE | src/skin/messages/_plugin.py:57 | 引用 | src/ui/_guide/_maintain.py:38,53；src/ui/_guide/_panel.py:297；src/ui/_guide/_startup.py:76 |
| STARTUP_FAIL | src/skin/messages/_plugin.py:58 | 引用 | src/ui/_guide/_startup.py:77 |
| SAVE_FAIL | src/skin/messages/_plugin.py:61 | 引用 | src/ui/_guide/_panel.py:298 |
| BTN_SAVE_START | src/skin/messages/_plugin.py:64 | 引用 | src/ui/_guide/_panel.py:116 |
| INDEX_RETRY | src/skin/messages/_plugin.py:67 | 引用 | src/services/env_setup/subprocess_ops.py:97 |
| INDEX_RETRY_NOTE | src/skin/messages/_plugin.py:68 | 引用 | src/services/env_setup/subprocess_ops.py:98 |
| HEARTBEAT_MARK | src/skin/messages/_plugin.py:71 | 引用 | src/ui/_guide/_progress.py:133,144 |
| HEARTBEAT | src/skin/messages/_plugin.py:74 | 引用 | src/services/env_setup/subprocess_ops.py:158 |
| PROC_FAIL | src/skin/messages/_plugin.py:77 | 引用 | src/services/env_setup/subprocess_ops.py:230 |
| PROC_FAIL_FALLBACK | src/skin/messages/_plugin.py:78 | 引用 | src/services/env_setup/subprocess_ops.py:229 |
| RESOLVE_FAIL | src/skin/messages/_plugin.py:81 | 引用 | src/services/env_setup/subprocess_ops.py:89,224 |
| TASK_FAIL | src/skin/messages/_plugin.py:84 | 引用 | src/ui/_guide/_progress.py:73 |
| ASSET_BAD | src/skin/messages/_plugin.py:87 | 引用 | src/services/env_setup/assets.py:64 |
| DEV_MANUAL | src/skin/messages/_plugin.py:90 | 引用 | src/services/env_setup/subprocess_ops.py:61 |
| DEV_SYNC | src/skin/messages/_plugin.py:91 | 引用 | src/services/env_setup/deps_install.py:149 |
| SYNC_WARNING | src/skin/messages/_plugin.py:94 | 引用 | src/ui/_guide/_maintain.py:38 |
| KEEP_CONFLICT | src/skin/messages/_plugin.py:99 | 引用 | src/services/env_setup/deps_keep.py:88 |
| PROGRESS_SYNC | src/skin/messages/_plugin.py:104 | 引用 | src/ui/_guide/_maintain.py:41 |
| MENU_PLATFORM | src/skin/messages/_plugin.py:107 | 引用 | src/ui/_guide/_form.py:157；src/ui/_guide/_maintain.py:66 |
| MENU_SYNC | src/skin/messages/_plugin.py:108 | 引用 | src/ui/_guide/_maintain.py:68 |
| MENU_CACHE | src/skin/messages/_plugin.py:109 | 引用 | src/ui/_guide/_maintain.py:70 |
| CACHE_WARNING | src/skin/messages/_plugin.py:112 | 引用 | src/ui/_guide/_maintain.py:53 |
| PROGRESS_CACHE | src/skin/messages/_plugin.py:117 | 引用 | src/ui/_guide/_maintain.py:56 |
| BTN_RUNNING | src/skin/messages/_plugin.py:120 | 引用 | src/ui/_guide/_progress.py:103 |
| BTN_DONE | src/skin/messages/_plugin.py:121 | 引用 | src/ui/_guide/_progress.py:152 |
| VersionMessage | src/skin/messages/_version.py:7 | 引用 | —（该类只作命名空间，用量见其成员行） |
| CRASH | src/skin/messages/_version.py:14 | 引用 | src/skin/theme/_dialogs.py:128 |
| LOCAL_MISS | src/skin/messages/_version.py:17 | 引用 | src/services/release_feed.py:103 |
| LOCAL_BROKEN | src/skin/messages/_version.py:18 | 引用 | src/services/release_feed.py:107,110 |
| REMOTE_BROKEN | src/skin/messages/_version.py:19 | 引用 | src/services/release_feed.py:122,168,179,259,281 |
| REMOTE_ADDRESS | src/skin/messages/_version.py:20 | 引用 | src/services/release_feed.py:92 |

小计 392 处。

### 3.3 `src/skin/qss`

| 对象 | 定义处 | 形态 | 该处消费点 |
| :--- | :--- | :--- | :--- |
| Qss | src/skin/qss/_base.py:13 | 引用 | src/skin/qss/_business.py:81；src/skin/qss/_combo.py:24；src/skin/qss/_dialog.py:133,138；src/skin/qss/_global.py:79；src/skin/qss/_guide.py:182；src/skin/qss/_settings.py:200,205 |
| DIALOG_BASE_QSS | src/skin/qss/_base.py:16 | 引用 | src/skin/qss/_settings.py:181 |
| DIALOG_LABEL_QSS | src/skin/qss/_base.py:22 | 引用 | src/skin/qss/_settings.py:184 |
| DIALOG_PREVIEW_QSS | src/skin/qss/_base.py:28 | 引用 | src/skin/qss/_settings.py:185 |
| WAIT_QSS | src/skin/qss/_base.py:34 | 引用 | src/skin/qss/_business.py:76；src/skin/qss/_dialog.py:128 |
| with_dialog_base | src/skin/qss/_base.py:41 | 引用 | src/skin/qss/_business.py:68,76；src/skin/qss/_dialog.py:118,123,128,143 |
| _ERROR_LABEL_QSS | src/skin/qss/_business.py:20 | 引用 | —（仅同文件消费，见 2.x） |
| _CHANGE_TABLE_QSS | src/skin/qss/_business.py:23 | 引用 | —（仅同文件消费，见 2.x） |
| _CHECK_TABLE_QSS | src/skin/qss/_business.py:52 | 引用 | —（仅同文件消费，见 2.x） |
| build_change_dialog_qss | src/skin/qss/_business.py:66 | 引用 | src/ui/_dialogs/_file/_resolve.py:57；src/ui/_dialogs/_settings/_change.py:39 |
| build_check_dialog_qss | src/skin/qss/_business.py:71 | 引用 | src/ui/_dialogs/_check.py:91 |
| build_error_label_qss | src/skin/qss/_business.py:79 | 引用 | src/ui/_dialogs/_settings/__init__.py:117；src/ui/_dialogs/_settings/_field.py:48 |
| _BORDER_WIDTH | src/skin/qss/_buttons.py:22 | 引用 | —（仅同文件消费，见 2.x） |
| _Metrics | src/skin/qss/_buttons.py:26 | 引用 | —（仅同文件消费，见 2.x） |
| _Look | src/skin/qss/_buttons.py:37 | 引用 | —（仅同文件消费，见 2.x） |
| _METRICS | src/skin/qss/_buttons.py:52 | 引用 | —（仅同文件消费，见 2.x） |
| _SOLID_PRIMARY | src/skin/qss/_buttons.py:59 | 引用 | —（仅同文件消费，见 2.x） |
| _SOLID_DANGER | src/skin/qss/_buttons.py:66 | 引用 | —（仅同文件消费，见 2.x） |
| _SOLID_NEUTRAL | src/skin/qss/_buttons.py:73 | 引用 | —（仅同文件消费，见 2.x） |
| _COMPACT_NEUTRAL | src/skin/qss/_buttons.py:76 | 引用 | —（仅同文件消费，见 2.x） |
| _COMPACT_DANGER | src/skin/qss/_buttons.py:84 | 引用 | —（仅同文件消费，见 2.x） |
| _OUTLINE | src/skin/qss/_buttons.py:92 | 引用 | —（仅同文件消费，见 2.x） |
| _DELETE | src/skin/qss/_buttons.py:101 | 引用 | —（仅同文件消费，见 2.x） |
| _COMBOS | src/skin/qss/_buttons.py:111 | 引用 | —（仅同文件消费，见 2.x） |
| _RESET_QSS | src/skin/qss/_buttons.py:125 | 引用 | —（仅同文件消费，见 2.x） |
| _SHAPED_QSS | src/skin/qss/_buttons.py:150 | 引用 | —（仅同文件消费，见 2.x） |
| _base_block | src/skin/qss/_buttons.py:186 | 引用 | —（仅同文件消费，见 2.x） |
| _state_block | src/skin/qss/_buttons.py:205 | 引用 | —（仅同文件消费，见 2.x） |
| _combo_qss | src/skin/qss/_buttons.py:211 | 引用 | —（仅同文件消费，见 2.x） |
| _disabled_qss | src/skin/qss/_buttons.py:230 | 引用 | —（仅同文件消费，见 2.x） |
| build_button_qss | src/skin/qss/_buttons.py:242 | 引用 | src/skin/qss/_base.py:49；src/skin/qss/_dialog.py:133,138；src/skin/qss/_global.py:70；src/skin/qss/_guide.py:170；src/skin/qss/_settings.py:189,195 |
| build_combo_qss | src/skin/qss/_combo.py:6 | 引用 | src/skin/qss/_guide.py:49；src/skin/qss/_settings.py:110 |
| _SHUTDOWN_WINDOW_QSS | src/skin/qss/_dialog.py:23 | 引用 | —（仅同文件消费，见 2.x） |
| _LINK_WINDOW_QSS | src/skin/qss/_dialog.py:33 | 引用 | —（仅同文件消费，见 2.x） |
| _RELEASE_NOTES_LIST_QSS | src/skin/qss/_dialog.py:48 | 引用 | —（仅同文件消费，见 2.x） |
| _RELEASE_NOTES_VIEW_QSS | src/skin/qss/_dialog.py:75 | 引用 | —（仅同文件消费，见 2.x） |
| _PLATFORM_BLOCK_QSS | src/skin/qss/_dialog.py:86 | 引用 | —（仅同文件消费，见 2.x） |
| _NOTICE_SCROLL_QSS | src/skin/qss/_dialog.py:105 | 引用 | —（仅同文件消费，见 2.x） |
| build_notice_dialog_qss | src/skin/qss/_dialog.py:116 | 引用 | src/ui/_dialogs/_file/_sync.py:36；src/ui/_dialogs/_notice.py:58 |
| build_release_notes_dialog_qss | src/skin/qss/_dialog.py:121 | 引用 | src/ui/_dialogs/_release_notes.py:37；src/ui/_guide/_versions_dialog.py:57 |
| build_wait_dialog_qss | src/skin/qss/_dialog.py:126 | 引用 | src/ui/_dialogs/_wait.py:39 |
| build_shutdown_dialog_qss | src/skin/qss/_dialog.py:131 | 引用 | src/ui/_dialogs/_shutdown.py:31 |
| build_link_dialog_qss | src/skin/qss/_dialog.py:136 | 引用 | src/ui/_dialogs/_link.py:34 |
| build_platform_dialog_qss | src/skin/qss/_dialog.py:141 | 引用 | src/ui/_guide/_platform.py:63 |
| _BODY_QSS | src/skin/qss/_global.py:16 | 引用 | —（仅同文件消费，见 2.x） |
| _TOOLBAR_QSS | src/skin/qss/_global.py:22 | 引用 | —（仅同文件消费，见 2.x） |
| _DASHBOARD_QSS | src/skin/qss/_global.py:29 | 引用 | —（仅同文件消费，见 2.x） |
| _SCROLLBAR_QSS | src/skin/qss/_global.py:40 | 引用 | —（仅同文件消费，见 2.x） |
| _GLOBAL_QSS | src/skin/qss/_global.py:66 | 引用 | —（仅同文件消费，见 2.x） |
| build_global_qss | src/skin/qss/_global.py:77 | 引用 | src/ui/_windows/_assembly.py:25 |
| _BORDER_PX | src/skin/qss/_guide.py:19 | 引用 | —（仅同文件消费，见 2.x） |
| _DARK_QSS | src/skin/qss/_guide.py:22 | 引用 | —（仅同文件消费，见 2.x） |
| _INPUT_QSS | src/skin/qss/_guide.py:33 | 引用 | —（仅同文件消费，见 2.x） |
| _COMBO_QSS | src/skin/qss/_guide.py:49 | 引用 | —（仅同文件消费，见 2.x） |
| _MENU_QSS | src/skin/qss/_guide.py:63 | 引用 | —（仅同文件消费，见 2.x） |
| _LIST_QSS | src/skin/qss/_guide.py:86 | 引用 | —（仅同文件消费，见 2.x） |
| _SCROLL_QSS | src/skin/qss/_guide.py:118 | 引用 | —（仅同文件消费，见 2.x） |
| _PROGRESS_QSS | src/skin/qss/_guide.py:144 | 引用 | —（仅同文件消费，见 2.x） |
| _LAUNCH_QSS | src/skin/qss/_guide.py:153 | 引用 | —（仅同文件消费，见 2.x） |
| _BOOTSTRAP_QSS | src/skin/qss/_guide.py:165 | 引用 | —（仅同文件消费，见 2.x） |
| build_bootstrap_qss | src/skin/qss/_guide.py:180 | 引用 | src/ui/_guide/_form.py:56；src/ui/_guide/_launch.py:38；src/ui/_guide/_panel.py:105；src/ui/_guide/_picker.py:66；src/ui/_guide/_popup.py:57；src/ui/_guide/_progress.py:93 |
| _TAB_QSS | src/skin/qss/_settings.py:22 | 引用 | —（仅同文件消费，见 2.x） |
| _CATEGORY_QSS | src/skin/qss/_settings.py:56 | 引用 | —（仅同文件消费，见 2.x） |
| _LINEEDIT_QSS | src/skin/qss/_settings.py:80 | 引用 | —（仅同文件消费，见 2.x） |
| _TEXTEDIT_QSS | src/skin/qss/_settings.py:94 | 引用 | —（仅同文件消费，见 2.x） |
| _COMBO_QSS | src/skin/qss/_settings.py:110 | 引用 | —（仅同文件消费，见 2.x） |
| _SCROLL_QSS | src/skin/qss/_settings.py:124 | 引用 | —（仅同文件消费，见 2.x） |
| _LIST_ITEM_QSS | src/skin/qss/_settings.py:152 | 引用 | —（仅同文件消费，见 2.x） |
| _SETTINGS_DIALOG_QSS | src/skin/qss/_settings.py:179 | 引用 | —（仅同文件消费，见 2.x） |
| _SETTINGS_LIST_QSS | src/skin/qss/_settings.py:195 | 引用 | —（仅同文件消费，见 2.x） |
| build_settings_dialog_qss | src/skin/qss/_settings.py:198 | 引用 | src/ui/_dialogs/_file/_edit.py:34；src/ui/_dialogs/_file/_panel.py:31；src/ui/_dialogs/_settings/__init__.py:109；src/ui/_dialogs/_settings/_list_widget.py:126 |
| build_settings_list_qss | src/skin/qss/_settings.py:203 | 引用 | src/ui/_dialogs/_settings/_list_widget.py:36 |

小计 53 处。

### 3.4 `src/data（迁移）`

| 对象 | 定义处 | 形态 | 该处消费点 |
| :--- | :--- | :--- | :--- |
| _TABLES | src/data/_migrations/_0001_baseline.py:10 | 引用 | —（仅同文件消费，见 2.x） |
| apply | src/data/_migrations/_0001_baseline.py:115 | 调用（动态分发） | src/data/_migrations/_runner.py:65（`module.apply(conn)`，一处轮询四脚本） |
| _DEAD_COLUMNS | src/data/_migrations/_0002_purge_task_surplus.py:11 | 引用 | —（仅同文件消费，见 2.x） |
| _DROPPED_INDEXES | src/data/_migrations/_0002_purge_task_surplus.py:22 | 引用 | —（仅同文件消费，见 2.x） |
| _TASK_INDEX | src/data/_migrations/_0002_purge_task_surplus.py:29 | 引用 | —（仅同文件消费，见 2.x） |
| apply | src/data/_migrations/_0002_purge_task_surplus.py:34 | 调用（动态分发） | src/data/_migrations/_runner.py:65（`module.apply(conn)`，一处轮询四脚本） |
| _has_column | src/data/_migrations/_0002_purge_task_surplus.py:46 | 引用 | —（仅同文件消费，见 2.x） |
| _DEAD_COLUMNS | src/data/_migrations/_0003_purge_session_surplus.py:9 | 引用 | —（仅同文件消费，见 2.x） |
| apply | src/data/_migrations/_0003_purge_session_surplus.py:16 | 调用（动态分发） | src/data/_migrations/_runner.py:65（`module.apply(conn)`，一处轮询四脚本） |
| _has_column | src/data/_migrations/_0003_purge_session_surplus.py:23 | 引用 | —（仅同文件消费，见 2.x） |
| apply | src/data/_migrations/_0004_drop_session_summary.py:9 | 调用（动态分发） | src/data/_migrations/_runner.py:65（`module.apply(conn)`，一处轮询四脚本） |
| _has_column | src/data/_migrations/_0004_drop_session_summary.py:15 | 引用 | —（仅同文件消费，见 2.x） |
| SUPPORTED_SCHEMA | src/data/_migrations/_runner.py:29 | 引用 | src/bot/_managers/_initialization.py:149 |
| _MIGRATIONS | src/data/_migrations/_runner.py:32 | 引用 | —（仅同文件消费，见 2.x） |
| _BACKUP_KEEP | src/data/_migrations/_runner.py:39 | 引用 | —（仅同文件消费，见 2.x） |
| _BACKUP_STAMP | src/data/_migrations/_runner.py:42 | 引用 | —（仅同文件消费，见 2.x） |
| _BACKUP_SUFFIX | src/data/_migrations/_runner.py:44 | 引用 | —（仅同文件消费，见 2.x） |
| _VERSION_TABLE | src/data/_migrations/_runner.py:45 | 引用 | —（仅同文件消费，见 2.x） |
| run_migrations | src/data/_migrations/_runner.py:48 | 引用 | src/bot/_managers/_initialization.py:146 |
| check_schema_compatible | src/data/_migrations/_runner.py:73 | 引用 | src/bot/_managers/_initialization.py:147 |
| purge_dead_tasks | src/data/_migrations/_runner.py:78 | 引用 | src/services/tasks/_ledger.py:116 |
| _current_version | src/data/_migrations/_runner.py:93 | 引用 | —（仅同文件消费，见 2.x） |
| _has_tables | src/data/_migrations/_runner.py:110 | 引用 | —（仅同文件消费，见 2.x） |
| _backup | src/data/_migrations/_runner.py:119 | 引用 | —（仅同文件消费，见 2.x） |
| _checksum | src/data/_migrations/_runner.py:141 | 引用 | —（仅同文件消费，见 2.x） |

小计 8 处。

### 3.5 `src/data（sqlite 层）`

| 对象 | 定义处 | 形态 | 该处消费点 |
| :--- | :--- | :--- | :--- |
| _connections | src/data/_sqlite/_connection.py:15 | 引用 | —（仅同文件消费，见 2.x） |
| get_connection | src/data/_sqlite/_connection.py:18 | 引用 | src/bot/_access_host.py:22；src/bot/_managers/_initialization.py:144；src/services/tasks/_ledger.py:122 |
| close_all | src/data/_sqlite/_connection.py:37 | 引用 | src/bot/_managers/_initialization.py:145 |
| Repositories | src/data/_sqlite/_factory.py:24 | 引用 | —（仅类型注解，不算使用点） |
| build_repositories | src/data/_sqlite/_factory.py:33 | 引用 | src/bot/_access_host.py:23；src/services/tasks/_ledger.py:123 |
| SqliteGrantRepository | src/data/_sqlite/_grant.py:14 | 引用 | src/data/_sqlite/_factory.py:39 |
| SqliteMediaRepository | src/data/_sqlite/_media.py:16 | 引用 | src/data/_sqlite/_factory.py:38 |
| _split_container_segment | src/data/_sqlite/_media.py:84 | 引用 | —（仅同文件消费，见 2.x） |
| SqlitePrincipalRepository | src/data/_sqlite/_principal.py:15 | 引用 | src/data/_sqlite/_factory.py:36 |
| _to_dto | src/data/_sqlite/_principal.py:47 | 引用 | —（无生产消费者，见第五节） |
| _TASK_COLUMNS | src/data/_sqlite/_task.py:30 | 引用 | —（仅同文件消费，见 2.x） |
| _ALLOWED_TRANSITIONS | src/data/_sqlite/_task.py:33 | 引用 | —（仅同文件消费，见 2.x） |
| SqliteTaskRepository | src/data/_sqlite/_task.py:41 | 引用 | src/data/_sqlite/_factory.py:37 |
| _encode_payload | src/data/_sqlite/_task.py:151 | 引用 | —（仅同文件消费，见 2.x） |
| _decode_payload | src/data/_sqlite/_task.py:156 | 引用 | —（仅同文件消费，见 2.x） |
| _encode_ref | src/data/_sqlite/_task.py:161 | 引用 | —（仅同文件消费，见 2.x） |

小计 10 处。

**全节合计 1217 处**：静态可达 1213 处，另 `data` 四个迁移脚本的 `apply` 各以 `module.apply(conn)` 动态分发单列 1 处；第一节基数按静态可达计 1213。

## 四、重复候选

比对步骤：先做规范化精确比对（AST 去注释与缩进后同体、f-string 逐字符展开后同串），再人工看近似与同用途。QSS 长串、SQL 建表串、docstring 里的相同长串一律按语义判，不因字面相同直接记 D0。D 档：D0 规范化精确相同、D1 近似（值或结构相同、写法/选择器不同）、D2 同用途不同实现、D3 跨边界副本、D4 同字面不同义。

### 4.1 D0/D1/D2 同层候选（22 条，另 10a/10b/14b 为拆分项）

| 编号 | 类别 | 甲侧 | 乙侧 | 证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | MIGRATE | src/data/_migrations/_0002_purge_task_surplus.py:46 | src/data/_migrations/_0003_purge_session_surplus.py:23、src/data/_migrations/_0004_drop_session_summary.py:15 | 三份 `_has_column` 的 AST 函数体完全一致（`PRAGMA table_info({table})` 取列、`any(row["name"] == column)` 判存），仅 docstring 同、参数同 | D0 | src/data/_migrations/_schema.py（新增私有助手，三脚本共用） | 高（同体）；是否允许改动历史迁移脚本需另拍板，若要求快照自洽则降为观察项 | 
| 2 | TOOL | src/data/_sqlite/_grant.py:17 | src/data/_sqlite/_media.py:19、_principal.py:18、_task.py:44 | 四个仓储 `__init__` 的 AST 体全同（`self._conn = conn`），四类同构 | D0 | src/data/_sqlite/_base.py 基类（或 dataclass 继承），四类各删一段样板 | 高 |
| 3 | UI | src/skin/qss/_base.py:16-19 `DIALOG_BASE_QSS` | src/skin/qss/_business.py:53-55 | 两处都是 `QDialog{background-color:BODY.bg}`；检查窗没走 `with_dialog_base`，自拼首段 | D1 | 让 `build_check_dialog_qss` 走 `qss/_base.py` 的 `with_dialog_base` | 高 |
| 4 | UI | src/skin/theme/_dialogs.py:83-84（CheckDialogTheme） | src/skin/theme/_dialogs.py:121-122（WaitDialogTheme） | `spinner_frames` 盲文串与 `tick_ms = 120` 两行声明逐字不差（无注释） | D0 | 提到 `FiveStateDialogTheme` 基类字段或模块级常量 | 高 |
| 5 | UI | src/skin/theme/_dialogs.py:37 | src/skin/theme/_dialogs.py:199、src/skin/theme/_settings.py:115 | `"Microsoft YaHei"` 三处硬写，字段名各异（font_name / font_name / error_font_family） | D0 | theme 模块一处常量，三处引用（如 `FONT_FAMILY`） | 高 |
| 6 | UI | src/skin/theme/_dialogs.py:151 `title` | src/skin/theme/_dialogs.py:158 `file_title` | 同窗两字段都取 `DialogMessage.NOTICE_TITLE`，字面同源但角色不同（窗标题/表单区标题） | D1 | 保留一个字段，或给 file_title 换专用文案 | 中 |
| 7 | MSG | src/skin/messages/_plugin.py:104 `PROGRESS_SYNC` | src/skin/messages/_plugin.py:108 `MENU_SYNC` | 同为 `"同步重建环境"`：进度窗标题与右键菜单项共用一词 | D1 | 菜单项直接复用 `PROGRESS_SYNC`（单源） | 中 |
| 8 | MSG | src/skin/messages/_plugin.py:109 `MENU_CACHE` | src/skin/messages/_plugin.py:117 `PROGRESS_CACHE` | 同为 `"清理下载缓存"`，同上关系 | D1 | 复用 `PROGRESS_CACHE` | 中 |
| 9 | UI | src/skin/theme/_dialogs.py:47-48（ShutdownDialogTheme） | src/skin/theme/_dialogs.py:212-213（LinkDialogTheme） | `bg_color="#2b2b2b"`、`text_color="#ffffff"` 两窗同值；两窗都是无标题条深色小窗 | D1 | 共享弹窗底色常量（PALETTE 或 theme 一处分组常量） | 中 |
| 10 | UI | src/skin/qss/_global.py:40-64 `_SCROLLBAR_QSS` | src/skin/qss/_settings.py:129-149 `_SCROLL_QSS` | 五段声明逐条同值（宽/留白/圆角/最小滑块高/悬停色），差异只在选择器前缀 `QScrollArea >` 与底色令牌（SCROLLBAR.bg vs TOOLBAR.bg），settings 侧缺 add-page 段 | D1 | `qss/_base.py` 出 `scrollbar_qss(prefix, bg)`，两处调用 | 高 |
| 10a | UI | src/skin/qss/_global.py:22-27 `_TOOLBAR_QSS` | src/skin/qss/_settings.py:129-134 | 10 的 settings 侧底色直接取 `TOOLBAR.bg`，等于把工具栏底当作滚动条底 | D1 | 归入 10 的参数化 | 中 |
| 10b | UI | src/skin/qss/_guide.py:118-141 `_SCROLL_QSS` | src/skin/qss/_global.py:40-64 | 同用途第三份：宽 10、圆角 5、最小滑块 20 硬写；handle 取 `SURFACE.hover_bg`、悬停取 `SURFACE.border_color`，与 `SCROLLBAR.handle_bg=#555555`/`handle_hover_bg=#777777` 不同值；且多一段 add-page | D2 | 引导期改用 `ScrollbarTheme` 令牌，走 10 的模板 | 中 |
| 11 | UI | src/skin/qss/_dialog.py:75-82 `_RELEASE_NOTES_VIEW_QSS` | src/skin/qss/_business.py:57-63 | `QTextEdit` 五条声明（背景 TOOLBAR.bg、文字 BODY.color、边框、圆角、内边距）逐字相同，仅 objectName 不同 | D1 | 抽共用片段（如 `DIALOG_TEXTEDIT_QSS`）拼进两侧 | 高 |
| 12 | UI | src/skin/qss/_settings.py:94-107 `_TEXTEDIT_QSS` | 11 的两侧 | 同为 QTextEdit 规则，多 `selection-*` 两条与 `:focus` 换边框色；通用选择器无 objectName | D2 | 11 的模板加「带选中/聚焦」开关参数 | 中 |
| 13 | UI | src/skin/qss/_dialog.py:48-72 `_RELEASE_NOTES_LIST_QSS` | src/skin/qss/_guide.py:86-115 `_LIST_QSS` | 列表四段（容器/行/选中/悬停）逐条同值；令牌一侧写 `PALETTE.*`、一侧写别名 `SURFACE.*`；行内边距 `RELEASE_NOTES_DIALOG.row_pad_v/h`(6/10) 与 `PANEL.row_pad_v/h`(6/10) 同值 | D1 | 抽 `list_qss(selector, row_pad_v, row_pad_h)` | 中 |
| 14 | UI | src/skin/qss/_guide.py:33-46 `_INPUT_QSS` | src/skin/qss/_settings.py:80-91 `_LINEEDIT_QSS` | QLineEdit 规则同形，内边距一侧 `GUIDE_FIELD.pad_v/h`(7) 一侧 `SETTINGS_DIALOG.input_padding_*`(8) | D1 | 内边距参数化后单源 | 中 |
| 14b | UI | src/skin/qss/_settings.py:152-176 `_LIST_ITEM_QSS` | 13 的两侧 | 配置列表项：容器多 `margin`、行底取 `TOOLBAR.bg`、选中/悬停取 `BODY.selection_*`/`BODY.hover_bg`，与 13 全令牌不同 | D2 | 归并到 13 的模板，用令牌组区分 | 中 |
| 15 | UI | src/skin/qss/_guide.py:22-30 `_DARK_QSS` | src/skin/qss/_base.py:16-19 + 22-25 | 引导期把底座与标签合一段，`QDialog`/`QLabel` 两条与 `_base` 两条同值（`SURFACE` 即 `PALETTE` 别名，`PALETTE.bg` == `BODY.bg`） | D1 | 引导期直接拼 `DIALOG_BASE_QSS` + `DIALOG_LABEL_QSS` | 中 |
| 16 | UI | src/skin/qss/_buttons.py:22 `_BORDER_WIDTH = 1` | src/skin/qss/_guide.py:19 `_BORDER_PX = 1` | 同值不同名、两处私有，各自被本文件 f-string 引用 | D1 | `qss/_base.py` 一个描边宽常量 | 中 |
| 17 | UI | src/skin/theme/_dialogs.py:132-133 | src/skin/theme/_dialogs.py:66,68 + src/skin/messages/_dialog.py:135,137 | `WaitDialogTheme.ok_mark/fail_mark` 硬写 `"✓"/"✗"`，而同文件其它窗走 `DialogMessage.MARK_OK/MARK_FAIL` 代理 | D1 | 改走 `DialogMessage` 代理，与同文件写法一致 | 高 |
| 19 | UI | src/skin/qss/_dialog.py:87-90 `QLabel#PLATFORM_SECTION` | src/skin/qss/_dialog.py:98-101 `QLabel#PLATFORM_NAME` | 两条规则同体（`name_font_size` + `bold`），只是 objectName 不同 | D1 | 合并为一个 objectName，或抽共用片段 | 高 |
| 20 | MSG | src/skin/messages/_check.py:35 `SELF_CRASH` | src/skin/messages/_version.py:14 `CRASH`、_plugin.py:84 `TASK_FAIL`、_misc.py:31 `STARTUP_FAIL_HINT`／:34 `STARTUP_CRASH` | 同用途族：`CRASH`"检查异常中断：{err}，详情见日志"、`TASK_FAIL`"任务异常中止，详情见运行日志"、`SELF_CRASH`"检查异常，详情见日志"、`STARTUP_FAIL_HINT`/`STARTUP_CRASH` 同"程序启动失败"导语 | D2 | 保留面向不同路径的差异，但建议统一"详情见日志/运行日志"后缀用词 | 中 |
| 21 | UI | src/skin/theme/_settings.py:133 `item_border_color="#3C3C3C"` | src/skin/theme/_palette.py:23 `list_bg="#3C3C3C"` | 同一灰值：Palette 用作列表容器底，Theme 用作行底分割线，跨 Theme→Palette 层重复字面 | D2 | 值可同，但应写 `item_border_color = PALETTE.list_bg` 或注明有意同值 | 中 |
| 22 | UI | src/skin/theme/_palette.py:21-22 `input_bg`/`item_bg` | src/skin/theme/_global.py:66 `ToolbarTheme.bg`、src/skin/theme/_settings.py:28 `tab_bg` | 同一 `#2D2D2D` 四种角色：输入底、行底、工具栏底、标签页底 | D2 | PALETTE 内提取 `base_surface = "#2D2D2D"`，其余引用它 | 中 |
| 23 | UI | src/skin/theme/_settings.py:28 `tab_bg="#2D2D2D"` | src/skin/theme/_palette.py:21-22 | 配置弹窗标签页底硬写调色板同值，未走代理；与 22 同根 | D2 | 改 `tab_bg: str = PALETTE.input_bg` | 中 |

### 4.2 D3 边界副本（3 条；甲侧在本块，乙侧在他块，只记不判）

| 编号 | 类别 | 甲侧 | 乙侧 | 证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 32 | TOOL | src/data/_sqlite/_connection.py:31-32 | src/bundled/ai/core/_session.py:202-203 | 逐字相同的两条 `PRAGMA journal_mode=WAL` / `PRAGMA foreign_keys=ON`，两套库各写一遍 | D3 | 若允许跨块共享，收进一层 db 助手（本块无权改 bundled） | 高 |
| 33 | TOOL | src/data/_sqlite/_connection.py:44 | src/bundled/ai/core/_session.py:132 | 关闭/落盘前都发 `PRAGMA wal_checkpoint(TRUNCATE)` | D3 | 同 32 | 高 |
| 34 | PATH | src/data/_migrations/_runner.py:119-139 | src/system/migrations/_runner.py:113-123 | 备份套路同形（结果名 + 后缀 + 报告 + 保留份数），后缀值 `.db` 与 `.bak` 不同；两套迁移一管业务库一管实例配置 | D3 | 各自保留（工具与服务边界合理），仅建议命名加限定词 | 中 |

### 4.3 D4 同字面不同义（9 条，不得合并）

| 编号 | 类别 | 甲侧 | 乙侧 | 证据（同字面/同名，不同义） | D 档 | 处置建议 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 18 | BTN | src/skin/messages/_platform.py:66 `BTN_OTHER_VERSIONS` | src/skin/messages/_platform.py:69 `VERSIONS_TITLE` | 同字面 `"其他版本"`：一处按钮文案、一处窗标题 | D4 | 保留（同词不同控件角色，合并反而绑死两处改版） | 中 |
| 24 | UI | src/skin/theme/_global.py:76 `handle_bg="#555555"` | src/skin/theme/_palette.py:29 `neutral_bg="#555555"`、src/skin/theme/_settings.py:124 `secondary_border_color="#555555"` | 三处同值三种角色：滚动条滑块底、中性按钮底、边框线 | D4 | 各自保留；若收敛需先定"中性灰"主令牌，再逐处替换 | 高 |
| 25 | UI | src/skin/theme/_dialogs.py:21 `_OK_COLOR="#4EC97B"` | src/skin/theme/_dialogs.py:22 `_SKIP_COLOR="#4EC97B"` | 同值不同义：正常态 vs 前级已跳过态（注释已说明"同样绿显"）| D4 | 保留两个名字，别合并（合并会掩盖语义） | 高 |
| 26 | UI | src/skin/theme/_dialogs.py:19 `_PENDING_COLOR="#808080"` | src/skin/theme/_settings.py:113 `pending_color="#D7BA7D"` | 同名不同值：等待检测灰 vs 待检字段标注黄，消费端极易串 | D4 | 改名区分（灰者如 `waitting_grey`，黄者如 `unwrap_yellow`） | 中 |
| 27 | MSG | `PickerMessage.BUSY` / `MiscMessage.ALREADY_RUNNING` / `CatalogMessage.FETCH_FAILED` | `CheckMessage.BUSY` / `EngineMessage.ALREADY_RUNNING` / `PlatformMessage.FETCH_FAILED` | 三对同名成员，文本与场景各异（选窗忙碌 vs 校验忙碌等）| D4 | 保留；跨类同名靠限定访问，必要时加前缀 | 中 |
| 28 | OTHER | src/data/_sqlite/_principal.py:47 模块级 `_to_dto` | src/data/_sqlite/_task.py:130 方法 `_to_dto` | 同名不同体：主体快照 vs 任务快照；模块级那个已无调用（见第五节）| D4 | 删模块级死函数，或并入仓储方法 | 高 |
| 29 | PATH | src/data/_migrations/_runner.py:44 `_BACKUP_SUFFIX=".db"`、:42 `_BACKUP_STAMP` | src/system/migrations/_runner.py:28 `_BACKUP_SUFFIX=".bak"` | 同名同角色不同值，两套备份各管一摊 | D4 | 保留；跨块建议加限定名（如 `DB_BACKUP_SUFFIX`）| 中 |
| 30 | MIGRATE | src/data/_migrations/_runner.py:45 `_VERSION_TABLE="schema_version"` | src/data/_migrations/_0001_baseline.py:106 建表串 `CREATE TABLE IF NOT EXISTS schema_version(` | 同一张表名两处字面：常量与 DDL 文本，改名必漏 | D4 | DDL 改成 f-string 插值该常量，杜绝双写 | 高 |
| 31 | MIGRATE | src/data/_migrations/_0001_baseline.py:10 `_TABLES` | src/bundled/ai/core/_session.py:18 `_TABLES` | 同名不同表：业务库 14 条 DDL vs AI 会话库自有表 | D4 | 各自保留；跨块同名易混淆，建议注明归属 | 高 |

## 五、孤儿候选

判据：除定义文件外无生产消费者；测试引用、类型注解都不算消费。本块确认 4 条，另 3 条为「仅注解消费」的观察项（不算孤儿）。

| 编号 | 对象 | 位置 | 判定证据 | 处置建议 |
| :--- | :--- | :--- | :--- | :--- |
| O1 | `CheckMessage.LOCAL_ONLY` | src/skin/messages/_check.py:61 | 全仓无引用点；免测轮的收尾句未被接走（面板行文案走其它成员） | 删或接进免测轮收尾行 |
| O2 | `CheckMessage.REASON_RECHECK` | src/skin/messages/_check.py:66 | 全仓无引用点；`REASON_STARTUP`/`REASON_SAVE` 有消费（_verify.py:199、_save.py:110），唯独复验原因没有消费者 | 复验流若已废弃则删；否则补进复验触发点 |
| O3 | `CheckMessage.WRITTEN` | src/skin/messages/_check.py:81 | 全仓无引用点；"已写入"语义已由 `SETUP_SOURCE_SAVED`"本类配置已保存"、`SETUP_VERIFIED_OK`"新配置已生效"（theme 侧 `_settings.py:57,71` 代理）与 `_check.py:88` 的应用失败句承接 | 删 |
| O4 | `_to_dto`（模块级） | src/data/_sqlite/_principal.py:47 | 模块级函数定义后全仓无调用；同名 `_to_dto` 只是 `_task.py:130` 的类方法（见候选 28） | 删；若为将来预置，加注释或改私有并接入 |

观察项（不计孤儿）：
- `FiveStateDialogTheme`（src/skin/theme/_dialogs.py:52）只被 `ui/_dialogs/_table.py` 作类型注解、被 `CheckDialogTheme` 继承，无属性取用——基类正常形态，不是孤儿。
- `ToolbarKey`（src/skin/messages/_misc.py:10）作枚举：成员值被 `MiscMessage.TOOLBAR_BUTTONS` 与控制器按字符串键消费，无 `ToolbarKey.X` 属性取用，不算孤儿。
- `Repositories`（src/data/_sqlite/_factory.py:24）外块仅取类型注解，构造在同文件；按口径不入使用点，不算孤儿。
- `docs/` 与 `devtools/tests/**`、`finshin/*/tests/**` 的引用只作旁证，未计入任何消费数。

## 六、本块计数

- 定义账 **510 行**（顶层 179 + 文案成员 331；`ToolbarKey` 6 成员并入类行）。按类别：MSG 306、UI 103、BTN 59、MIGRATE 22、TOOL 11、TYPE 3、OTHER 3、PATH 2、TASK 1；EX/LOG/CFG/PLUGIN 四类本块为 0（本块不写业务日志、不读配置、不实现插件逻辑）。
- 调用账 **1213 处**（静态可达）：theme 754、messages 392、qss 53、data 14；另 4 处 `apply` 动态分发单列，表内行合计 1217。
- 重复候选 **34 条**（另有 10a/10b/14b 三条拆分明细，合计 37 行）：D0 4、D1 13、D2 5、D4 9、D3 3。按主编号计类别：UI 20、MSG 4、MIGRATE 3、TOOL 3、PATH 2、BTN 1、OTHER 1；其中跨块 D3 三条为 TOOL×2、PATH×1。
- 孤儿 **4 条**（messages 3、data 1），注解型观察项 3 条。
- 正向结论（供发布说明引用）：`ObjectName` 25 个选择器全仓零硬写字面副本；`Qss` 类型无第二处定义；按钮规则只有 `build_button_qss` 一个出处，外块无硬写按钮样式；`PALETTE` 是唯一跨层调色板，qss 侧无自造颜色字面（唯一近似是 `qss/_guide.py` 滚动条的硬写尺寸与 `SURFACE` 别名，见候选 10b 与观察项②④）。
- 未拿准、未硬判的观察项：① `SettingsListTheme`（src/skin/theme/_settings.py:119-135）次要色组字段未写类型注解，与同文件其它 token 类风格不一；② `qss/_guide.py:12` 用 `PALETTE as SURFACE` 别名，使「同名不同写法」遍布引导期 QSS，语义上仍是同一调色板，故候选 13/15 按 D1 而非 D0 记；③ 失败红等色值除 `_dialogs.py` 私有常量外无第二出处，是否并入 PALETTE 需设计口径拍板；④ QSS 里仍有 `1px` 描边与滚动条 `10/20/5` 硬写（qss/_dialog.py:52,60、qss/_guide.py:37,45,67,68,90,98,121,127,128,148），未全走 theme 令牌，量小故记为观察项不硬判。
- 未覆盖项（承第一节）：测试引用不计；字段级使用不逐字段入账；消费端多在他块；无外部样式文件；本块无生成物。另：④ 他块内部重复不在本窗职责（如 `bundled/ai/core/_session.py` 自带的 PRAGMA/TABLES 只作 D3/D4 旁证）；⑤ QSS 语义判等靠令牌展开值比对，同值异义处已尽量列 D4 但仍可能有漏；⑥ `module.apply` 动态分发只能按脚本登记表确认四处各一次，无静态调用链可验。