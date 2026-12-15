状态：待施工

# S06　system / core / bootstrap 扫描报告（2026-12-08）

## 一、范围与基数

- `src/system` 29 只 `.py`，2,610 行（含 `migrations/` 6 只：`__init__`、`_runner`、`_toml`、`_0001_old_layout`、`_0002_ai_layout`、`_0003_data_layout`）。
- `src/core` 2 只 `.py`，115 行（`__init__`、`_repository`）。
- `src/bootstrap` 4 只 `.py`，353 行（`__init__`、`__main__`、`_slot`、`_warmup`）。
- 合计 35 只 `.py`，3,078 行（`wc -l` 实数）。
- 排除：`__pycache__/`、`*egg-info/`、测试、夹具、`build/`、`dist/`。
- 未逐行读全的文件：`src/system/migrations/_0002_ai_layout.py` 只读 `1-80` 与 `280-339`，中段约 200 行跳读（见第五节）。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S06-01 | 轮子 | `src/system/migrations/_runner.py:28`、`src/system/migrations/_0001_old_layout.py:35`、`src/system/migrations/_0002_ai_layout.py:53` | 三份迁移各自定义同一个 `_BACKUP_SUFFIX = ".bak"`，后两处未引 runner 那份，删掉本地定义改取一份仍能工作 | 判据 1：同一常量三处、可删两处，须并成一处 | 硬 |
| S06-02 | 多路 | `src/system/distributions.py:11`、`src/system/plugin_manifest.py:19` | `SDK_DISTRIBUTION` 在 `src/` 内有两条取法：`distributions` 转发、`plugin_manifest` 从 `finshin_sdk` 直取 | 判据 10：一个名字一条出口（卡 8 已点名，落附表三 P8，取舍由顶档裁） | 硬 |
| S06-03 | 形状 | `src/system/tool_settings.py:21` | 模块级 `_CACHE: dict[Path, ...]` 按路径缓存声明解析结果，全文件无任何清空或失效出口 | 判据 7：按显式键缓存外部来源须带清空出口 | 硬 |
| S06-04 | 孤儿 | `src/system/plugin_declaration.py:30` | `_read_code_declaration()` 全仓（生产＋工具）仅定义处一处，零调用方 | 判据 3：零消费者符号删除 | 硬 |
| S06-05 | 边界 | `src/system/plugin_manifest.py:76` | `installed_plugins()` 用公开名，包外生产代码零直接调用，唯一生产调用是同模块 `_manifest_stream:103` | 判据 2：三问全否即私有，应加 `_` 前缀（卡 8 已预判） | 硬 |
| S06-06 | 形状 | `src/system/migrations/_0002_ai_layout.py:1-339` | 单文件 339 行，超细则 2「单文件超 300 行即拆」，`devtools/style_waivers.toml` 无该文件行数豁免（行数超限按 `devtools/_style_checks/_waivers.py:47-54` 不参与豁免） | 细则 2：超 300 行硬拆 | 硬 |
| S06-07 | 孤儿 | `src/system/instance_lock.py:28`、`:65`、`:70` | `_instance_handle` 只在 `acquire_instance_lock` 写入一次，全文件无一处读它（同族的 `_bootstrap_handle:29` 有读，它没有） | 判据 3：只有写方没有读方，连写方与簿记一起删 | 硬 |
| S06-08 | 孤儿 | `src/system/plugin_manifest.py:134`、`:232` | `PluginManifestDTO.version` 两处构造都写（`version=str(dist.version)`、`version=_project_version(data)`），全仓无一处读该字段 | 判据 5：零读方字段连同只喂它的构造（含 `_project_version:260`）一起删；字段本体在 SDK 侧，跨块归卡 12 | 硬 |
| S06-09 | 多路 | `src/core/_repository.py:69`、`:103`；`finshin/sdk/src/contracts/_access.py:11`、`:45-47` | `GrantRepository` 同名同四方法分居两包（core 为 ABC、SDK 为 Protocol），`contains` 亦同名同义 | 判据 10／判据 1：同一名字两条出口（落附表三 P4，取舍由顶档裁） | 硬 |
| S06-10 | 边界 | `src/system/module_mount.py:9` | `mount_package()` 公开名，包外生产代码零调用，唯一调用是同包 `plugin_manifest.py:29` | 判据 2：三问全否即私有（落附表三 P12：加不加 `_`） | 待核 |
| S06-11 | 轮子 | `src/system/migrations/_toml.py:13`、`:86`、`:90`；`src/utils/config/_io.py:139`、`:163`、`:168` | 两份 TOML 渲染（键写、字符串转义、值序列化）算法同，`STRING_ESCAPES`／`BARE_KEY` 已共用但渲染函数各写；system 不许引 utils 故两份都不能删 | 判据 1 后半：不能删则两份留，且每份须点名对面是谁、为何隔开；`_toml` 现只写「只靠标准库」未点名 `_io` | 待核 |
| S06-12 | 多路 | `src/bootstrap/_slot.py:231-236`、`:239-247`；`src/system/startup_guard.py:13-24` | 启动崩溃兜底两条：`_slot.main` 的 `try`＋`_pop_crash`，与发布入口模板 `startup_guard` 各弹原生框后退出 | 判据 4：同语义「启动失败报人」两条路；两段覆盖相位不同（导入 bootstrap 前 vs 主流程内），是否真重复需判 | 待核 |

