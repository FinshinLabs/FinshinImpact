状态：待施工

# S12　packaging 与旧插件壳（2026-12-08）

块号 S12，只读扫描。判法照 `_前言之判法.md` 六节形状，另加「packaging 职责卡草案」与「三种处置方案」两节。

## 一、范围与基数

- `packaging/` 全部 16 个 `.py`，合计 2,501 行（`wc -l` 实测）。超 250 行的 4 只：`packaging/build.py` 358、`packaging/launch/runtime.py` 401、`packaging/gen_release.py` 303、`packaging/pack_spec.py` 277。其中 `build.py` 358、`runtime.py` 401、`gen_release.py` 303 三只已过 `docs/coding-style-details.md:13` 的 300 行拆分触发线（扫描器 `_s2_split.py:23` 管，这里只作基数记，未复报）。
- 旧插件壳 12 只目录：`finshin/plugin/` 下 `badprobe`、`dep_probe`、`echo`、`grant`、`help`、`ping_a`、`ping_b`、`ping_c`、`ping_d`、`ping_e`、`ping_f`、`ping_g`（不含 `finshin/plugin/demo`，demo 是活插件，另有 `src/` 与 `declaration.py`）。12 只目录共 13 个 `.py`（`echo` 有 `__init__.py` 与 `_echo.py` 两只，余各一只）。
- **壳的现数＝12 只**，SDK 声明基数＝12 份 `pyproject.toml` 全部写 `finshin-sdk>=0.2.0,<0.4.0`（`dep_probe` 在第 5 行、其余在第 4 行）。SDK 实为 `finshin/sdk/pyproject.toml:7` 的 `0.4.0`。
- 排除：各壳 `build/`、`__pycache__`、`egg-info` 未读不计；`packaging/__pycache__` 不计。
- 未读：见第五节。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S12-01 | 形状 | `finshin/plugin/{badprobe,dep_probe,echo,grant,help,ping_a..ping_g}/pyproject.toml:4`（`dep_probe` 为 `:5`） | 12 份全部声明 `finshin-sdk>=0.2.0,<0.4.0`，区间上界 `0.4.0` 不包含 SDK 现值 `0.4.0`（`finshin/sdk/pyproject.toml:7`）。 | 合卡 14「所有插件（含 bundled）都声明 `finshin-sdk` 范围」与区间须含现版本；`src/system/plugin_manifest.py:281-293` `_load_allowed` 判「接口包区间缺失或不满足」即拒。 | 硬 |
| S12-02 | 形状 | `badprobe/__init__.py:6`、`dep_probe/__init__.py:5`、`echo/__init__.py:6`、`grant/__init__.py:3`、`help/__init__.py:3`、`ping_a..ping_g/__init__.py:3` | 12 只全部从 `finshin_sdk` 顶层取 `BasePlugin`／`MessageRoute`（`dep_probe` 另取 `HandlerContext`），而顶层 `finshin/sdk/src/__init__.py:13-80` 无这三个名，它们只在 `finshin/sdk/src/contracts/__init__.py:50,54,32`。 | 按卡 12 公开面表，插件只经 `finshin_sdk.contracts` 取这三只；顶层取件当场 `ImportError`，属准则 10「一名一出口」的错侧。 | 硬 |
| S12-03 | 形状 | `badprobe:15`、`dep_probe:38`、`echo:14`、`grant:6`、`help:6`、`ping_a:37`、`ping_b:27`、`ping_c:27`、`ping_d:37`、`ping_e:37`、`ping_f:37`、`ping_g:37`（均各自 `__init__.py`） | 12 只全部覆写 `message_routes()`，而现行 `BasePlugin`（`finshin/sdk/src/contracts/_plugin.py:112-126`）唯一入口方法是 `contract()`；`src/utils/plugin/_register.py:_collect` 调 `plugin.contract()`。 | 合卡 14「入口类继承 `BasePlugin` 并交出 `PluginContract`」；`message_routes` 全仓零定义零读方（grep 0 命中），即便能装载也交空路由。 | 硬 |
| S12-04 | 形状 | `finshin/plugin/echo/_echo.py:11-18,37` | `_echo.py` 从 `finshin_sdk.domain` 取 `HelpKeys`、`PluginFileName`，这两只在 SDK 全仓不存在（grep 0 命中）；`:37` 用 `PluginFileName.MANIFEST` 指向已废的 `plugin.toml`。 | 合卡 14「插件对 `finshin_sdk` 的依赖面」仅取存在的公开件；`BindFailure/CommandFlag/FlagValue/bind_command` 尚在 `finshin_sdk.domain`，余二名不存在。 | 硬 |
| S12-05 | 形状 | `src/system/plugin_manifest.py:216-219,281-293`；`src/bot/_managers/_service.py:157-158`；`finshin/plugin/<12 只>/*` | 12 只壳均无 `src/`、无 `declaration.py`；`_read_source` 对 `finshin/plugin` 下每个目录要求 `src/plugin.py`，缺即 `note_rejection(name, "包内缺入口模块")`，`_service.py:157-158` 每次扫描取走落 debug。 | 合卡 14 与准则 3：死目录仍占宿主扫描位，每次启动产 12 条拒绝日志；不落码的壳不应留在被生产扫描器读到的树。 | 硬 |
| S12-06 | 形状 | 同 S12-05；`devtools/gates.py:83-96`；`devtools/pyproject.toml` | 12 只壳无 `[tool.setuptools] package-dir`，`gates` 子仓发现读不到映射即跳过，ruff/pyright/pytest 三带全不覆盖；但宿主 `plugin_manifest` 仍扫。 | 合卡 14「十二只夹具都没有 package-dir，因此 gates 的子仓发现跳过它们」；同一批目录两套扫描器一个跳一个扫，属多路旁证。 | 硬 |
| S12-07 | 孤儿 | `finshin/plugin/<12 只>/plugin.toml`（共 12 份） | 12 份 `plugin.toml` 全仓零代码读方：唯一潜在读点 `echo/_echo.py:37` 用的 `PluginFileName.MANIFEST` 本身不存在（S12-04）。 | 合准则 3：零读方的数据文件删或接；现形态是死数据随壳常驻。 | 硬 |
| S12-08 | 轮子 | `packaging/gen_release.py:153-174` 对 `src/system/distributions.py:47-63` | 两处都解析依赖里 `finshin-sdk` 的版本约束：`gen_release._sdk_requires` 原样交出约束串，`system.distributions.requires_of` 按下限重排后交出。 | 合准则 1：同一算法两处；等价性需核（`_sdk_requires` 原样 vs `requires_of` 重排），不等价则两处须互指对方与隔开理由。 | 待核 |
| S12-09 | 轮子 | `packaging/launch/runtime.py:80-85` 对 `packaging/gen_release.py:196-199` | 两处都按 `stem.split("-")` 拆 wheel 文件名为「发行件名＋版本」；同属 packaging 一包内。 | 合准则 1：同包内同算法，删一处抽一件即可，无隔边界理由。 | 硬 |
| S12-10 | 多路 | `packaging/net_channel.py:91-119` 对 `packaging/launch/update.py:181-224` | 多源下载有两条实现：`download_verified`（被 `build.py:225`、`runtime.py:319`、`pack_fetch.py:63` 用）与 `update._download_one/_download_pass/_fetch_zip`（另起逐源＋zip 校验＋进度条）。 | 合准则 4：同一件事（逐源下载、坏件换源）两条代码路径；现分起给进度条，是否必分待核。 | 硬 |
| S12-11 | 轮子 | `packaging/pack_spec.py:36-41,76` 对 `src/system/links.py:22-25` | GitHub 账号／主仓／API 基址／UA（`FinshinLabs`、`FinshinImpact`、`https://api.github.com`、`Python-Script`）两处同值常量。 | 合准则 1：删一处能否工作取决于启动器早期能否引 `system`（`pack_spec.py:148` 自述启动器接上源码前不导入 system）；若必留两份，每份应互指对方与隔开理由，现无互指注记。 | 待核 |
| S12-12 | 孤儿 | `packaging/gen_catalog.py:126-133` | `_build()` 与 `_build_plugins()` 生产零消费者，只被 `devtools/tests/test_gen_catalog.py:154,159` 取；生产 `main()` 只走 `_build_all()`（`gen_catalog.py:141`）。 | 合准则 3：用例不算消费方，两只包装是孤儿候选；删读方（测试改走 `_build_all`）或并入。 | 硬 |
| S12-13 | 边界 | `finshin/plugin/badprobe/__init__.py:7` | `badprobe` 引 `from utils.logger import get_logger`，`utils` 在插件禁名表 `src/utils/external_scope.py:17-31`；该壳 docstring（`:1-4`）自述「专给许可面扫描拦」。 | 合卡 14「插件不许引本体顶层包」；此壳是有意越界夹具，但现形态既不被装载、也非登记豁免的可执行样例。 | 硬 |
| S12-14 | 多路 | `packaging/gen_release.py:19` 对 `src/system/distributions.py:11`、`src/system/plugin_manifest.py:19` | `SDK_DISTRIBUTION` 出现第三处直接取件点（packaging 直接 `from finshin_sdk`），叠在宿主已有两条出口之上。 | 合准则 10「一个名字一条出口」；packaging 是否受该判据约束待核（不在 `.importlinter` root_packages）。 | 待核 |

