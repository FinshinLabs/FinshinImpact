状态：待施工

# S05 utils 扫描报告（2026-12-08）

## 一、范围与基数

- 范围：`src/utils` 全部，36 个 `.py`，合计 3,819 行（`find | wc -l` 与逐文件 `wc -l` 一致）。
- 子目录：`config/`（11 只）、`check/`（4 只）、`logger/`（4 只）、`network/`（6 只）、`plugin/`（3 只），加 `utils` 根 8 只。
- 排除：无测试、无夹具、无 `build`/`__pycache__`；`build/lib` 与 `.venv` 仅作对照，不计入。
- 全部 36 只逐只读过（短文件全读，超 250 行按前言读广度：`config/_io.py` 278、`plugin/_register.py` 287、`check/_verify.py` 233 全读）。
- 跨包只读对照：SDK `_error_guard.py`、`contracts/_network.py`、`contracts/_manifest.py`、`src/system/migrations/_toml.py`、`src/bot/_plugin_hosts.py`、`src/bot/_service.py`、`src/bot/_main.py`、`src/system/plugin_roster.py`，以及全仓消费方 grep。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S05-01 | 孤儿 | `src/utils/plugin/_register.py:50` 定义，`:82`、`:135` 写，`:79`、`:130` 读 | `_LOADED` 只在 `:82`（首载）与 `:135`（重绑）写入，生产代码无 `clear`/删除出口；清空只见于 `devtools/tests/test_plugin_background.py:91`、`devtools/tests/test_plugin_external.py:243`、`finshin/bundled/ai/tests/test_config_assembly.py:635-636` | 准则 7、卡 10 违例预判：只增不清的模块级可变桶，需带清空出口 | 硬 |
| S05-02 | 孤儿 | `src/utils/lifecycle.py:13`、`:19`、`:88` | `_LifecycleType` 含 `"hook_sync"`、`_registry` 建键 `:19`、`_run_shutdown` 处理 `:88`，但全仓无一处 `register_lifecycle(..., "hook_sync")`，该桶键零写方 | 准则 3：半孤儿（桶键只有读方无写方），连桶键与处理分支删或接上写方 | 硬 |
| S05-03 | 孤儿 | `src/utils/network/_link.py:67` | `LinkStatus.span_text` 生产零读方；UI 两处（`src/ui/_dialogs/_link.py:75`、`src/ui/_windows/_link_watcher.py:91`）只读 `timer_text` 与 `retries`，`span_text` 只有 `devtools/tests/test_link_report.py:194,250` 读 | 准则 3：用例不算消费方，属性无生产读方即删 | 硬 |
| S05-04 | 轮子 | `src/utils/network/_client.py:22-23` 对 `finshin/sdk/src/contracts/_network.py:10-11` | 两处 `_DEFAULT_TIMEOUT = 90.0` / `_CONNECT_TIMEOUT = 10.0` 同值，靠 SDK `:9` 注释「与宿主客户端同值」维持同步 | 准则 1：同一组默认超时常量两份，靠注释维持同值 | 硬 |
| S05-05 | 轮子 | `src/utils/config/_io.py:139-160`、`:163-184` 对 `src/system/migrations/_toml.py:63-88`、`:90-97` | TOML 值渲染（str/bool/int/float/datetime/Mapping/list 逐分支）与字符串转义两处同形，仅叶函数名不同（`_render_value`/`_quoted_str` 对 `_value`/`_str`），且两份都已吃 `src/system/toml_syntax.py:13` 的 `STRING_ESCAPES` 与 `BARE_KEY` | 准则 1：同一 TOML 写出算法两份，公共叶可并进 `system/toml_syntax` 单源 | 硬 |
| S05-06 | 多路 | `src/utils/network/__init__.py:9`、`src/utils/network/_probe.py:10`、`finshin/adapter/tg/src/_plan.py:18` | `RowStatus` 由门面 `:9` 静态代发（UI `_dialogs/_check.py:20`、`_dialogs/_table.py:17`、`check/_verify.py:21` 经此取），同包 `_probe.py:10` 与适配器 `_plan.py:18` 却直接从 `finshin_sdk.contracts` 取，同一名字多条取路 | 准则 10：一个名字一条出口 | 硬 |
| S05-07 | 轮子 | `src/utils/network/_client.py:139-142` 对 `:171-174` | `post_json` 与 `get_content` 发送期的 `httpx.TimeoutException→RequestTimeoutError`、`ConnectError→ConnectionFailedError` 翻译逐字重复（各四行） | 准则 1：同一异常翻译两处逐字同 | 硬 |
| S05-08 | 边界 | `src/utils/config/__init__.py:9`、`:12` | 门面裸导入 `Sequence`（仅用于 `:174`、`:187` 的字符串注解）与 `ConfigRef`（运行时用在 `:197`），未按自用档 `X as _X` 别名，也未作对外代发名 | 细则 143：门面导入只两档（`X as X`／`X as _X`），禁裸导入 | 硬 |
| S05-09 | 多路 | `src/bot/_service.py:76`、`:137` 对 `:154,157-158`、`src/bot/_main.py:270` | `register_lifecycle` 注册的引擎线程（`:76`）与 `adapter.close`（`:137`）已在 `_polling_task` 的 `finally`（`:154,157-158`）自收自销，进程收尾 `shutdown_all`（`_main.py:270`）再走一遍 | 准则 4：同件两路；已定口径 P7 待拍，本块只登记不替它定 | 待核 |
| S05-10 | 形状 | `src/utils/config/__init__.py:83-215` | 门面在代发符号之外又定义 17 个顶层函数（`_io`、`_plan` 两只私有辅助，另 15 只公开，含 `ensure_config`/`get_schema`/`load_config`/`save_config` 等业务编排） | 细则 140、细则 141：父包 `__init__` 只作命名空间与对外汇总，主角与业务逻辑定义在子模块 | 待核 |
| S05-11 | 边界 | `src/utils/config/__init__.py:68`、`:134`、`:139`、`:150`、`:158` 导出；`src/utils/config_state.py:14-20`、`:38` 与 `src/utils/_config_body.py:11-20` 取 | `SectionTable`、`write_template_stamp`、`read_applied_text`、`write_config_text`、`main_config_path` 五名在门面以公开档导出，包外生产代码零消费者，只被包内两个私有模块经门面取回 | 准则 2 三问全否即私有 + 细则 140：这五个应改私有/留子模块，包内互用走相对直连不取门面 | 待核 |
| S05-12 | 形状 | `src/utils/plugin/_register.py:103` 对 `src/system/plugin_manifest.py:129-136`、`:226-235` | `PluginManifestDTO.module`（SDK 定义）与 `.entry` 在宿主两处构造都填同一个 `package`；`module` 仅两处读（`:103` 子串判定、`src/bot/_managers/_service.py:144` 日志），两处都可换用同值的 `entry` | 准则 1／5：同值冗余字段，删 `module` 或让读方改用 `entry`（跨包，需 SDK 侧配合） | 待核 |