合计：硬 9 条（S06-01～09），待核 3 条（S06-10～12）。

## 三、卡与现码不符

1. **卡 1**：卡把 `_slot.py:26`、`:29` 判作准则 7「两个模块级散装可变全局」。现码复核：`_WARM_FAULTS` 是进程内一次性故障串表、`_UTILS_READY` 是线程 `Event`，两者都不是「外部来源实例」（准则 7 的可判对象是库连接、插件实例、任务服务、授权仓储），硬门槛不中，不成立违例。坐标 `src/bootstrap/_slot.py:26`、`:29`。
2. **卡 1**：卡「拿什么」栏写「`services` 与适配器入口一律函数体内延迟导入（`src/bootstrap/_slot.py:52`…）」。现码 `:52` 是 `from system.migrations import run_instance`，属 `system` 延迟导入，不是 `services`。坐标 `src/bootstrap/_slot.py:52`。
3. **卡 8**：公开面栏首句「十八只公开子模块」，同段其后实列 22 只（`profile_env`…`startup_guard`）。坐标 `docs/design/package-cards-2026-12-08.md` 卡 8「公开面」第一句。
4. **卡 8**：违例预判把 `plugin_rejections.py:7` 列入。现码该桶靠 `take_rejections()` 取后清空（`:20-24`），按判据 7「带清空出口」即合规，不应列进违例。坐标 `src/system/plugin_rejections.py:7`。
5. **卡 8**：把 `plugin_roster.py:13-15` 对 `domain/_adapter.py:7,10` 标作准则 4。现码两组是不同名字、不同对象（`PLUGIN_CODE_MODULE/ENTRY_ATTR/DECLARATION_ATTR` 管插件入口模块与属性，`ADAPTER_ENTRY_GROUP/ADAPTER_ENTRY_ATTR` 管适配器入口点组与属性），不构成同一名字两出口，P9 不成立。坐标 `src/system/plugin_roster.py:13-15`、`finshin/sdk/src/domain/_adapter.py:7,10`。
6. **卡 5**：判例写 `PluginManifestDTO.version` 两处构造在 `src/system/plugin_manifest.py:134`、`:239`。现码第二处是 `:232`（`version=_project_version(data)`），`:239` 是 `_source_identity` 的签名区。坐标 `src/system/plugin_manifest.py:232`。

## 四、判法缺口