硬 11 条、待核 3 条（S12-08、S12-11、S12-14）。

## 三、卡与现码不符

1. 卡 14 违例预判把「从 SDK 顶层取 `BasePlugin`／`MessageRoute`」与「交 `message_routes()`」只归到 `echo`（`finshin/plugin/echo/__init__.py:6,14`），现码是 **12 只全犯**：取顶层见 S12-02 十二处坐标，交 `message_routes` 见 S12-03 十二处坐标。卡低估了范围，不是错坐标。
2. 卡 14 写「`docs/design/current-conclusions-2026-12-07.md` 待拍项写的是『删 9 只』，实数是 12 只」。现数复核为 **12 只**（不含 `demo`），卡正确；不符的是 `docs/design/current-conclusions-2026-12-07.md:132` 的「删 9 只」措辞（与附表二 D9 同一条）。
3. 卡 8 违例预判把 `src/system/digest.py:26` `bytes_digest` 记为「扫描器待核：src 范围内无消费方，`packaging/build.py:105` 在闸门全范围内消费」。现码核实无误：`packaging/build.py:105` 是 `bytes_digest` 的闸门内消费方。此条不是错，补记 packaging 对 `system` 的依赖事实（S12-14 同源）。

## 四、判法缺口

1. 十二只壳住在 `finshin/plugin/` **生产扫描树**里、被宿主生产扫描器逐次读（S12-05），却同时被判法第七节「测试、夹具不读不计」视为夹具。判法没区分「生产树里的夹具目录」与「tests 下的夹具」，五类也无「死目录占生产扫描位」的归属。实例：`src/system/plugin_manifest.py:216-219` 对 12 只壳每次 `note_rejection`。
2. 判法五类无「入口名／取件路径错侧」这一细类：S12-02、S12-03 现码既非孤儿也非典型多路，是「插件从错误的门面层（顶层 vs contracts）取入口名，且入口方法名对不上现行 `BasePlugin`」。实例：`finshin/sdk/src/__init__.py:13-80` 无 `BasePlugin`／`MessageRoute`，`finshin/sdk/src/contracts/_plugin.py:124` 才是 `contract()`。
3. 判法未定「发布工具 packaging 是否受 10 条横切判据约束」。packaging 不在 `.importlinter:2-13` 的 `root_packages`，也非子仓，但 import `system.*` 共 11 处（`build.py:64,105,215`、`launch/runtime.py:165,297,298`、`launch/update.py:110`、`launcher.py:55`、`net_channel.py:103`、`pack_fetch.py:37`、`pack_release.py:31,32`、`pack_spec.py:151`）。准则 1／2／10 是否及于它，判法没写。实例：S12-08、S12-11、S12-14 的三条待核都卡在这个缺口。
4. 版本钉死有两条事实源：`pyproject.toml` 的 `[tool.finshin-impact].sdk-version = "0.4.0"`（`packaging/pack_spec.py:230-246` 读）与 `finshin/sdk/pyproject.toml:7` 的 `version = "0.4.0"`。两处现同值但无互相校验，判法没给「钉死值 vs 自报值不一致时算哪类」。实例：`packaging/pack_spec.py:230`、`finshin/sdk/pyproject.toml:7`。

