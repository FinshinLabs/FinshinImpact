状态：待施工

# S08 包审计：bot 与 bundled 小插件（2026-12-08）

判法照 `_前言之判法.md`，卡照 `package-cards-2026-12-08.md`。只读扫描，零代码改动。

## 一、范围与基数

- `src/bot`：26 只 `.py`，2,421 行（`__init__.py` 1、`_access_host.py` 60、`_adapter_host/` 4 只 100、`_catalog_host.py` 9、`_describe_host.py` 9、`_main.py` 285、`_managers/` 13 只 1,543、`_network_host.py` 9、`_paths_host.py` 19、`_plugin_hosts.py` 21、`_service.py` 203、`_task_queue_host.py` 39、`error_guard.py` 95）。
- `finshin/bundled/help`（`src/`）：7 只，568 行；`finshin/bundled/grant`（`src/`）：6 只，320 行；`finshin/plugin/demo`（`src/`）：3 只，198 行。
- 排除：`build/`、`tests/`、`conftest.py`、`__pycache__`（不计不读）。`finshin/bundled/ai` 与 `finshin/adapter/tg` 不属本块（S10）。
- 全块文件均读到模块 docstring、全部导入、顶层 `def`/`class` 签名；超过或接近阈值的件读了函数体（`_main.py`、`_service.py`、`_managers/_apply.py`、`_managers/_settings.py`、`_managers/_session_carry.py`、`help/_services.py`）。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（判据/卡） | 置信 |
|---|---|---|---|---|---|
| S08-01 | 孤儿 | `src/bot/_main.py:74`,`:109-111` | `self._bot_task` 在 `run_coroutine_threadsafe` 后赋给字段，全仓无一处读它 | 准则 3：只有写方无读方，连写方一起删；若确为防回收需写明理由并证明这是唯一读方 | 待核 |
| S08-02 | 孤儿 | `src/bot/_service.py:58-61` | `AdapterRuntime.is_running` 属性在生产与用例里都无读方（用例只读无关的 `is_running`） | 准则 3：删属性或接读方 | 待核 |
| S08-03 | 孤儿 | `finshin/plugin/demo/src/plugin.py:52`,`:134`,`:142`,`:144-149` | `_notice` 由 `bind_config` 写入，`_on_demo` 从不读它，模板 `notice` 值永不上屏 | 准则 3、准则 5：零读方的字段连同 `_NOTICE_ITEM` 与模板项一并处置 | 硬 |
| S08-04 | 轮子／形状 | `finshin/bundled/help/src/_bot_messages.py:1-22`、`finshin/bundled/grant/src/_bot_messages.py:1-22` | 两份 `BotMessage` 逐字相同（与 ai 那份也逐字相同，ai 归 S10）；仓内无 `_shared` 落点 | 细则 8「跨插件命令话术收进 `_shared`」＋准则 1：抽 `_shared` 一份，各插件直连 | 硬 |
| S08-05 | 孤儿 | `finshin/bundled/grant/src/_bot_messages.py:16-21`、`finshin/bundled/help/src/_bot_messages.py:22` | grant 只用 `CMD_NO_PERMISSION`，其余 6 条常量在 grant 内无读方；help 的 `CMD_NO_PERMISSION` 在 help 内无读方 | 准则 3：整份复制导致每侧都带本侧不用的成员，按 `_shared` 拆分后各侧只留用到的 | 硬 |
| S08-06 | 形状（准则 7） | `src/bot/_access_host.py:12`,`:20-24` | 模块级 `_grant_repo` 懒装配单例 + `global` 写入，无清空出口；每次 `bind_plugin_access` 又新建一个 `_LazyGrantRepository()` | 准则 7：外部来源（授权仓储）收一处装配期冻结注入，或显式键缓存带清空出口；卡 2 违例预判同点 | 硬 |
| S08-07 | 形状（准则 8） | `src/bot/_managers/_manager.py:32-34` | `hasattr(self, "_is_initialized") and self._is_initialized` 对自己构造的对象做防重入兜底 | 准则 8：防呆只防外来输入；卡 2 违例预判同点 | 硬 |
| S08-08 | 形状（拆分） | `src/bot/_main.py:152-218` | `_wire_signals` 有效函数体 63 行，超 60 行评审线（扫描器待核口径） | 细则 2 单函数体超 60 行评审；卡 2 违例预判列为待核 | 硬 |
| S08-09 | 边界／轮子 | `src/bot/_managers/_session_carry.py:10`,`:19-29`,`:47` | bot 层直接 `import aiosqlite` 并 `aiosqlite.connect` 写库、按 `_MESSAGE_COLUMNS` 复刻会话表列；连接目标正是 AI 插件自管的 `sessions.db` | 卡 4「建库只留最新形状」与卡 2「该做什么」都不含此职责；准则 1／准则 4：库形状与连接应是 `data`／插件一侧单点 | 硬 |
| S08-10 | 多路 | `src/bot/_main.py:98`、`src/bot/_adapter_host/_assembly.py:22` | `bind_plugin_hosts()` 在启动装配与平台装配各调一次，每调一次都整批重绑六只，并新建一个 `_LazyGrantRepository` | 准则 4：同一绑定只有一条代码路径，或两条并到同一处前置检查 | 待核 |
| S08-11 | 轮子／边界 | `src/bot/_access_host.py:27-49` | `_LazyGrantRepository` 是 `GrantRepository` 的第三种形状（鸭式包装，与 `core` ABC、SDK Protocol 三种并存） | 准则 1／准则 10；卡 12 附表三 P4 同点 | 待核 |
| S08-12 | 形状（准则 7） | `src/bot/_adapter_host/_parts.py:26-47`；调用 `_main.py:83`、`_managers/_apply.py:51`、`_managers/_config_sources.py:36`、`_adapter_host/_assembly.py:20` | `parts_for` 每次重读 `load_adapter_manifests()`（无缓存）并重跑 `entry.parts()`，外部适配器入口件每次新建、既不冻结也无显式键 | 准则 7：外部来源实例一处装配并冻结注入；准则 4：入口取件只留一条路径 | 待核 |
| S08-13 | 多路／轮子 | `src/bot/_task_queue_host.py:10-34` 对 `src/bot/_access_host.py:27-49` | 两只懒转发代理（`_HostTaskQueue`、`_LazyGrantRepository`）同一形状：调用时才去取宿主服务、每次转发一次；包装本身缺了就绑不上（绑定早于 `configure_task_service`），故按「不能删」留，但两个同类懒代理各手写一套 | 准则 4：同一「懒取宿主服务」的形状收一处；准则 1 的「不能删」也要能指明「为何不能直接绑实例」（现无注释说明绑定时机） | 待核 |
| S08-14 | 轮子 | `src/bot/_managers/_manager.py:103-150` | 八个 `on_*` 回调全部只是 `self._loop.call_soon_threadsafe(self._signals.handle_X, ...)` 的薄转发 | 准则 1：同族细转发可收一处；保留则需说明每只签名差异的必要性 | 待核 |
| S08-15 | 轮子 | `src/bot/_managers/_settings.py:68`（`resolved_proxy`）、`src/bot/_managers/_apply.py:67`,`:99`,`:275-277`（`_resolved_proxy`） | 代理生效值在两处各存一份，`apply_config` 把 settings 的值镜像到 applier 自己那份 | 准则 1：同语义状态单点持有 | 待核 |
| S08-16 | 多路／轮子 | `src/bot/_managers/_session_carry.py:19-29`,`:47` 对 `finshin/bundled/ai/src/core/_session.py:18-38`,`:188-208` | 会话表 `session`/`session_message` 形状在 carry 与 ai 插件两处各定义一次，两处各开一条连接写同一 `sessions.db` | 准则 1／准则 4：表形状与连接单点，跨侧用显式接口取 | 待核 |
| S08-17 | 形状 | `finshin/plugin/demo/src/declaration.py:16-23` 对 `finshin/plugin/demo/src/plugin.py:144-155` | 声明广告 `-n`、`-t` 与位置参数「称呼」，而 `_on_demo` 不读 `ctx.event.command` 的开关/参数，声明与实际处理不符 | 准则 4（同一语义一种判定）；卡 14 只约束权限声明与守卫一致，args/flags 未覆盖（见判法缺口） | 待核 |
| S08-18 | 形状（拆分） | `src/bot/_catalog_host.py`(9 行)、`src/bot/_describe_host.py`(9 行)、`src/bot/_network_host.py`(9 行)、`src/bot/_paths_host.py`(19 行) | 四只模块各只含一个函数，既非门面 `__init__`、非抽象 base、非纯数据模型 | 细则 2「一个子模块至少两个同族成员，禁止一函数一文件」；是否算宿主胶水豁免无判据（见判法缺口） | 待核 |
| S08-19 | 轮子 | `finshin/bundled/help/src/_commands.py:69-75`,`:82-87`,`:119-121` | `_is_illegal_command` 与 `_is_single_help` 各算一次 `listed = command.matched and command.head in help_list`；`_is_stray` 调 `_bind`、`_reject_command` 再调一次 `_bind` | 准则 1：同式判定与同次绑定各算一次即可 | 待核 |
| S08-20 | 多路 | `src/bot/_service.py:137-139`（注册 `adapter.close`）、`:141-142`（`dispatch_start` 在 try 之外）、`:154`,`:157-158`（本地关闭与注销） | 全局注册与本地 finally 收尾两条路；若 `dispatch_start` 抛错则走不到 finally，`adapter.close` 全局登记残留、随后 `shutdown_all` 因循环已关而关不掉 | 准则 4／卡 2 附表三 P7 同点：同一资源单条清理路，注册后保证成对注销 | 待核 |