## 三、卡与现码不符

- **K1** 卡 10 违例预判写 `logger/__init__.py:51`「与 `src/bot/_plugin_hosts.py:16-21` 的六只显式绑定并成第二条路」。现码六只绑定是 access/paths/catalog/network/task_queue/describe，不含 logger 与 link；`bind_logger`（`logger/__init__.py:51`）与 `bind_link_report`（`_link.py:139`）各自全仓只有导入期一处绑定，无「第二条路」。
- **K2** 卡 10 违例预判写 `plugin/_register.py:103`「`manifest.module` 只用于一次子串判定」。现码另有一处读方：`src/bot/_managers/_service.py:144` 的 `module=manifest.module` 落成功日志。「只用于一次」不成立。
- **K3** 卡 10 公开面写 `utils.network`「十三只（`:11-25`）」。`_SYMBOL_MODULES` 13 键之外，`:9` 另静态代发 `RowStatus`，出口实为 14 个名字；卡漏计 `RowStatus`。
- **K4** 卡 10 与卡 12 违例预判把 `src/utils/error_guard.py` 与 SDK `_error_guard.py` 列为准则 1「第三份边界副本」应并（并称「第三份」）。现码只有两份（SDK 一份 + utils 一份），`src/bot/error_guard.py` 是 `guard` 的包装（`src/bot/error_guard.py:95` 调 `guard(...)`）不是副本；且 `docs/design/cleanup-ledger-2026-12-05.md` §三「保留不并」明写「异常兜底…保留双份…不重复提合并」。卡与该台账冲突，本块按前言未作轮子候选。
- **K5** 卡 10 违例预判把 `config/__init__.py:13`、`:189` 定位为「两处自用导入混用」。现码 `:13` 是 `write_text_atomic as _write_text_atomic`、`:189` 是函数体内 `config_view as _config_view`，两处都已是合规 `as _` 别名；真正的偏差在 `:9`/`:12` 的裸导入（见 S05-08）与门面既定义又代发（见 S05-10）。