1. **system 无第三方依赖契约**：`.importlinter` 只有 `core-zero-deps`（`:17-32`）与 `sdk-zero-deps`（`:35-50`）两份零第三方禁名表，没有 `system-zero-deps`；`system` 可任意引第三方而机器不报。实例：`src/system/versions.py:6-7` 引 `packaging.specifiers`／`packaging.version`，层位契约只挡本体上层包，管不到这只。
2. **同一实现同一路径的重复执行无判据**：`plugin_manifest._manifest_stream()`（`:98`）被 `load_plugin_manifests`（`:56`）与 `shadowed_plugins`（`:68`）各调一次，面板一次刷新（`src/ui/_guide/_panel.py:134`、`:145`）即整表扫两遍、两次 `reset_rejections()`。判据 1 要求「两处不同实现」、判据 4 要求「两条不同代码路径」，均不中；缺「同实现同一路径重复执行」这一档。
3. **同族顶层函数判定无口径**：细则 2 写「同族顶层函数超 5～6 个即拆」，但「同族」按函数名首段词根判，跨前缀的协作函数（如 `src/bootstrap/_slot.py` 的 `_pump`／`_pump_imports`、`_preload_engine_async`／`_preload_engine_worker`）算不算一族没有写死。实例：`src/bootstrap/_slot.py` 有 11 只顶层 `def`（`:47`、`:57`、`:113`、`:140`、`:150`、`:166`、`:193`、`:204`、`:225`、`:239`、`:250`），按全量算超线、按词根分族则未必，机器无法判。

## 五、未读与没判

- `src/system/migrations/_0002_ai_layout.py`：只读 `1-80` 与 `280-339`，中段 `81-279` 跳读，AI 配置键改名、代理键、主人合并、人设搬移的逐条判据未逐条核。
- `src/system/migrations/_0001_old_layout.py`、`_0003_data_layout.py`、`_toml.py`、`_runner.py`：全读，但迁移「该搬什么、已有值优先」的业务形状只按 docstring 判，未逐函数对拍旧布局真值。
- `src/system/versions.py` 的 `packaging` 引入是否应受契约约束（见判法缺口 1），本窗按现状不判违例。
- `src/system/links.py:18` 的 `_AUMID_ANCHOR_VAR`（卡 8 写 `app_identity.py:18`，现码在 `src/system/app_identity.py:18`；另 `proc.py:10` `_CREATE_NO_WINDOW` 与 `packaging/pack_spec.py:117` 同值）：两侧注释已互相点名「两处改名必须同步」，按判据 1 后半判为合规，未列违例。
- `src/system/distributions.py:17` `_PIN`／`:31` `_normalized` 与 `src/services/env_setup/deps_manifest.py:17` `_PIN_SPLIT`／`:92` `top_package_name`：两者输出不同（一个取版本要求、一个只取顶层包名），删一留一不能互替，按判据 1 门槛不中，**未**列为轮子。
- `src/system/plugin_declaration.py` 的 `ast` 校验逐节点规则（`:83-181`）已全读，未逐条造反例验证。

## 六、自证

- 扫了 `src/system`（含 `migrations/`）、`src/core`、`src/bootstrap` 全部 35 只 `.py`，逐只读模块 docstring、全部导入行、全部顶层 `def`/`class` 签名；超 250 行者按前言读前 80／末 40 并跳读函数体。
- 逐字典数：硬 9（S06-01～09），待核 3（S06-10～12），违例共 12 条；卡与现码不符 6 条；判法缺口 3 条；没判 5 项。
- 跨包复核用只读 grep：`atomic_write` 两侧 `md5` 同（`3296b02…`，按判据 1 与已定口径「隔边界必留两份」判为合规，未报）；`grant`／`digest` 两份已由 `cleanup-ledger-2026-12-05.md:93` 判保留，按前言不重复提合并。
- 本窗零代码、零配置、零 `.importlinter`、零 `pyproject`、零定稿卡改动；仅新建本报告一份。