## 三、卡与现码不符

1. 卡 2「拿什么」写 bot 引 `ui`「`src/bot/_main.py:31-41` 十二只」；现码该坐标只有 9 只：`BaseController`、`BotGUI`、`SettingsController`、`ShutdownController`、`create_gui`、`ensure_app`、`gui_bridge`、`open_platform_dialog`、`show_popup`（`src/bot/_main.py:31-41`）。计数不符。
2. 卡 7 附表四 U1 写「`_service.py` 184 行」；现码 `src/bot/_service.py` 为 203 行（`_managers/_settings.py` 268 行一致）。行数为旧读数。

## 四、判法缺口

1. **对象间私有属性互取**：`BotManager` 的子管理器/信号件互相读宿主私有属性——`src/bot/_managers/_apply.py:93-99`（`host._settings_manager.*`）、`src/bot/_managers/_signal.py:44-55`（`host._applier.*`）、`src/bot/_managers/_signal.py:116`（`host._file_applier`）。五类只认「包外从门面取 `_` 名」，同包兄弟对象互取私有 attr 不落任何一类。
2. **宿主 bind 胶水是否算「一函数一文件」例外**：`_catalog_host.py`／`_describe_host.py`／`_network_host.py`／`_paths_host.py` 均单成员，细则 2 的例外只列「门面 `__init__`、抽象 base、纯数据模型」，这些不属于任一类。
3. **轻量外部件是否属「外部来源实例」**：`parts_for`（`src/bot/_adapter_host/_parts.py:26-47`）每次新建 `AdapterParts`（tg 侧 `finshin/adapter/tg/src/entry.py:28-46` 现造），准则 7 只针对「库连接、插件实例、任务服务、授权仓储」，未说数据类入口件算不算要冻结。
4. **上层直接做下层持久化**：`_session_carry.py:10,47` 在 bot 层直接 `aiosqlite.connect` 写库。`.importlinter` 只管本体顶层包间的方向，`aiosqlite` 是第三方、不在禁名表，故「bot 干 data 的存库活」无契约与判据。
5. **声明的参数/开关被广告但不被处理**：`finshin/plugin/demo/src/declaration.py:16-23` 声明 `-n`/`-t`/「称呼」，`_on_demo` 不消费；卡 14 只把「声明权限 ↔ 路由守卫」写成硬约束（`src/utils/plugin/_register.py:262-272`），args/flags 声明与处理是否须一致无判据。

