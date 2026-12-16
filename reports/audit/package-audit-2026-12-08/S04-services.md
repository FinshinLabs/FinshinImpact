状态：待施工

# S04　services 只读违例报告（2026-12-08）

## 一、范围与基数

- 本块含 `src/services` 全部：根层 6 只（`__init__.py`、`adapter_catalog.py`、`adapter_credential.py`、`adapter_manifest.py`、`profile_store.py`、`release_feed.py`）、`env_setup` 13 只（含 `__init__.py`）、`tasks` 4 只（含 `__init__.py`），共 23 个 `.py`、3,096 行。
- 排除：测试、夹具、`build`/`dist`、`__pycache__`，按前言第六节不计。
- 未读：无，23 只逐份全读（最大 285 行，均在读广度内）。
- 跨包只读对照：`src/bot/_adapter_host/_parts.py`、`src/bootstrap/_slot.py`、`finshin/sdk/src/contracts/_task.py`、`finshin/sdk/src/_digest.py`、`src/system/digest.py`、`src/system/tool_settings.py`、`src/system/plugin_manifest.py`、`src/ui/_guide/_panel.py` 等，仅作证据，不算本块。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S04-01 | 多路 | src/services/adapter_credential.py:25（辅证 src/bot/_adapter_host/_parts.py:41-43、src/bootstrap/_slot.py:183） | 取适配器入口件存在无前置检查的路径：此处直接 `import_module(manifest.entry)`，而 `parts_for` 先 `check_external_imports`、bootstrap 预热亦不查，同一入口三条导入路 | 准则 4：导入外部件入口只能一条路，须先过同一道前置检查 | 硬 |
| S04-02 | 多路 | src/services/tasks/_service.py:133,146-147,151-158 | 模块级 `_service` 每次 `configure_task_service` 换一个新对象，无冻结、无清空出口，属每次重绑换对象的可变桶 | 准则 7：同一外部来源收冻结单例或显式键缓存，不留重绑换对象的模块级桶 | 硬 |
| S04-03 | 孤儿 | src/services/tasks/_queue.py:19,28-30,63-64（关联 finshin/sdk/src/contracts/_task.py:25） | `_arrived` 计数只为 `TaskItem.sequence` 服务，该字段生产零读方（读方仅 devtools/tests/test_hot_queue.py:101,134 与 finshin/sdk/tests），出队先后实际由 :41 `rows.pop(0)` 决定 | 准则 3／准则 5：为死字段服务的簿记连写方一并删 | 硬 |
| S04-04 | 轮子 | src/services/adapter_catalog.py:169 与 src/services/adapter_manifest.py:253 | 同包两处 `_platform_of` 都做「空串→None、其余转 `PlatformCode`」，只差入参类型断言 | 准则 1：能删一处则并成一处 | 待核 |
| S04-05 | 轮子 | src/services/release_feed.py:101-108 与 src/system/tool_settings.py:35 | 取项目声明 version 串两处实现：release_feed 手写 `project.get("version")` 校验，system 已有 `project_value` 单源 | 准则 1：删手写分支，改走已有单源 | 待核 |
| S04-06 | 轮子 | src/services/env_setup/deps_manifest.py:29-34 与 src/system/plugin_manifest.py:61 | `shadowed_manifests` 纯转发 `shadowed_plugins`，无附加逻辑，两名各自可达 | 准则 10／准则 1：一名一条出口，删转发或统一走一处 | 待核 |
| S04-07 | 多路 | src/ui/_guide/_panel.py:274-276 与 src/services/env_setup/deps_startup.py:73 | 插件目录指纹两处各自 `catalog_digest(load_manifests())` 后 `save_state` 写同一状态字段 | 准则 4：同一状态写入收一条路 | 待核 |
| S04-08 | 多路 | src/services/env_setup/platform_apply.py:85-109 与 src/services/env_setup/platform_state.py:92-111 | 「目标适配器版对本机接口包是否兼容」两处判定：下载后用 wheel `METADATA` 判（`_sdk_gap`），计划期用目录行 `sdk_requires` 判（`release_blocked`） | 准则 4：同一判定两条实现，二选一或合并前置 | 待核 |

## 三、卡与现码不符

- 卡 6「拿什么」称实测引 `utils`（`src/services/adapter_catalog.py:16`、`src/services/tasks/_service.py` 经 `utils`）。现码 `src/services/tasks/_service.py` 无任何 `utils` 导入（其导入仅 `asyncio`、`collections.abc`、`finshin_sdk.contracts/domain/dto`、`._ledger`、`._queue`）；services 内 `utils` 实为三处 `utils.network`：`adapter_catalog.py:16`、`env_setup/_wheel_fetch.py:20`、`release_feed.py:27`。
- 卡 6「违例预判」称 `src/services/env_setup/deps_manifest.py:12` 与 `src/system/digest.py:36` 为准则 1 重复轮子。现码 `deps_manifest.py:12` 仅 `from system.digest import lines_digest` 消费，services 侧无本地指纹实现，不构成重复轮子；真重复在 `finshin/sdk/src/_digest.py:14` 与 `src/system/digest.py:31`（两处均不在本块）。

## 四、判法缺口

- 返回值零消费未被覆盖：`configure_task_service`（`src/services/tasks/_service.py:136-148`）交回 `_TaskService`，生产 `src/bot/_managers/_service.py:82` 与全部用例均不取；`HotQueue.discard_all`（`src/services/tasks/_queue.py:50-56`）返回计数，生产 `src/services/tasks/_service.py:76` 丢弃。准则 3／5 只管字段与导出，返回值不在其内。
- 「写同一持久化状态字段」未被覆盖：插件目录指纹由 `src/ui/_guide/_panel.py:274-276` 与 `src/services/env_setup/deps_startup.py:73` 两处分别算并落盘；准则 4 只列导入、绑定、判形状、发信号，未含同一状态写入。
- 拆分线冲突：任务单要求「超 250 判拆」，而 `docs/coding-style-details.md:13` 与 `devtools/_style_checks/_s2_split.py:23` 阈值是 300；`src/services/release_feed.py` 285、`src/services/adapter_manifest.py` 258 均低于 300，按细则不成违例。

## 五、未读与没判

- 未读：无（23 只全读；测试与 `build`/`__pycache__` 按前言不计）。
- 拿不准条目：S04-04、S04-05、S04-06、S04-07、S04-08 为待核，需顶档裁「能删一处是否影响另一处 / 是否属同一件事」。
- 没判：`adapter_manifest` 目录路与 `system/plugin_manifest` 插件路两套声明读取器，是否属同一数据形状重复，未定（两域不同、`_ADAPTERS_DIR` 对插件目录），留待核。

## 六、自证

- 扫了 `src/services` 根层、`env_setup`、`tasks` 三处，共 23 个 `.py`、3,096 行，逐只全读。
- 违例 8 条：硬 3（S04-01、S04-02、S04-03）、待核 5（S04-04～S04-08）。
- 卡与现码不符 2 条；判法缺口 3 条。
- 确认零代码改动：本块仅新建本报告文件，未碰任何源码、配置、`.importlinter`、`pyproject` 或定稿卡。