## 四、判法缺口

- **G1** 门面顶层定义函数数无判据。`src/utils/config/__init__.py:83-215` 有 17 个顶层 `def`，细则 13「同族顶层函数超 5～6」按函数名词根分族，17 只分属多词根，逐族都不触发；门面里堆 17 个定义（S05-10）无独立可判条件。
- **G2** 装配产物缓存 `_PLAN`（`src/utils/config/_sources.py:90`、`:124-127`）是否属准则 7「全局桶」无覆盖。准则 7 判例只列库连接、插件实例、任务服务、授权仓储四类外部来源实例，装配结果表不在列，套不上。
- **G3** 导入期副作用无专条判据。`logging.setLoggerClass(_BotLogger)`（`src/utils/logger/__init__.py:28`）导入即改标准库全局；`bind_logger(_public_sink)`（`src/utils/logger/__init__.py:51`）与 `bind_link_report(...)`（`src/utils/network/_link.py:139`）导入即执行绑定。准则 8「防呆」不覆盖；准则 4「多路」也不成立（各只一处绑定路）。
- **G4** 同一外部来源的「常量」收单例无判据。准则 7 只讲实例；`src/utils/network/_github.py:15`（User-Agent）、`:18`（`_CONNECT_TIMEOUT = 2.0`）、`:19`（`_RETRY_DELAY`）散在模块级、未并 `system.links.GITHUB`，且 `:18` 的 `_CONNECT_TIMEOUT` 与 `_client.py:23` 的 `_CONNECT_TIMEOUT` 同名不同义，没有准则落点。

## 五、未读与没判

- 未读：无，36 只全部读过。
- 拿不准未列条：
  - `src/utils/config_state.py:120` 的 `config_manager = _ConfigManager()` 是进程级配置管理器单例，`_config` 每次 `load` 换对象；判断它不属准则 7「外部来源实例桶」（本体自身内存配置表，`schema` 缓存带 `_schema_plan` 失效判定），故不列违例。
  - `src/utils/middleware.py:24-45` 的中文标签是运行日志构造用词，按细则 129「运行日志不属对话文案，就地内联保持可 grep」判为合规，不按卡 7 报。
  - `src/utils/network/__init__.py` 中 `RowStatus` 走静态导入、其余 13 名走 `__getattr__` 惰性加载，两法并存；因细则 69 只约束列为私有模块，未单列（两法并存部分已被 S05-06 覆盖同一名字的取路问题）。

## 六、自证

- 扫了 `src/utils` 全 36 只，逐只计数按 `wc -l` 合计 3,819 行；四子包与根逐字典数：config 11、check 4、logger 4、network 6、plugin 3、根 8。
- 违例 12 条：硬 8（S05-01～08），待核 4（S05-09～12）。
- 卡与现码不符 5 条（K1～K5）。
- 判法缺口 4 条（G1～G4）。
- 没判 0 条（全读），拿不准未列 3 处见第五节。
- 零代码改动：本轮只读与 grep，未改任何 `.py`、配置、`.importlinter`、`pyproject`、定稿卡与别块文件。