## 五、未读与没判

- packaging 16 只均读：模块 docstring、全部导入行、全部顶层 `def`/`class` 签名；4 只超 250 行（`build.py`、`launch/runtime.py`、`gen_release.py`、`pack_spec.py`）读全文。未逐行审内容逻辑的：`gen_catalog.py` 的 TOML 序列化（`_lines/_version_lines/_dump`）、`net_channel.py` 的重试节奏（`_take/_download_to`）、`launch/update.py` 的进度与换壳收尾（`_report_progress/_apply_update`）、`launch/runtime.py` 的装单合并（`_install_plan/_missing_bundled/_stamped_bundled`）只核结构未核分支正确性。
- 12 只壳：`__init__.py` 全读；`echo/_echo.py` 全读；各 `plugin.toml` 内容只读 `echo` 一份（`:1-13`），其余 11 份按同形未逐份读，孤儿判定按「无代码读方」的 grep 结论而非逐份内容。
- 没判：`runtime.py` 401 行、`gen_release.py` 303 行是否被 `devtools/style_waivers.toml` 罩；本篇按判法「行级交扫描器」未复报，若扫描器漏报需另核。`_build`／`_build_plugins` 若判为保留，其测试专用属性是否该由判法给「测试可保留包装」的例外，未判。

## 六、自证