## 五、未读与没判

- U1：`data` 主库 `group_message` 表（`src/data/_schema.py:40-51`）全仓生产代码零读写，只 `devtools/tests/test_data_layer.py:56` 提到；属别块（data/S06），本块只记不判。
- U2：`finshin/bundled/ai/src/_bot_messages.py` 与 help/grant 逐字相同，那份副本归 S10，勿按本块重复计。
- U3：`_session_carry` 用 `_MESSAGE_COLUMNS` 复刻列名，未逐字比对 ai 侧 DDL 的默认值/约束是否等价，只比了列集合。
- U4：`finshin/plugin/demo` 是样板插件，声明 `-n`/`-t`/「称呼」是否属故意留白（只演示声明不演示绑定），需顶档判断，不宜按普通实现判死。
- U5：`finshin/bundled/help/src/_services.py:109` 的 `help_list/command_specs/_display_order` 在导入期按 `plugin_catalog()` 构建一次，无重建入口；这是已知「帮助页随启用集不实时刷新」行为，本块未判是否仍可接受。
- 另：`finshin/plugin/` 下 12 只旧壳夹具不在本块（只 `demo`），未读未判。

## 六、自证

- 扫了 `src/bot`（26 只）、`finshin/bundled/help/src`（7 只）、`finshin/bundled/grant/src`（6 只）、`finshin/plugin/demo/src`（3 只），共 42 只 `.py`、3,507 行全读（build/、tests/ 未计）。
- 机械核（AST/扫描器同口径）：`_wire_signals` 体 63 行；`_main.py` 285 行、`_apply.py` 277 行、`_settings.py` 268 行、`_service.py` 203 行，均未越 300 行；类方法数 `Main`10、`BotManager`12、`ConfigApplier`9、`SettingsManager`10、`AdapterRuntime`9，均未越 12。
- 违例 20 条：硬 7 条（S08-03/04/05/06/07/08/09）、待核 13 条（S08-01/02/10/11/12/13/14/15/16/17/18/19/20）。卡不符 2 条。判法缺口 5 条。没判 5 条（U1-U5）。
- 确认零代码改动，只新增本报告一份。