- 扫了 `packaging/`（16 只 .py）与 `finshin/plugin/` 下 12 只壳（13 只 .py、12 份 plugin.toml、12 份 pyproject.toml）；对照读了 `finshin/sdk/src/__init__.py`、`contracts/__init__.py`、`contracts/_plugin.py`、`domain/__init__.py`、`src/system/{plugin_manifest,plugin_roster,plugin_rejections,distributions,links,tool_settings,instance_lock}.py`、`src/utils/{external_scope.py,plugin/_register.py,plugin/_manifest.py}`、`src/services/{adapter_catalog.py,env_setup/_wheel_install.py}`、`devtools/{gates.py,check_coding_style.py}` 相关行。
- 逐字典数：packaging 16 只 2,501 行；壳 12 只（13 只 .py）；壳 `pyproject.toml` 12 份全部钉 `>=0.2.0,<0.4.0`；SDK 现值 0.4.0。
- 违例硬 11 条、待核 3 条；卡与现码不符 3 条；判法缺口 4 条；没判 2 条。
- 零代码改动：本轮只读，仅新增本报告文件，未触碰任何 `.py`／`.toml`／`.importlinter`／定稿卡。

---

## 附一　packaging 职责卡草案（5 列，依现码）

**拿什么**

- 层位：不在 `.importlinter:2-13` 的 `root_packages`，非子仓，不受本体分层契约约束（同卡 11 devtools、卡 13 adapter、卡 14 plugin）。
- 外部依赖：只引 `finshin_sdk`（`packaging/gen_release.py:19` 取 `BUNDLED_KIND`、`PROJECT_NAME_PATTERN`、`SDK_DISTRIBUTION`）与标准库；对本体只经 `system.*` 五只子模块，全部函数体内延迟导入：`system.digest`（`build.py:105`、`launch/runtime.py:165,297`、`net_channel.py:103`、`pack_release.py:31`）、`system.links`（`build.py:215`、`launch/runtime.py:298`、`launch/update.py:110`、`pack_fetch.py:37`、`pack_release.py:32`）、`system.toml_read`（`pack_spec.py:151`）、`system.migrations`（`launcher.py:55`）、`system.startup_guard`（`build.py:64`）。
- 三条执行身份：构建脚本（`build.py`）、发布包启动器（`launcher.py` ＋ `launch/` 子包）、离线发布工具（`pack_fetch.py`、`pack_release.py`、`gen_catalog.py`、`gen_release.py`、`net_channel.py`、`pack_spec.py`、`unpack.py`）。
- 谁注入它：`pack_spec.attach_source_path()`（`pack_spec.py:123-131`）把包根 `src` 接进启动器导入路径，`pack_spec.attach_runtime_site()`（`:134-142`）接装好的 site-packages。

**该做什么**

- 组装发布包：暂存源码、预编字节码、放 SDK wheel 与内置件 wheel、压缩成 zip（`build.py:292-328` `_assemble`）。
- 首启补齐运行环境：取钉死接口包、解压嵌入式 Python、放开 site、部署 uv、装核心依赖与三只内置件、核齐后写已装标记（`launch/runtime.py:328-401` `ensure_runtime`）。
- 发布前自检与树/tag 一致：`pack_release.py:26-58` `check_release`、`:61-104` `refuse_tree_tag_mismatch`。
- 升级取件、覆盖白名单与换壳交接：`launch/update.py:104-155` `_apply_update`、`launch/shell.py:34-86` `apply_shell_update`、`:89-104` `retire_old_shell`。
- 生成在线目录：`gen_catalog.py:136-148` `main` 走 `gen_release.py:249-303` `release_row` 取每仓声明与 wheel 直链／指纹。
- 拉起主程序前跑实例配置迁移：`launcher.py:50-63` `_migrate_instances`。

**不许做什么**

- 不许引本体界面层与业务层：packaging 实测零 `ui`／`PySide6`／`bot`／`services` 导入（grep 0 命中），应保持。
- 不许在模块级 import `system.*`：启动器是冻结 exe，接上源码路径前无法导入本体（`pack_spec.py:145-156` docstring 自述；`build.py:105` 等都是函数体内）。
- 不许把宿主业务实现抄第二份：指纹、原子写、迁移逻辑只在 `system`／SDK 一份，packaging 只经调用面（现码 `net_channel.py:103` 走 `system.digest.file_digest`，符合）。

**公开面**

- 三个 `main` 入口：`packaging/build.py:331`、`packaging/launcher.py:84`、`packaging/gen_catalog.py:136`（另 `gen_release.release_row` 由 `gen_catalog` 同包导入，非独立入口）。
- 构建／启动共用契约：`pack_spec.py` 的 `ROOT/DIST/APP_NAME/EXE_NAME/STAGE/CACHE`、`PackLayout`（`:44-67`）、`PROJECT_MANIFEST_FILE`（`:16`）、`AUMID_ANCHOR_VAR`（`:113`，与 `src/system/app_identity.py:18` 同值须同步）、`SDK_RELEASE_URL`／`RELEASE_ZIP_URL`。
- 三问：packaging 的入口由构建流水与双击启动消费（包外按承诺依赖）→ 是；第三方作者用不到 → 是（私有工具）；改名会让发布流水返工 → 是。判入口公开、内部 helper 私有。

**违例预判**

- 12 只壳 SDK 区间排除现版本、从顶层取入口名、入口方法名过期（S12-01／02／03／04）。
- 12 只壳无 `src`／无 `declaration.py`，每启动落 12 条 `note_rejection`（S12-05）。
- `_sdk_requires` 与 `system.distributions.requires_of` 同算法（S12-08）；wheel 名解析两处（S12-09）；多源下载两套（S12-10）；GitHub 常量两处（S12-11）；`gen_catalog._build/_build_plugins` 测试专用（S12-12）；12 份 `plugin.toml` 死数据（S12-07）。

---

## 附二　三种处置方案（不替用户拍板）

| 方案 | 做法 | 代价 |
|---|---|---|
| A. 随发布留着并修好 | 把 12 只壳补成现行插件形状：加 `src/`、`declaration.py`、改 `contract()`、从 `finshin_sdk.contracts` 取入口、区间改 `>=0.4.0,<0.5.0`。 | 12 只 × 多文件返工量大；它们只是样例／夹具，修好也无生产价值，且继续占宿主每次启动的扫描位（S12-05）。 |
| B. 移进 bundled | 挑仍有样例价值的搬进 `finshin/bundled` 规范仓，按独立版本、独立 wheel 随包发。 | bundled 是随包发布件，要把夹具升成产品负担；`finshin/bundled` 短名表 `BUNDLED_PLUGINS = {help, grant, ai}`（`src/system/plugin_roster.py:15`）已被三只占，同名壳会撞「短名撞内置」（`src/system/plugin_manifest.py:289`）。 |
| C. 整只删 | 删 12 只壳目录（含 12 份 `plugin.toml`）。 | 丢掉命令名冲突／越界／依赖探针这些回归样例；`devtools/tests/test_plugin_search.py:57` 的 `ping_a` 只是字面 name、不依赖目录，`docs/design/_naming_evidence.json` 的引用是可由指纹重生成的证据。 |

**推荐（按「不分授权不落码」口径，不自行开工）**：C 为主，另立一支「回归夹具规范化」只读窗，把仍有价值的冲突／依赖样例按现行 bundled 或 devtools 夹具形状重建。理由：现壳全都 import 即失败、永远进不了候选表（S12-02／03／04）、每启动还产 12 条 `note_rejection`（S12-05），留着是纯噪声；A 与 B 都要为夹具背产品级负担。该推荐只是建议，删与不删、搬与不搬由用户拍板，本块零改动。
