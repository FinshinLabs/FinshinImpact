状态：待施工

# D 裁清单（2026-12-08）

本文件是全仓重整最后一段的裁定账。只写裁定与排期，不改任何源码。

## 第一节　范围与方法

### 1.1 输入

- 12 份块报告：`docs/design/package-audit-2026-12-08/` 下 `S01-ui-dialogs.md`、`S02-ui-guide-primitives.md`、`S03-ui-windows.md`、`S04-services.md`、`S05-utils.md`、`S06-system-core-bootstrap.md`、`S07-skin-data-exceptions.md`、`S08-bot-bundled-small.md`、`S09-sdk.md`、`S10-tg-ai.md`、`S11-devtools.md`、`S12-packaging-plugin-shells.md`，以及共用判法 `_前言之判法.md`。
- 补漏：`docs/design/package-audit-2026-12-08/G-补漏.md`。
- 旧 93 条对账：`docs/design/package-audit-2026-12-08/C-93-merge-candidates.md`。
- 判据与卡：`docs/design/package-cards-2026-12-08.md`（本轮同步修订后的 15 张卡与十条准则）。
- 已定口径：`docs/design/current-conclusions-2026-12-07.md`；保留不并清单：`docs/design/cleanup-ledger-2026-12-05.md:93`。
- 机器读数：闸门全范围（`src packaging devtools` 加 6 子仓）实跑 **硬性 0 / 待核 18 / 豁免 21**；超 250 行文件 **32 只**（`devtools/check_coding_style.py` 与逐文件 `wc -l`）。

### 1.2 每条怎么裁

1. **回现码核坐标**：报告给的 `文件:行` 逐条用 Read/grep 复核；坐标漂移的以现码为准（卡与本文件都按现码写）。本窗复核过的关键项：`src/utils/network/__init__.py:9,11-25`、`src/utils/logger/__init__.py:20-28,51`、`src/utils/plugin/_register.py:50,79,82,103,130,135`、`src/utils/network/_client.py:22-23,139-142,171-174`、`src/utils/config/__init__.py:9,12,13,189`、`src/services/tasks/_queue.py:19,28-30,63-64`、`src/services/tasks/_service.py:133-158`、`src/system/migrations/_toml.py:63-97`、`finshin/sdk/src/contracts/_manifest.py:16,20,21`、`finshin/sdk/src/contracts/_network.py:9-11,14`、`finshin/sdk/src/__init__.py:14-79`、`finshin/adapter/tg/src/{entry.py:6-25,_credential.py:26-32,_event.py:118-133,180,_media.py:68-101}`、`finshin/bundled/ai/src/{_config.py:233,334,301-309,_markdown.py,core/_store.py:22,65-82}`、`devtools/{pyproject.toml:7-12,22-27,_style_checks/__init__.py:6-13,check_coding_style.py:40-45,_style_checks/_doc_carriers.py:16,_style_checks/_common.py:197,279}`、`packaging/{launch/runtime.py:80-85,gen_release.py:196-199,net_channel.py:91-119,gen_catalog.py:126-133}`、12 只旧壳的 `__init__.py` 与 `pyproject.toml`。
2. **裁三档**：**改**＝码真错，进施工；**不改**＝报错了（判据套不上或现码已合规），撤报、只删卡里的条目；**待拍**＝现码事实成立但处置要用户定（取舍、时点、归属）。
3. **区分卡错与码错**：卡错只改卡（本窗已改）；码错才进批次。两类在第二节分表记。
4. **批次**：按 `docs/design/current-conclusions-2026-12-07.md:108` 的发布顺序「SDK 0.4.0 → TG 0.4.x → 本体 dev10」排，见第三节。
5. **SDK 冻结相关**：该条改动了 `finshin/sdk/src/**` 的公开面、契约字段或常量，或消费方须随它同批改，判「是」；纯本体/工具侧判「否」。

### 1.3 计数口径

- 逐条基数：S01 8、S02 16、S03 11、S04 8、S05 12、S06 12、S07 21、S08 20、S09 25、S10 19、S11 9、S12 14，合计 175。
- 加 G-01～03 三条、C-93 §四五个议题；其中 §四-1（`.bak`）与 S06-01 同、§四-2（八 `bind_*` 抢在合并前落）与 S09-15 同，两条与 S 行重合不另计；§四-3/4/5 三条为新增。**独立条目 181**。
- 2.15 另列「复核推翻（码不改，卡改）」11 行（X-01～11），不计入 181；2.16 列卡改动位置。第二节表行合计 **194**（181 ＋ 11 行复核 ＋ 2 行重合的 C-93）。
- 坐标约定：2.1～2.14 按块分表，文件名是相对该块包根写的（例 2.9 的 `__init__.py` 指 `finshin/sdk/src/__init__.py`，2.10 的 `tg/_event.py` 指 `finshin/adapter/tg/src/_event.py`，`ai/_config.py` 指 `finshin/bundled/ai/src/_config.py`）；全仓级引用在第四、五节一律写完整仓相对路径。

## 第二节　逐条裁定表

列含义：裁＝改/不改/待拍；批次＝第三节的窗名，W0 为本设计与对账窗（零代码）；SDK＝SDK 冻结相关（是/否）。

### 2.1 S01 ui._dialogs（8 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S01-01 | `_settings/__init__.py:66,73` 门面既代发又定义 `ConfigMode`/`SettingsDialog` | 改 | 门面只留代发，定义移实现模块（细则 5/9） | W5 | 否 |
| S01-02 | `_settings/__init__.py:1-318` 318 行 | 改 | 超 300 硬线，无行数豁免 | W5 | 否 |
| S01-03 | `_settings/_chrome.py:1-308` 308 行 | 改 | 同上 | W5 | 否 |
| S01-04 | `_file_row.py:164-165` 与 `_file/_resolve.py:107-108` 同句预检 | 改 | 同判两路，删调用方预检留 `resolve` 一处（`:104-105` 的 `file_no_change` 另义保留） | W5 | 否 |
| S01-05 | `_settings/__init__.py:103-105` 与 `_chrome.py:83-85` 三份状态各存 | 待拍 | 只留一处持有需定读写态边界 | W5 | 否 |
| S01-06 | `_diff.py:208-218` 与 `:221-232` 两构造前六句同 | 改 | 能抽公共构造，删一处不碍另一处 | W5 | 否 |
| S01-07 | `_check.py:130-133` 与 `_wait.py:72-75` 转圈推进三行同 | 改 | 同算法两处，抽共用件 | W5 | 否 |
| S01-08 | `_settings/__init__.py:182-186` 与 `:304-308` dict 推导同形 | 改 | 合并为一处 | W5 | 否 |

### 2.2 S02 ui._guide 与 _primitives（16 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S02-01 | `_panel.py:136,183`、`_search.py:39` 显示名三处，发布方 `deps_manifest.py:59` 已有 | 改 | 三处同包同算法，删两处不碍调用方 | W5 | 否 |
| S02-02 | `_conflict.py:96,113`、`_search.py:49` 取 `command.cmd` 三遍 | 待拍 | 与 `utils/plugin/_manifest.py:44` 同形，但 `_guide` 禁直连 utils，是否留双须裁 | W5 | 否 |
| S02-03 | `_picker.py:42` 与 `_launch.py:37` 备注名拼法同 | 改 | 删一处另一处照原样工作 | W5 | 否 |
| S02-04 | `_catalog_task.py:24-40` 与 `_versions_task.py:27-45` 线程 `run` 骨架同 | 改 | 抽一只后另一只可删 | W5 | 否 |
| S02-05 | `_launch.py:62` 与 `_platform.py:61` 正计时同 | 改 | 正计时壳只留一份 | W5 | 否 |
| S02-06 | `_platform.py:46` 与 `_versions_dialog.py:39` 关窗暂养线程两份 | 待拍 | 与 `_windows/_controllers/_threads.py:11` 完整版隔契约，是否留双须裁 | W5 | 否 |
| S02-07 | `_startup.py:32` 与 `_panel.py:70` 查缺 pin 同判 | 待拍 | 一份取列表一份取计数，合并须定返回形状 | W5 | 否 |
| S02-08 | `_picker.py:102,150` 置灰两套机制 | 待拍 | 列表已带 `enable_on_selection`，手写照是否删须定覆盖范围 | W5 | 否 |
| S02-09 | `_guide/_form.py:1-308` 308 行 | 改 | 超 300 硬线，无豁免 | W5 | 否 |
| S02-10 | `_guide/_panel.py:1-304` 304 行 | 改 | 同上 | W5 | 否 |
| S02-11 | `_platform.py:112`、`_versions_dialog.py:108`、`_panel.py:261` 对自发值 `isinstance` | 改 | 信号由包内自发，应带确定类型；与 S03-05 的 Qt 限制一并定 | W5 | 否 |
| S02-12 | `_platform.py:38`、`_platform_text.py:20` 消费方手写发布方成员表 | 待拍 | 文案归哪侧仍须裁 | W5 | 否 |
| S02-13 | `_popup.py:16` 对 `_dialogs/_notice.py:132` 弹窗两条实现 | 待拍 | 隔 `guide-pre-profile-safe`，留双须在对侧写明理由 | W5 | 否 |
| S02-14 | `_primitives/_dialog.py:87` `hold_on_top` 仅内部调用 | 改 | 加 `_` 或收内部路径（准则 2/3） | W5 | 否 |
| S02-15 | `_primitives/_list.py:22` `set_fine_scroll` 仅构造调用 | 改 | 加 `_` | W5 | 否 |
| S02-16 | `_search.py:27`、`_panel.py:60`、`_picker.py:30` Qt 角色常量三份 | 待拍 | 是否按列表归属各留并写明隔开须裁 | W5 | 否 |

### 2.3 S03 ui（_windows/_bridge/_lifecycle/顶层）（11 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S03-01 | `_windows/_file_reviews.py:19-23` 与 `bot/_managers/_initialization.py:38-44` 三字段类同 | 待拍 | 归谁（P5）未拍；跨 ui/bot 两树 | W5 | 否 |
| S03-02 | 同上 `:26-34` 与 `:47-57` 七字段类同 | 待拍 | 字段序不同，删一处不成立；P5 未拍 | W5 | 否 |
| S03-03 | `_windows/_controllers/__init__.py:25-31` 与 `:42` 控制器清单两处 | 改 | 同族清单只在一处定义（准则 6） | W5 | 否 |
| S03-04 | `_windows/_file_reviews.py:50-51` 对自发 `root` 做 `isinstance` | 改 | 准则 8，包内自发不加兜底 | W5 | 否 |
| S03-05 | `_bridge/_mediator.py:19,20-22,23,29-31,32-34,44-46,47-49,53-55,56-58,63` 十路 `object` 载荷 | 待拍 | Qt 信号类型限制可能逼 `object`，须裁 | W5 | 否 |
| S03-06 | `_controllers/_settings.py:94-112`、`_source_probe.py:147,161`、`_main_window.py:213,225` 消费方再校验 | 待拍 | 随 S03-05 定 | W5 | 否 |
| S03-07 | `bootstrap/_slot.py:23` `_GUI_MODULES` 绕门面导 `ui._windows`/`ui._bridge` | 待拍 | 启动预热刻意绕门面是否算例外 | W6 | 否 |
| S03-08 | `_bridge/_mediator.py:23` `config_sources_verified` 无 `.emit` | 待拍 | 台账已记「删/补发端待拍」 | W5 | 否 |
| S03-09 | `_windows/_controllers/_verify.py:57` `start_round` 仅用例调 | 改 | 若无意作测试钩子则删（准则 3） | W5 | 否 |
| S03-10 | `_bridge/_signal.py:17,29,35-40` 按 tag 摘连接仅用例用 | 待拍 | 留作测试钩子须明说 | W5 | 否 |
| S03-11 | `_controllers/_base.py:43`、`_main_window.py:129,166` `btn_` 拼装三处 | 待拍 | 按钮键单源须定落点（C-93 03-C3） | W5 | 否 |

### 2.4 S04 services（8 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S04-01 | `adapter_credential.py:25` 导入口不过 `check_external_imports` | 改 | 准则 4，三条导入路并一道前置检查 | W6 | 否 |
| S04-02 | `tasks/_service.py:133,146-147,151-158` `_service` 每次换对象无清空 | 改 | 准则 7，收冻结单例或显式键清空 | W6 | 否 |
| S04-03 | `tasks/_queue.py:19,28-30,63-64` `_arrived` 只服务死字段 | 改 | 准则 3/5，连写方一起删；字段在 SDK | W1＋W6 | 是 |
| S04-04 | `adapter_catalog.py:169` 与 `adapter_manifest.py:253` `_platform_of` 同算法 | 改 | 同包两处，删一处不碍另一处 | W6 | 否 |
| S04-05 | `release_feed.py:101-108` 手写 version 校验，`system/tool_settings.py:35` 已有单源 | 改 | 删手写分支改走单源 | W6 | 否 |
| S04-06 | `env_setup/deps_manifest.py:29-34` 纯转发 `shadowed_plugins` | 改 | 一名一条出口（准则 10） | W6 | 否 |
| S04-07 | `ui/_guide/_panel.py:274-276` 与 `env_setup/deps_startup.py:73` 各算目录指纹写同状态 | 待拍 | 同一状态写入无判据，须定一条写入路 | W5＋W6 | 否 |
| S04-08 | `env_setup/platform_apply.py:85-109` 与 `platform_state.py:92-111` 兼容判定两条 | 待拍 | 下载期判 METADATA 对计划期判目录行，是否必分须裁 | W6 | 否 |

### 2.5 S05 utils（12 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S05-01 | `plugin/_register.py:50,82,135` `_LOADED` 只增不清 | 改 | 准则 7，须带删出口；用例清空不算删出口 | W4 | 否 |
| S05-02 | `lifecycle.py:13,19,88` `hook_sync` 桶键零写方 | 改 | 准则 3，桶键与处理分支删或接写方 | W4 | 否 |
| S05-03 | `network/_link.py:67` `span_text` 生产零读 | 改 | 准则 3，属性删（UI 只读 `timer_text`/`retries`） | W4 | 否 |
| S05-04 | `network/_client.py:22-23` 与 SDK `contracts/_network.py:10-11` 同值超时 | 改 | 准则 1，并进 SDK 单源 | W1＋W4 | 是 |
| S05-05 | `config/_io.py:139-184` 与 `system/migrations/_toml.py:63-97` TOML 渲染同形 | 改 | utils 可引 system，删 utils 那份走 `system/toml_syntax` 单源 | W4 | 否 |
| S05-06 | `network/__init__.py:9`、`_probe.py:10`、`tg/_plan.py:18` `RowStatus` 多取路 | 改 | 准则 10，统一走 `utils.network` 门面一条 | W2＋W4 | 否 |
| S05-07 | `network/_client.py:139-142` 对 `:171-174` httpx 翻译四行重复 | 改 | 准则 1，抽一处 | W4 | 否 |
| S05-08 | `config/__init__.py:9,12` 门面裸导入 `Sequence`/`ConfigRef` | 改 | 细则 143，改 `as _` 别名 | W4 | 否 |
| S05-09 | `bot/_service.py:76,137` 对 `:154,157-158`、`bot/_main.py:270` 同件两路 | 待拍 | 已定 P7 未拍，属 lifecycle 工具去留 | W6 | 否 |
| S05-10 | `config/__init__.py:83-215` 门面 17 个顶层 `def` | 待拍 | 门面定义业务编排，拆法须裁 | W4 | 否 |
| S05-11 | `config/__init__.py:68,134,139,150,158` 五名公开导出、包外零消费 | 待拍 | 准则 2 三问全否，收回私有或留子模块须裁（包内互用走直连） | W4 | 否 |
| S05-12 | `plugin/_register.py:103` 对 `plugin_manifest.py:134,232` `module` 同值冗余 | 改 | 准则 1/5，删 `module` 或读方改 `entry`；两处读方 `_register.py:103`、`_managers/_service.py:144` | W1＋W6 | 是 |

### 2.6 S06 system/core/bootstrap（12 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S06-01 | `migrations/_runner.py:28`、`_0001_old_layout.py:35`、`_0002_ai_layout.py:53` 同 `.bak` 常量 | 待拍 | S06 判可并、`cleanup-ledger-2026-05:93` 判迁移快照不抽，两规则同权（C-93 §四 1） | — | 否 |
| S06-02 | `distributions.py:11` 与 `plugin_manifest.py:19` `SDK_DISTRIBUTION` 两路 | 待拍 | P8 未拍（走 distributions 还是全走 SDK 直取） | W4 | 否 |
| S06-03 | `tool_settings.py:21` `_CACHE` 无失效出口 | 改 | 准则 7，加清空/失效出口 | W4 | 否 |
| S06-04 | `plugin_declaration.py:30` `_read_code_declaration` 零调用 | 改 | 准则 3，删 | W4 | 否 |
| S06-05 | `plugin_manifest.py:76` `installed_plugins` 仅同模块用 | 改 | 准则 2 三问全否，加 `_` | W4 | 否 |
| S06-06 | `migrations/_0002_ai_layout.py:1-339` 339 行 | 改 | 超 300 硬线，无行数豁免 | W4 | 否 |
| S06-07 | `instance_lock.py:28,65,70` `_instance_handle` 只写不读 | 改 | 准则 3，连写方删 | W4 | 否 |
| S06-08 | `plugin_manifest.py:134,232` `version` 两处写零读 | 改 | 准则 5，字段与构造参数删；字段在 SDK | W1＋W4 | 是 |
| S06-09 | `core/_repository.py:69` 与 SDK `contracts/_access.py:11` 同名四方法 | 待拍 | P4 未拍（三形状并成哪种） | W3 或 W4 | 是 |
| S06-10 | `module_mount.py:9` `mount_package` 公开但同包用 | 待拍 | P12 未拍（加不加 `_`） | W4 | 否 |
| S06-11 | `migrations/_toml.py:13,86,90` 与 `utils/config/_io.py:139,163,168` TOML 两套 | 改 | 同 S05-05，单源落 `system/toml_syntax`，utils 侧删除 | W4 | 否 |
| S06-12 | `bootstrap/_slot.py:231-247` 与 `system/startup_guard.py:13-24` 启动崩溃兜底两条 | 待拍 | 覆盖相位不同（导 bootstrap 前 vs 主流程内），是否真重复须裁 | W4＋W6 | 否 |

### 2.7 S07 skin/data/exceptions（21 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S07-01 | `messages/_check.py:61` `LOCAL_ONLY` 零读 | 改 | 准则 3，删常量 | W4 | 否 |
| S07-02 | `messages/_check.py:66` `REASON_RECHECK` 零读 | 改 | 准则 3，删（`:64,65` 有读方保留） | W4 | 否 |
| S07-03 | `messages/_check.py:81` `WRITTEN` 零读 | 改 | 准则 3，删 | W4 | 否 |
| S07-04 | `theme/_settings.py:113` `pending_color` 零读 | 改 | 准则 3，删字段（`_table.py:30` 取的是 `FiveStateDialogTheme`） | W4 | 否 |
| S07-05 | `data/_sqlite/_principal.py:46-52` `_to_dto` 零调用 | 改 | 准则 3，删 | W4 | 否 |
| S07-06 | `data/_schema.py:40-51` `group_message` 零读写 | 改 | 码真错：0.4.0 前撤表，`current-conclusions:55` 已拍 | W3 | 否 |
| S07-07 | `_schema.py:22-38`＋`_sqlite/_media.py`＋`_factory.py:29,38` 会话表与 `media_asset` 已排期撤 | 改 | 码真错：同 S07-06，`media_asset` 随消息表撤（`:117` 已拍） | W3 | 否 |
| S07-08 | `_schema.py:16` `display_name` 只有写 | 改 | 准则 5，列与 `upsert` 形参删 | W4 | 否 |
| S07-09 | `_gui.py:43-50` 与 `_plugins.py:68-76` 兜底策略不同 | 改 | 准则 4，并到一处（P14 落哪种） | W4 | 否 |
| S07-10 | `_gui.py:11` 与 `_plugins.py:10` 族基类公开两制 | 待拍 | P13 未拍 | W4 | 否 |
| S07-11 | `_adapter.py:21-22` `__str__` 与 `describe_error` 两条人话出口 | 待拍 | 删 `__str__` 或归一，须裁 | W4 | 否 |
| S07-12 | `_misc.py:48-49` 三按钮常量只服务组表 | 待拍 | 半孤儿删法无判例 | W4 | 否 |
| S07-13 | `_misc.py:65-73` `TOOLBAR_BUTTONS` 布局数据住文案类 | 待拍 | 上移 UI 还是只留文案须裁 | W5 | 否 |
| S07-14 | `theme/__init__.py:46-70` 21 只为散装单例 | 待拍 | 细则 5 收命名空间类的取舍 | W4 | 否 |
| S07-15 | `theme/_dialogs.py:83` 对 `:121`、`:84` 对 `:122` 动画常量两份 | 改 | 同值收模块级共用常量两处引用 | W4 | 否 |
| S07-16 | `theme/_dialogs.py:47-48` 对 `:212-213`、`:37` 对 `:199`、`_settings.py:115` 底色/字体同值 | 改 | 收调色板/字体令牌一源 | W4 | 否 |
| S07-17 | `qss/_guide.py:118-141` 滚动条字面量而别处读令牌 | 改 | 改读 `SCROLLBAR` 令牌 | W4 | 否 |
| S07-18 | `qss/_guide.py:11-13` `PALETTE as SURFACE` 别名 | 改 | 用本名 | W4 | 否 |
| S07-19 | `qss/_settings.py:179-192` 设置窗底串手拼 | 改 | 改走 `with_dialog_base`（准则 4） | W4 | 否 |
| S07-20 | `messages/_picker.py:55` `PLATFORM_NAMES` 手写平台名 | 待拍 | 显示名单源归适配器声明还是 skin 须裁 | W4 | 否 |
| S07-21 | `_sqlite/_task.py:131` 与 `_sqlite/_media.py:83` `split(".",2)` 两处 | 待拍 | 是否由 SDK 提供回拆函数须裁 | W4 | 否 |

### 2.8 S08 bot/bundled 小插件（20 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S08-01 | `bot/_main.py:74,109-111` `_bot_task` 零读 | 待拍 | 若为防回收须写明理由 | W6 | 否 |
| S08-02 | `bot/_service.py:58-61` `is_running` 零读 | 改 | 准则 3，删属性或接读方 | W6 | 否 |
| S08-03 | `demo/src/plugin.py:52,134,142,144-149` `_notice` 写不读 | 改 | 准则 3/5，字段与模板项一并处置 | W2 | 否 |
| S08-04 | help/grant `_bot_messages.py:1-22` 与 ai 逐字同 | 改 | 细则 8，抽 `_shared` 一份 | W2 | 否 |
| S08-05 | grant/help 各带本侧不用的命令常量 | 改 | 准则 3，按 `_shared` 拆分各留用到的 | W2 | 否 |
| S08-06 | `bot/_access_host.py:12,20-24` `_grant_repo` 懒单例无清空 | 待拍 | P6 未拍（冻结注入还是显式键缓存） | W6 | 否 |
| S08-07 | `bot/_managers/_manager.py:32-34` 对自己对象 `hasattr` 兜底 | 改 | 准则 8，删兜底 | W6 | 否 |
| S08-08 | `bot/_main.py:152-218` `_wire_signals` 63 行 | 改 | 细则 2，拆到 60 内 | W6 | 否 |
| S08-09 | `bot/_managers/_session_carry.py:10,19-29,47` bot 层直连 `aiosqlite` 写 AI 私有库 | 待拍 | 表归属随 §二 3 插件私有库口径未拍 | W3 | 否 |
| S08-10 | `bot/_main.py:98` 与 `_adapter_host/_assembly.py:22` `bind_plugin_hosts` 两次 | 待拍 | 随 S09-15 单入口收口定 | W6 | 是 |
| S08-11 | `bot/_access_host.py:27-49` `_LazyGrantRepository` 第三形状 | 待拍 | P4 未拍 | W6 | 是 |
| S08-12 | `bot/_adapter_host/_parts.py:26-47` `parts_for` 每次新建 | 待拍 | 轻量入口件是否要冻结无判据 | W6 | 否 |
| S08-13 | `bot/_task_queue_host.py:10-34` 与 `_access_host.py:27-49` 两懒代理同形 | 待拍 | 「为何不能直接绑实例」须写明 | W6 | 否 |
| S08-14 | `bot/_managers/_manager.py:103-150` 八个薄转发 | 待拍 | 签名差异是否必要须裁 | W6 | 否 |
| S08-15 | `_managers/_settings.py:68` 与 `_apply.py:67,99,275-277` 代理值两份 | 改 | 同语义状态单点持有 | W6 | 否 |
| S08-16 | `_session_carry.py` 对 `ai/core/_session.py:18-38,188-208` 会话表两定义两连接 | 待拍 | 随 §二 3 与消息表批次 | W3 | 否 |
| S08-17 | `demo/src/declaration.py:16-23` 与 `plugin.py:144-155` 声明参数不被处理 | 待拍 | 样板插件留白是否故意须裁 | W2 | 否 |
| S08-18 | `bot/_catalog_host.py:9` 等四只单函数模块 | 待拍 | 宿主胶水是否算一函数一文件例外 | W6 | 否 |
| S08-19 | `help/src/_commands.py:69-87,119-121` 同判与同绑各算两次 | 改 | 准则 1，各算一次 | W2 | 否 |
| S08-20 | `bot/_service.py:137-139,141-142,154,157-158` 收尾两路，`dispatch_start` 抛错残留 | 待拍 | P7 未拍；注册后须保证成对注销 | W6 | 否 |

### 2.9 S09 SDK（25 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S09-01 | `__init__.py:40`、`_error_guard.py:29` `guard` 门面零生产消费 | 待拍 | P3 未拍（撤面还是留门面）；`development-plugin.md:80` 有承诺 | W1 | 是 |
| S09-02 | `__init__.py:16`、`_access.py:31` `is_admin` 包外零调用 | 改 | 已拍转内部（`current-conclusions:19`） | W1 | 是 |
| S09-03 | `__init__.py:18`、`_access.py:24` `owner_id` 同 | 改 | 已拍转内部（同上） | W1 | 是 |
| S09-04 | `__init__.py:23`、`_atomic_write.py:18,21` `write_bytes_atomic` 包外零调用 | 改 | 准则 2，撤门面留包内 | W1 | 是 |
| S09-05 | `__init__.py:39`、`_digest.py:14,24` `text_digest` 同 | 改 | 准则 2，撤门面 | W1 | 是 |
| S09-06 | `contracts/_task.py:25` `TaskItem.sequence` 与 `_queue.py` 簿记 | 改 | 已拍删（`:58`）；表列 `task.sequence` 另活不删 | W1＋W6 | 是 |
| S09-07 | `contracts/_manifest.py:20` `version` 零读 | 改 | 已拍删（`:58`） | W1＋W4 | 是 |
| S09-08 | `contracts/_manifest.py:16,21` `module` 与 `entry` 同填 | 改 | 准则 4，留 `entry`；两读方改读 | W1＋W6 | 是 |
| S09-09 | `contracts/_network.py:10-11` 与宿主同值超时 | 改 | 准则 1，单源 | W1＋W4 | 是 |
| S09-10 | `__init__.py:96`、`plugin_manifest.py:19`、`distributions.py:11` 两条出口 | 待拍 | P8 未拍 | W4 | 是 |
| S09-11 | `contracts/_plugin.py:112` `BasePlugin` 非 ABC | 改 | 已拍（`:139`） | W1＋W2 | 是 |
| S09-12 | `contracts/_assembly.py:16-30,33-46` `assemble` 裸参 | 改 | 已拍 `assemble(view, platform, media_dir)`（`:64-65`、`:139`）；视图具体形状待拍（`:120`），落码前须定 | W1＋W2 | 是 |
| S09-13 | `contracts/_assembly.py:16-30` `CredentialSpec` 单 item | 改 | 已拍 section＋fields（`:66`） | W1＋W2 | 是 |
| S09-14 | `_steps.py:16,26,37-50` `StepFlow` 模块级卡表 | 改 | 已拍实例属性＋删 name（`:57`） | W1＋W2 | 是 |
| S09-15 | `__init__.py:15,27-28,36-37,42,48,52,60-62,78-79` 八 `bind_*` 与 `HostPaths`/`host_paths`/`plugin_catalog`/`describe_error` | 改 | 已拍撤收（`:28`/`:139`）；单入口具体形状须设计窗先定 | W1＋W6 | 是 |
| S09-16 | `__init__.py:14,17,19` 与 `grant/_commands.py:16,18,20` 三 admin 函数 | 改 | 已拍不留公开面（`:19`）；`development-plugin.md:72` 承诺相冲须同批改文档 | W1＋W2 | 是 |
| S09-17 | `contracts/_network.py:14`、`_network.py:10,13,19` `NetworkClient` 三处标注 | 改 | 已拍换 `BaseClient(ABC)`（`:28`/`:139`） | W1＋W4 | 是 |
| S09-18 | `contracts/_plan.py:96`、`utils/check/_verify.py:185` `accepted_row` 只写 | 改 | 准则 3/5，删字段与构造参数 | W1＋W4 | 是 |
| S09-19 | `contracts/_config.py:57` `FieldSpec.tags` 零读零写 | 改 | 准则 5，删 | W1 | 是 |
| S09-20 | `contracts/_plugin.py:36` `MomentEvent.moment` 仓内零读 | 待拍 | 对外时机回调契约字段，仓内不可证（S09 缺口 4） | W1 | 是 |
| S09-21 | `contracts/_access.py:11`、`core/_repository.py:69`、`bot/_access_host.py:27` 三形状 | 待拍 | P4 未拍 | W1 或 W4 | 是 |
| S09-22 | `dto/_content.py:38` `MediaEntryDTO.message_id` 零读 | 待拍 | 对外 DTO；若按 `file_id` 同批删则并入 W3 | W1 或 W3 | 是 |
| S09-23 | `dto/_interaction.py:63` `InboundEventDTO.created_at` 零读 | 待拍 | 同 S10-03 同一字段，两报告置信不同，合并裁 | W1 | 是 |
| S09-24 | `dto/_identity.py:44`、`domain/ids.py:11` `dotted`/`MessageKey` 只用例读 | 待拍 | 对外便利属性，三方是否用不可证 | W1 | 是 |
| S09-25 | `exceptions/_contracts.py:26` `PluginError` 零生产引用 | 待拍 | 是否留作第三方异常基类 | W1 | 是 |

### 2.10 S10 tg 与 ai（19 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S10-01 | `tg/_media.py:68-101` `PhotoIdCache` 平台机制在实现层 | 改 | 对 §十四「住 features」；对 `file_id` 私有列随表落库口径；卡 13 原「已守无实例」被推翻 | W2 | 否 |
| S10-02 | `tg/_event.py:118-133` 入站 `file_id` 只写 | 改 | 已拍「删 `file_id` 与消息表同批」（`current-conclusions:117`） | W3 | 是 |
| S10-03 | `tg/_event.py:180` `created_at` 只写 | 待拍 | 同 S09-23 同一 DTO 字段，对外契约不可证 | W1＋W2 | 是 |
| S10-04 | `tg/features/album.py:36-46` 对 `:49-59` `AlbumBatch`/`_Pending` 同 | 改 | 准则 1，删 `_Pending` | W2 | 否 |
| S10-05 | `ai/_bot_messages.py:16-21` 六常量本插件零读 | 改 | 准则 3/5，按 `_shared` 拆分 | W2 | 否 |
| S10-06 | `tg/entry.py:20-25` `_assemble` 裸参 | 改 | 已拍 `assemble(view, platform, media_dir)` | W2 | 是 |
| S10-07 | `tg/_credential.py:26-32` `CredentialSpec` 单 item | 改 | 已拍 section＋fields | W2 | 是 |
| S10-08 | `ai/services/_receipt.py:55,81` 全表 `pending_items`＋`fail_dead` | 改 | 已拍「撤 `fail_dead`，`pending_items(短名)`」（`:81`） | W2 | 是 |
| S10-09 | `ai/services/_ai_chat.py:26-32` 入队填两键 | 改 | 已拍串行键 `f"{principal_key}.{kind}"` 只填 principal（`:77`） | W2 | 是 |
| S10-10 | `ai/_markdown.py:1-54` 纯正则清洗 | 改 | 已拍 html.parser＋表格列表＋CommonMark flanking | W2 | 否 |
| S10-11 | `ai/_config.py:301-309`、`core/_store.py:76-82,131-147`、`_utils.py:74-80` 两套「正文是否变」判定 | 改 | 准则 4，同一判定一条路 | W2 | 否 |
| S10-12 | `ai/_config.py:1-334` 334 行 | 改 | 超 300 硬线 | W2 | 否 |
| S10-13 | `ai/_config.py:233` 类 19 方法 | 改 | 超 12 条 | W2 | 否 |
| S10-14 | `ai/core/_store.py:65,76,84,116,131,150,163` `purge*` 同族 7 个 | 待拍 | 私有辅助是否计入同族（判法缺口 G5） | W2 | 否 |
| S10-15 | `tg/_normalize.py:63-66` 对 `:81-84` `HandlerContext` 两处同 | 待拍 | 两处都不能删，须定共用件或互指 | W2 | 否 |
| S10-16 | `tg/_messages.py:15` 对 `skin/messages/_check.py:18` 「直连」双份 | 待拍 | 跨边界副本可能落台账「保留不并」 | W2＋W4 | 否 |
| S10-17 | `ai/core/_session.py:222-225` 自拆会话键，SDK 已有 `platform_of_key` | 待拍 | 还要拆容器段，不能整只替；是否抽部分须裁 | W2 | 否 |
| S10-18 | `ai/_config.py:236-237` 与 `core/_client.py:96-97` 同值零读 | 待拍 | 台账 §六「删或改读待拍」 | W2 | 否 |
| S10-19 | `ai/core/_store.py:22,48,60` `_write_locks` 只增无删 | 改 | 准则 7，加清空或收冻结 | W2 | 否 |

### 2.11 S11 devtools（9 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S11-01 | `_s1_skeleton.py:90-92` 与 `_s3_docstring.py:125-127` docstring 详情行扫两遍 | 改 | 准则 1，删 `_s1` 重复件 | W4 | 否 |
| S11-02 | `_s5_naming.py:163`、`_s5b_naming_style.py:187`、`_s5c_constants.py:44`、`_s6b_protocol_strings.py:126` 取末段名算法四处 | 改 | 准则 1，收 `_shared` 助手 | W4 | 否 |
| S11-03 | `check_coding_style.py:40` 与 `:44-45` 导入图两路 | 改 | 准则 9，范围同源一份清单 | W4 | 否 |
| S11-04 | `_doc_carriers.py:16` `_SUBREPO_ROOTS` 2 只对 `gates.py:64` 实挂 6 只 | 改 | 准则 4/6，改吃 `_discover_subrepos` | W4 | 否 |
| S11-05 | `gates.py:29` 与 `:106` 本体树集手写两份 | 待拍 | 与子仓发现同源的必要性须裁 | W4 | 否 |
| S11-06 | `_common.py:197,279` `importers_of` 只写不读 | 改 | 准则 3/5，删字段与簿记 | W4 | 否 |
| S11-07 | `_s5_naming.py:160-168` `_is_plugin_entry` 漏模块级别名 | 改 | 准则 9，识别「别名右值指向 `BasePlugin` 子类」 | W4 | 否 |
| S11-08 | `style_waivers.toml:74-78` 与 `_s5_naming.py:107-121` 同机制两制 | 待拍 | 统一处置还是维持须裁 | W4 | 否 |
| S11-09 | `_s7_text.py:63` 插件话术只认 `finshin_bundled_` | 待拍 | 外装插件树是否纳入须裁 | W4 | 否 |

### 2.12 S12 packaging 与旧壳（14 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| S12-01 | 12 份 `pyproject.toml:4` 区间 `>=0.2.0,<0.4.0` 排除现值 | 待拍 | 壳删留未拍（`current-conclusions` 待拍 6），留下才修区间 | W8 | 是 |
| S12-02 | 12 只从顶层取 `BasePlugin`（10 只并取 `MessageRoute`；`dep_probe:5` 与 `ping_a..g:3` 8 只 `__init__.py` 另取 `HandlerContext`，`echo/_echo.py:10` 另取） | 待拍 | 同 W8 处置前置 | W8 | 是 |
| S12-03 | 12 只覆写 `message_routes()`，现契约是 `contract()`（`contracts/_plugin.py:124`） | 待拍 | 同 W8 | W8 | 是 |
| S12-04 | `echo/_echo.py:11-18,37` 取不存在的 `HelpKeys`/`PluginFileName` | 待拍 | 同 W8 | W8 | 是 |
| S12-05 | 12 只无 `src/`，每启动 12 条 `note_rejection` | 待拍 | 同 W8；死目录占生产扫描位无判法落点 | W8 | 否 |
| S12-06 | 12 只无 `package-dir`，gates 跳过而宿主扫 | 待拍 | 同 W8 | W8 | 否 |
| S12-07 | 12 份 `plugin.toml` 零代码读 | 待拍 | 同 W8 | W8 | 否 |
| S12-08 | `gen_release.py:153-174` 与 `system/distributions.py:47-63` 版本约束解析同 | 待拍 | 等价性须核（原样对重排） | W7 | 否 |
| S12-09 | `launch/runtime.py:80-85` 与 `gen_release.py:196-199` wheel 名拆分同 | 改 | 同包同算法，抽一件 | W7 | 否 |
| S12-10 | `net_channel.py:91-119` 与 `launch/update.py:181-224` 多源下载两套 | 待拍 | 进度条是否必须分起须裁 | W7 | 否 |
| S12-11 | `pack_spec.py:36-41,76` 与 `system/links.py:22-25` GitHub 常量同值 | 待拍 | 启动器早期不能引 system（`pack_spec.py:148`），留双须互指 | W7 | 否 |
| S12-12 | `gen_catalog.py:126-133` `_build`/`_build_plugins` 仅用例用 | 改 | 准则 3，删或测试改走 `_build_all` | W7 | 否 |
| S12-13 | `badprobe/__init__.py:7` 引 `utils.logger` | 待拍 | 有意越界夹具，随 W8 处置 | W8 | 否 |
| S12-14 | `gen_release.py:19` 第三处直取 `SDK_DISTRIBUTION` | 待拍 | packaging 是否受准则 10 约束（判法缺口 3） | W7 | 是 |

### 2.13 G 补漏（3 条）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| G-01 | `system/migrations/_runner.py:32-41`、`_0001_old_layout.py:89-147` 等 `frozen` 容器内 dict 被原地改 | 改 | `layering.md:76` 死法，冻结容器当 tuple/不可变 | W4 | 否 |
| G-02 | `skin/qss/_buttons.py:132-135` 恢复钮四边钉死 26px | 改 | `rejected.md:55` 死法（钉住不是复现） | W4 | 否 |
| G-03 | `services/tasks/__init__.py:3-7` 转发门面，而同层 `env_setup` 空门面直连 | 待拍 | 门面该不该转发无判据，两子包两制须裁 | W6 | 否 |

### 2.14 交叉项（附表二/三 5 条，与 S 报告同源不重复计数）

| 编号 | 一句话 | 裁 | 理由一句 | 批次 | SDK |
|---|---|---|---|---|---|
| C93-§四-1 | `.bak` 三处（同 S06-01） | 待拍 | 见 S06-01 | — | 否 |
| C93-§四-2 | 八只 `bind_*` 收口与现形状合并的先后 | 改 | 顺序已裁：先 W1 收口，C93 04-C10/09-RC-01/02 随 W1 重写 | W1 | 是 |
| C93-§四-3 | `platform_rows.py:47` `ComponentBucket` 对 `platform_state.py:38` `VersionState` | 待拍 | 成员语义不同，是否并属产品语义 | W6 | 否 |
| C93-§四-4 | `qss/_guide.py:22-30` 直拼底座会丢 QLabel 透明底 | 待拍 | 补 `_base.DIALOG_LABEL_QSS` 还是留引导侧一段 | W4 | 否 |
| C93-§四-5 | `tg/_media.py:58-65` 对 `tg/_event.py:113-137` 是否抽 `file_id_of` | 待拍 | 一出一入是否同一函数须适配器负责人拍 | W2 | 否 |

### 2.15 复核推翻（码不改，只改卡）11 条

| 编号 | 原报条目 | 裁 | 现码依据（复核） | 卡改动 |
|---|---|---|---|---|
| X-01 | S06-④ 卡 8 把 `plugin_rejections.py:7` 列为准则 7 桶 | 不改 | `take_rejections():20-24` 取后清空，带清空出口，准则 7 合规 | 卡 8 违例预判已删，改记复核合规 |
| X-02 | S07-K3/S05-02 卡 4 把 `_connection.py:15 _connections` 列为桶 | 不改 | `close_all:37-45` 逐键 pop＋`wal_checkpoint(TRUNCATE)`＋close | 卡 4 已删，记复核删除 |
| X-03 | S05-K4/S09-M5 卡 10/12 把 `error_guard` 副本列轮子 | 不改 | 只两份（SDK＋utils），`bot/error_guard.py:95` 是 `guard(...)` 包装；`cleanup-ledger-2026-05:93` 判保留双份 | 卡 10/12 改「保留不并」，真问题只留门面 `guard` 零消费（S09-01） |
| X-04 | S09-M4 卡 12 把 `_digest` 两份列准则 1 | 不改 | 删一处另一处不能工作（SDK `lines_digest` 有 help 消费，宿主另有 file/bytes 口径）；台账 `:93` 保留 | 卡 12 已改「保留不并」 |
| X-05 | S06-⑤/S07-P9 卡 8/7 把 `plugin_roster.py:13-15` 对 `domain/_adapter.py:7,10` 列准则 4 | 不改 | 两组名字与对象都不同（插件入口模块/属性 对 适配器入口组/属性） | 卡 8 已改 P9 不成立；卡 7 无此条 |
| X-06 | S06-① 卡 1 把 `_slot.py:26,29` `_WARM_FAULTS`/`_UTILS_READY` 列准则 7 | 不改 | 一次性故障串表与线程 `Event`，非四类外部来源实例 | 卡 1 已删 |
| X-07 | S05-K1 卡 10 把 `bind_logger:51`/`bind_link_report:139` 与六只显式绑定列「第二条路」 | 不改 | 六只绑定为 access/paths/catalog/network/task_queue/describe，不含 logger/link；两只各一处绑定 | 卡 10 已删，改记导入期副作用判法缺口（准则 8 无落点） |
| X-08 | 卡 10 原列 `lifecycle._registry` 与 `logger._initialized/_setup_lock` 为准则 7 桶 | 不改 | `unregister_lifecycle:42` 有删出口；`_initialized`/锁是标志非外部来源实例 | 卡 10 已删；只留 `hook_sync` 桶键孤儿 S05-02 |
| X-09 | S05-K5 卡 10 把 `config/__init__.py:13,189` 列「混用自用导入」 | 不改 | `:13` 已是 `as _`、`:189` 已是函数体内 `as _` | 卡 10 改记真正偏差 `utils/config/__init__.py:9,12`（S05-08） |
| X-10 | S05-G2 卡 10 把装配缓存 `_PLAN` 视作潜在准则 7 桶 | 不改 | 准则 7 判例只列库连接/插件实例/任务服务/授权仓储，装配结果表不在列 | 判法缺口登记，不列违例 |
| X-11 | 卡 13 原写「不许在实现层放平台机制…已守无实例」 | 不改（卡错） | 码是 S10-01 真实例，卡口径错 | 卡 13 已改为点名 `PhotoIdCache`（码侧转 2.10 S10-01） |

### 2.16 卡改动清单（43 处，按块）

| 块 | 处数 | 关键改动 |
|---|---|---|
| 准则 5 判例 | 1 | `:239`→`:232` |
| 卡 1 bootstrap | 2 | 延迟导入坐标更正（`:52` 是 system.migrations 非 services）；撤 `_WARM_FAULTS`/`_UTILS_READY` |
| 卡 2 bot | 2 | ui 十二只→九只（`_main.py:31-41`）；违例预判补 S08 全套 |
| 卡 3 core | 1 | `contains` `:102-105`→`:103` |
| 卡 4 data | 2 | 新增「不许建已排期撤旧表」；违例预判撤 `_connections`、补群消息/媒体链/`display_name`/`_to_dto` |
| 卡 5 exceptions | 1 | 违例预判改 S07-09/10/11＋判法缺口 G2 |
| 卡 6 services | 2 | utils 引用改三处 `utils.network`；撤 `deps_manifest` 轮子、补 S04-04/08 |
| 卡 7 skin | 3 | 零外部导入→只引 system；qss 12→13；违例预判补 S07 孤儿/轮子 |
| 卡 8 system | 2 | 十八→二十二子模块；违例预判撤 `plugin_rejections`/`plugin_roster`、补 instance_lock/declaration/version/`_0002`/scanner 误报 |
| 卡 9 ui | 3 | 拿什么补 system 消费与 `_GUI_MODULES`；公开面 Ticker 9 消费方/`ensure_app:37`；违例预判 10 信号、撤 `_file_row:10`、超 300 三只更正 |
| 卡 10 utils | 3 | network 十三→十四（＋`RowStatus`）；config 五名复核注；违例预判全重写（S05-01～12） |
| 卡 11 devtools | 3 | 六子仓；门面八名；违例预判 S11-01～09 |
| 卡 12 SDK | 7 | 公开面七只按实分组；admin/catalog/paths/describe/network 标已拍未施工；guard/is_admin 复核；违例预判 S09 全套＋M1～M8 复核 |
| 卡 13 tg | 4 | SDK 引用坐标＋`_log`/`_session`；`PhotoIdCache` 实例；19 只中 15 带 `_`；违例预判 S10-01～19 |
| 卡 14 插件 | 2 | 取件层级更正（入口类走 contracts）；12 只全犯范围更正＋S12-01～07 |
| 卡 15 packaging | 1 | 新增（S12 附一五栏） |
| 前言卡数 | 1 | 十四→十五 |
| 附表二 | 1 | D10 改全范围实跑读数、D11 改 32 只 |
| 附表三 | 1 | P9 撤（不成立） |
| 附表四 | 1 | U1～U12 按 S 报告覆盖状态重写 |

---

## 第三节　施工分窗口排期

### 3.1 排序原则

1. `docs/design/current-conclusions-2026-12-07.md:108` 定的发布序：**SDK 0.4.0 → TG 0.4.x → 本体 dev10**。SDK 公开面与契约字段必须在冻结前改完，否则下游随包与适配器要返工两次。
2. `:112` 定的仓规：**同一仓库同一时间只开一支写窗**。下列窗口默认串行；只有用户另行授权并行、且文件集互不相交时才可并行（见 3.4）。
3. 已排期口径（三张旧会话表、`media_asset`、`file_id`/`fetch_media`/`reply_media`）与消息表同批，`current-conclusions:55,117`；该批受待拍项（AI 私有库、`fetch_media` 入参、缓存时点）阻塞，单列为 W3，不进前序窗口。

### 3.2 窗口表

| 窗 | 名称 | 文件范围（只列写入面） | 收哪些条目 | 前置 | 串行理由 |
|---|---|---|---|---|---|
| W1 | **SDK 冻结窗**（推荐首窗） | `finshin/sdk/src/**`；同批必带：`src/utils/logger/__init__.py`、`src/utils/network/{__init__.py,_link.py,_client.py}`、`src/bot/{_plugin_hosts,_access_host,_catalog_host,_network_host,_paths_host,_task_queue_host,_describe_host}.py`、`src/bot/_managers/_service.py:144`、`src/utils/plugin/_register.py:103`、`src/services/tasks/{_queue,_service}.py`、`src/system/plugin_manifest.py:134,232`、`src/utils/check/_verify.py:185`、`finshin/bundled/grant/src/_commands.py`、`finshin/adapter/tg/src/{entry.py,_credential.py}`、`finshin/bundled/ai/src/services/{_ai_chat.py,_receipt.py}`、`finshin/adapter/tg/src/{_plan.py:18,_media.py:68-101}` 的取件行 | S09-01～09、S09-11～19、S04-03、S05-04、S05-12、S06-08、S08-10、S08-11、C93-§四-2 | 无（首窗） | 所有下游窗消费 SDK 契约；冻结前不先收，后面全要重做 |
| W2 | **适配器与 bundled 插件合规窗** | `finshin/adapter/tg/src/**`（除 `_session.py` 会话部分）、`finshin/bundled/ai/src/**`（除 `core/_session.py`）、`finshin/bundled/help/src/**`、`finshin/bundled/grant/src/**`、`finshin/plugin/demo/src/**` | S10-01、04～13、19、S05-06、S08-03～05、S08-17、S08-19、S09-11～14 的适配器侧 | W1 | 适配器/插件须按冻结后的新契约形状落码，TG 0.4.x 与随包在此一并出 |
| W3 | **消息表同批窗**（受待拍阻塞，暂不排） | `src/data/**`、`src/core/_repository.py`、`src/bot/_managers/_session_carry.py`、`finshin/bundled/ai/src/core/_session.py` | S07-06、07、S08-09、S08-16、S10-02 | W2＋待拍「AI 私有库口径」「`fetch_media` 入参」「缓存何时清」 | 表结构与 AI 私有库归属未拍，落码即返工 |
| W4 | **本体低层清扫窗** | `src/utils/**`（W1 未带部分）、`src/system/**`、`src/skin/**`、`src/exceptions/**`、`src/data/_sqlite/_principal.py`、`devtools/**` | S05-01～03、05、07、08、S06-03～07、11、S07-01～05、08～09、15～19、S11-01～04、06、07、G-01、G-02、C93-§四-4、S10-16 的 skin 侧、S07-20/21 若拍 | W1 | 低层被上层广泛引用，须在 ui/bot 之前定型；devtools 与 skin 同窗文件不相交 |
| W5 | **ui 清扫窗** | `src/ui/**` | S01-01～08、S02-01～16、S03-01～06、08～11、S04-07 的 `_panel.py` 侧、S07-13、S07-06 的读侧不在此 | W4（skin 令牌先落） | ui 依赖 skin 令牌与 system 工具，低层先 |
| W6 | **bot/services/bootstrap 清扫窗** | `src/bot/**`（W1、W3 未带部分）、`src/services/**`、`src/bootstrap/**` | S04-01、02、04～08、S05-09、S08-01、02、06、07、12～15、18、20、S03-07、S05-10/11 的调用面、S06-02/09/12 若拍、C93-§四-3、G-03 | W1＋W4 | 收尾须消费已定型低层 |
| W7 | **packaging 窗** | `packaging/**` | S12-08～12、14 | W1（`SDK_DISTRIBUTION` 落点定后） | 发布工具与本体写入面不相交，但读 SDK 面 |
| W8 | **旧壳处置窗**（受待拍阻塞，暂不排） | `finshin/plugin/**`（除 `demo/`） | S12-01～07、13、X-11 的壳侧 | 待拍「删 9 只还是留」（`current-conclusions` 待拍 6）＋W1 | 删留未拍，先动即白做；若删，建议按 S12 附二 C 案 |

### 3.3 推荐的首支施工窗

**W1 SDK 冻结窗。** 范围＝`finshin/sdk/src/**` 全部，加同批必带的宿主落点与消费方（见 3.2 W1 行所列 19 个文件/位置）。理由：它是全部下游窗的前置；`current-conclusions` 已拍但未施工的 SDK 面收窄（`is_admin`/`owner_id`、八只 `bind_*`、`BasePlugin` ABC、`assemble`/`CredentialSpec`、`NetworkClient`→`BaseClient`）全在这一窗一次落完，冻结后 TG 0.4.x 与本体 dev10 才不会再被契约变更打到。

W1 开工前须先定两件形状（设计窗出稿，不属本 D 裁）：
1. 八只 `bind_*` 收成「单入口」的具体签名（`S09-15`）。
2. `assemble(view, platform, media_dir)` 里 `view` 的具体类型（`current-conclusions:120` 列为真待拍）。

### 3.4 可否并行

- 按仓规默认串行。若用户另行授权并行，文件集诊断：W4（utils/system/skin/exceptions/devtools）、W5（ui）、W6（bot/services/bootstrap）、W7（packaging）**互不相交**，W1 完成后可并行；W2 与 W3 都含 `finshin/bundled/ai/src/**`（`core/_session.py` 属 W3），须串行；W8 独占 `finshin/plugin/**`，与上面各窗不相交。
- 不论是否并行，W1 必须先完成并跑闸门（五项：ruff/pyright/imports/style/pytest），再开下游。

---

## 第四节　待拍汇总（75 条）

只列坐标与争议点，不替用户定。

### 4.1 SDK 面（W1 前必拍）

| 条目 | 坐标 | 争议点 |
|---|---|---|
| S09-01 `guard` | `finshin/sdk/src/__init__.py:40`、`_error_guard.py:29` | 撤面（零生产消费）对 `docs/development-plugin.md:80`（「异常兜底…直接从 `finshin_sdk` 取」）的公开承诺；`cleanup-ledger:93` 又写保留双份实现 |
| S09-10 `SDK_DISTRIBUTION` | `__init__.py:96`、`plugin_manifest.py:19`、`distributions.py:11` | 走 `distributions` 单一转发，还是全仓改直取 `finshin_sdk` |
| S09-20 `MomentEvent.moment` | `contracts/_plugin.py:36` | 仓内零读，但第三方按时机回调可能靠它区分；留还是删 |
| S09-21 `GrantRepository` 三形状（含 S08-11） | `contracts/_access.py:11`、`core/_repository.py:69`、`bot/_access_host.py:27` | 并成 ABC、Protocol 还是鸭式包装 |
| S09-22 `MediaEntryDTO.message_id` | `dto/_content.py:38` | 对外 DTO 便利字段；随 `file_id` 同批删还是留 |
| S09-23 `InboundEventDTO.created_at` | `dto/_interaction.py:63`、`tg/_event.py:180`（与 S10-03 同一字段） | 同 S09-22 |
| S09-24 `MessageRefDTO.dotted`/`MessageKey` | `dto/_identity.py:44`、`domain/ids.py:11` | 只用例读；第三方便利属性留不留 |
| S09-25 `PluginError` | `exceptions/_contracts.py:26` | 是否留作第三方插件异常基类 |

### 4.2 数据与消息表批（W3 前必拍）

| 条目 | 坐标 | 争议点 |
|---|---|---|
| S06-01 `.bak` 三处（含 C93-§四-1） | `migrations/_runner.py:28`、`_0001_old_layout.py:35`、`_0002_ai_layout.py:53` | 合并硬线对「迁移快照不跨脚本抽取」台账（C-93 §四 1 已张） |
| S06-09 `contains`/`GrantRepository` | `core/_repository.py:69,103`、`contracts/_access.py:11,45-47` | 同名同义两包，并哪边 |
| S07-06/07 三表＋`media_asset` | `data/_schema.py:22-38,40-51,66-79` | 已拍 0.4.0 前撤；「先搬进 AI 库再删」的搬法与时点 |
| S08-09/S08-16 会话库两写 | `bot/_managers/_session_carry.py:10,19-29,47`、`ai/core/_session.py:18-38,188-208` | bot 直写 AI 私有库，还是收进宿主/AI 单点；随「插件私有库」口径 |
| S10-02 入站 `file_id` | `tg/_event.py:118-133`、`finshin/sdk/src/dto/_content.py:38` | 与消息表同批删；`file_id` 私有列随表落库的具体列形状 |

（AI 私有库三案「启动自迁／包内目录宿主扫／`ensure_data` 宿主调用」见 `current-conclusions:114` 待拍 3，本批开工前须拍。）

### 4.3 ui（W5 前必拍）

| 条目 | 坐标 | 争议点 |
|---|---|---|
| S01-05 三份状态 | `_settings/__init__.py:103-105`、`_chrome.py:83-85` | 谁持有、读写态边界 |
| S02-02 取命令三处 | `_conflict.py:96,113`、`_search.py:49` 对 `utils/plugin/_manifest.py:44` | 隔 `guide-pre-profile-safe` 是否留双 |
| S02-06 暂养线程 | `_platform.py:46`、`_versions_dialog.py:39` 对 `_windows/_controllers/_threads.py:11` | 与 D01/D02/D03 同族；宿主落点 |
| S02-07/S02-08 pin 判定与置灰 | `_startup.py:32`、`_panel.py:70`、`_picker.py:102,150` | 返回形状、覆盖范围 |
| S02-12 手写成员表 | `_platform.py:38`、`_platform_text.py:20` | 文案归发布方还是消费方 |
| S02-13 弹窗两实现 | `_popup.py:16` 对 `_dialogs/_notice.py:132` | 留双须在对侧写理由 |
| S02-16 Qt 角色三份 | `_search.py:27`、`_panel.py:60`、`_picker.py:30` | 收一处还是按列表归属 |
| S03-01、S03-02 文件复核类 | `_windows/_file_reviews.py:19-34` 对 `bot/_managers/_initialization.py:38-57` | P5 归 SDK/ui/bot |
| S03-05、S03-06 `object` 载荷 | `_bridge/_mediator.py:19-63` 等 | Qt 是否逼 `object`；能定类型则改 |
| S03-07 bootstrap 绕门面 | `bootstrap/_slot.py:23` | 预热例外还是违规 |
| S03-08 `config_sources_verified` | `_bridge/_mediator.py:23` | 补 `.emit` 发端还是删读方 |
| S03-10 `disconnect(tag)` | `_bridge/_signal.py:17,29,35-40` | 测试钩子留不留 |
| S03-11 `btn_` 三处 | `_controllers/_base.py:43`、`_main_window.py:129,166` | 按钮键单源落点 |
| S04-07 目录指纹两写 | `_guide/_panel.py:274-276`、`services/env_setup/deps_startup.py:73` | 状态写入收一条路 |
| S07-13 `TOOLBAR_BUTTONS` | `messages/_misc.py:65-73` | 布局数据上移 UI |
| C93-§四-4 引导底座透明 | `qss/_guide.py:22-30` 对 `qss/_base.py:16-25` | 补对侧还是留引导侧 |

### 4.4 utils/system/services/bot（W4、W6 前必拍）

| 条目 | 坐标 | 争议点 |
|---|---|---|
| S05-09 收尾两路 | `bot/_service.py:76,137`、`:154,157-158`、`bot/_main.py:270` | lifecycle 工具去留（`current-conclusions:114` 待拍 4） |
| S05-10 门面 17 def | `utils/config/__init__.py:83-215` | 拆成子模块还是留门面编排 |
| S05-11 五名公开导出 | `utils/config/__init__.py:68,134,139,150,158` | 收回私有、留子模块直连 |
| S06-02 `SDK_DISTRIBUTION` | 同 S09-10 | — |
| S06-10 `mount_package` | `system/module_mount.py:9` | 加不加 `_`（P12） |
| S06-12 启动崩溃兜底 | `bootstrap/_slot.py:231-247`、`system/startup_guard.py:13-24` | 两相位是否合 |
| S07-10 族基类公开 | `exceptions/_gui.py:11`、`_plugins.py:10` | P13 |
| S07-11 `__str__` 人话 | `exceptions/_adapter.py:21-22` | 删 `__str__` 还是归 describe |
| S07-12 三按钮常量 | `messages/_misc.py:48-49` | 内联进表还是留常量 |
| S07-14 21 单例 | `skin/theme/__init__.py:46-70` | 收命名空间类的取舍 |
| S07-20 平台显示名 | `messages/_picker.py:55` | 归适配器声明还是 skin |
| S07-21 `split(".",2)` | `_sqlite/_task.py:131`、`_sqlite/_media.py:83` | 由 SDK 提供回拆 |
| S08-01 `_bot_task` | `bot/_main.py:74,109-111` | 防回收理由 |
| S08-06 `_grant_repo` | `bot/_access_host.py:12,20-24` | P6 形状 |
| S08-10 `bind_plugin_hosts` 两次 | `bot/_main.py:98`、`_adapter_host/_assembly.py:22` | 随 S09-15 收口定 |
| S08-11 第三形状 | 见 S09-21 | — |
| S08-12 `parts_for` | `bot/_adapter_host/_parts.py:26-47` | 轻量入口件冻结否 |
| S08-13 两懒代理 | `bot/_task_queue_host.py:10-34`、`bot/_access_host.py:27-49` | 收一处、注明绑定时机 |
| S08-14 八薄转发 | `bot/_managers/_manager.py:103-150` | 签名差异必要性 |
| S08-17 声明不处理 | `finshin/plugin/demo/src/declaration.py:16-23`、`plugin.py:144-155` | 样板留白是否故意 |
| S08-18 四单函数模块 | `bot/_catalog_host.py:9` 等四只 | 宿主胶水例外 |
| S08-20 `adapter.close` 收尾 | `bot/_service.py:137-142,154,157-158` | P7；`dispatch_start` 抛错残留 |
| S04-08 兼容判定两条 | `env_setup/platform_apply.py:85-109`、`platform_state.py:92-111` | 二选一或合并前置 |
| C93-§四-3 两套三态 | `platform_rows.py:47`、`platform_state.py:38` | 是否同义 |
| G-03 tasks 门面转发 | `services/tasks/__init__.py:3-7` | 门面转发口径（与 `env_setup` 两制） |

### 4.5 devtools（W4 前必拍）

| 条目 | 坐标 | 争议点 |
|---|---|---|
| S11-05 两树集 | `gates.py:29`、`:106` | 与子仓发现同源的必要性 |
| S11-08 同机制两制 | `style_waivers.toml:74-78`、`_s5_naming.py:107-121` | 统一处置还是维持 |
| S11-09 插件话术前缀 | `_s7_text.py:63` | 外装插件树是否纳入 |

### 4.6 packaging 与旧壳（W7、W8 前必拍）

| 条目 | 坐标 | 争议点 |
|---|---|---|
| S12-01、S12-02、S12-03、S12-04、S12-05、S12-06、S12-07、S12-13 旧壳处置 | `finshin/plugin/<12 只>/**` | 删 12 只（S12 附二 C）还是修好留（A）或搬 bundled（B） |
| S12-08 版本约束两处 | `gen_release.py:153-174`、`system/distributions.py:47-63` | 原样对重排是否等价 |
| S12-10 双下载 | `net_channel.py:91-119`、`launch/update.py:181-224` | 进度条是否必须分起 |
| S12-11 GitHub 常量 | `pack_spec.py:36-41,76`、`system/links.py:22-25` | 启动器早期不能引 system，留双须互指 |
| S12-14 第三取件点 | `gen_release.py:19` | packaging 是否受准则 10 约束（判法缺口 3） |

### 4.7 适配器与 ai（W2 前必拍）

| 条目 | 坐标 | 争议点 |
|---|---|---|
| S10-03 `created_at`（与 S09-23 同一字段） | `dto/_interaction.py:63`、`tg/_event.py:180` | 同 S09-22 |
| S10-14 `purge*` 7 | `ai/core/_store.py:65…163` | 私有辅助计入同族否（判法缺口 G5） |
| S10-15 `HandlerContext` 两处 | `tg/_normalize.py:63-66,81-84` | 抽件还是互指 |
| S10-16 「直连」双份 | `tg/_messages.py:15`、`skin/messages/_check.py:18` | 是否落台账「保留不并」 |
| S10-17 自拆会话键 | `ai/core/_session.py:222-225` | 抽部分还是留 |
| S10-18 同值两处 | `ai/_config.py:236-237`、`core/_client.py:96-97` | 台账 §六「删或改读」 |
| C93-§四-5 `file_id_of` | `tg/_media.py:58-65`、`tg/_event.py:113-137` | 一出一入是否同一函数 |

### 4.8 判法缺口（无判据，需先补判据再判）

| 缺口 | 实例 | 缺什么 |
|---|---|---|
| 门面顶层函数数 | `utils/config/__init__.py:83-215` | 细则 13 按词根分族不触发；门面堆定义无独立判据 |
| 装配缓存是否桶 | `utils/config/_sources.py:90,124-127` `_PLAN` | 准则 7 判例只列四类外部来源实例 |
| 导入期副作用 | `utils/logger/__init__.py:28,51`、`network/_link.py:139` | 准则 8 不覆盖导入即改标准库/绑定 |
| 同一来源常量散放 | `network/_github.py:15,18,19` | 准则 7 只讲实例不讲常量 |
| 返回值零消费 | `tasks/_service.py:136-148`、`_queue.py:50-56` | 准则 3/5 只管字段与导出 |
| 同状态双写 | `_guide/_panel.py:274-276`、`deps_startup.py:73` | 准则 4 不含同一状态写入 |
| 系统第三方依赖 | `system/versions.py:6-7` | 无 `system-zero-deps` 契约 |
| 冻结容器原地改 | `system/migrations/_runner.py:32-41`（已按 G-01 判改） | `frozen` 只锁顶层字段无判据 |
| 同实现同路径重复执行 | `plugin_manifest._manifest_stream:98` 经两入口各调 | 准则 1/4 都不中 |
| 同族函数含私有辅助 | `ai/core/_store.py:65…` | 同族计数口径 |
| 对外 DTO 仓外消费 | `contracts/_manifest.py:20` 等六处 | 「承诺面向仓外」无举证规则 |
| packaging 受不受十条准则 | `packaging/**` | 非 root_packages 非子仓 |
| 版本钉死值 vs 自报值 | `pack_spec.py:230-246`、`finshin/sdk/pyproject.toml:7` | 不一致算哪类 |
| 旧壳夹具住处 | `finshin/plugin/**` | 生产扫描树里的夹具目录无归属 |
| 轻量外部件冻结 | `bot/_adapter_host/_parts.py:26-47` | 准则 7 未含数据类入口件 |

---

## 第五节　与已定口径的冲突

### 5.1 已拍未施工（口径已定，现码未落，W1/W2/W3 落码时照口径）

| 口径 | 出处 | 现码现状 | 本裁去向 |
|---|---|---|---|
| `is_admin`/`owner_id` 转内部 | `current-conclusions:19` | `finshin/sdk/src/__init__.py:16,18` 仍公开 | W1，S09-02/03 |
| `add_admin`/`remove_admin`/`list_admins` 不留 SDK 公开面 | `:19` | `__init__.py:14,17,19` 仍公开，grant 在用 | W1＋W2，S09-16 |
| 八只 `bind_*` 撤、收单入口 | `:28`、`:139` | `__init__.py:15…78` 逐只公开并分别绑定 | W1＋W6，S09-15 |
| 撤 `host_paths`/`HostPaths` | `:28`、`:139` | `__init__.py:60-62` 仍在，help 在用 | W1＋W2 |
| `plugin_catalog`/`describe_error` 收回宿主 | `:28`、`:139` | `__init__.py:27-28,36-37` 仍公开，help/ai 在用 | W1＋W2 |
| `BasePlugin` 改 ABC | `:139` | `contracts/_plugin.py:112` 普通类 | W1，S09-11 |
| `assemble(view, platform, media_dir)` | `:64-65`、`:139` | `contracts/_assembly.py:16-30,33-46` 裸参 `assemble(str, 可选 str, PlatformCode)`；视图类型仍待拍（`:120`） | W1＋W2，S09-12/S10-06；视图形状须先设计 |
| `CredentialSpec` section＋fields | `current-conclusions:66` | `contracts/_assembly.py:16-30` 单 item | W1＋W2，S09-13/S10-07 |
| `NetworkClient`→`BaseClient(ABC)` | `:28`、`:139` | `contracts/_network.py:14` Protocol 在，宿主 `BaseClient` 是普通类 | W1＋W4，S09-17 |
| `StepFlow` 卡表→实例属性、删 name | `:57` | `_steps.py:16,26,37-50` 模块级 `_CARDS` | W1，S09-14 |
| 四个重复/死字段全删或并 | `:58` | `TaskItem.sequence`、`PluginManifestDTO.version` 仍写 | W1＋W4/W6，S09-06/07 |
| 0.4.0 前撤三张旧会话表 | `current-conclusions:55` | `data/_schema.py:22-51` 仍建 | W3，S07-06/07 |
| `media_asset` 随消息表撤 | `current-conclusions:117` | `_schema.py:66-79`＋`_sqlite/_media.py` 全在 | W3，S07-07 |
| 入站 `file_id` 与消息表同批删 | `current-conclusions:54`、`:117` | `tg/_event.py:118-133` 仍写 | W3，S10-02 |
| `fail_dead` 撤、`pending_items` 只取短名 | `:81` | `ai/services/_receipt.py:55,81` 仍全表＋`fail_dead` | W2，S10-08 |
| 串行键 `f"{principal_key}.{kind}"` 只填 principal | `:77` | `ai/services/_ai_chat.py:26-32` 填两键 | W2，S10-09 |
| 模型输出清洗 html.parser＋表格列表＋flanking | `current-conclusions:60` | `ai/_markdown.py:1-54` 纯正则 | W2，S10-10 |
| `file_id` 作适配器私有列随表落库，不留进程内存 | `current-conclusions:54` | `tg/_media.py:68-101` `PhotoIdCache` 进程 dict | W2，S10-01 |

### 5.2 新推翻（卡或旧口径被现码复核推翻，已在本窗改卡）

| 被推翻的说法 | 出处 | 现码实况 | 处置 |
|---|---|---|---|
| 卡 13「平台机制已守，无实例」 | 本轮前的卡 13 | `PhotoIdCache` 是实例 | 卡 13 改点名；码侧进 W2（S10-01） |
| 卡 7「skin 实测零外部导入」 | 本轮前的卡 7 | `theme/_global.py:9` 引 `system.profile_env` | 卡 7 改「只引 system 一处」；码不改 |
| 卡 10「`error_guard` 第三份边界副本」 | 本轮前的卡 10 | 只两份，第三处是 `guard()` 包装，台账判保留 | 卡 10 撤轮子，改记门面 `guard` 零消费（S09-01） |
| 卡 12「`_digest` 准则 1 轮子」 | 本轮前的卡 12 | 删一处另一处不能工作，台账保留 | 卡 12 撤 |
| 卡 4「`_connections` 准则 7 桶」 | 本轮前的卡 4 | `close_all:37-45` 显式清空，合规 | 卡 4 撤（X-02） |
| 卡 8「`plugin_rejections` 准则 7 桶」 | 本轮前的卡 8 | `take_rejections:20-24` 取后清空 | 卡 8 撤（X-01） |
| 卡 8/附表三 P9「入口属性名同源」 | 卡 8、附表三 | 两组名字对象不同 | P9 撤（X-05） |
| 卡 1「`_WARM_FAULTS`/`_UTILS_READY` 准则 7」 | 本轮前的卡 1 | 非四类外部来源实例 | 卡 1 撤（X-06） |
| 卡 12「公开面把八 `bind_*`/三 admin 判公开」 | 本轮前的卡 12 | 与 `current-conclusions:19,28,139` 直接相冲 | 卡 12 标「现码公开，已拍撤面未施工」（M7） |

### 5.3 未解的口径对撞（不进施工，先拍）

- **`docs/development-plugin.md` 承诺 vs 已定口径**：`:15,72,80` 把 `owner_id`、名单四函数、原子写/指纹写成插件从 SDK 取的公开件；`current-conclusions:19` 与卡 12 判转内部或撤面。发布文档算不算准则 2 的「按承诺依赖」无仲裁规则（S09 缺口 3）。
- **台账「保留不并」vs 准则 1**：`cleanup-ledger-2026-05:93`（原子写、摘要、异常兜底、`_text_of`、`guard`、`describe_error`）与准则 1 的可删判据相撞；本裁按台账优先（X-03、X-04），但原子写「收宿主一份」（`current-conclusions` 侧）与「SDK 必留」仍对撞（附表二 D1）。
- **`.bak` 三处**：合并硬线（S06-01）对「迁移快照不抽取」台账（C-93 §四 1），已挂待拍。
- **八只 bind 收口 vs 现形状合并**：顺序已裁为先 W1，但「单入口」的具体签名未定，须设计窗先出稿（C-93 §四 2 的下半）。

---

## 自证

- 本窗只新建本文件；计划件 `package-cards-2026-12-08.md` 的修订属任务一（同一窗内先做），除此之外未改任何 `.py`、配置、`.importlinter`、`pyproject.toml` 与别块报告。
- 逐条基数 175 ＋ G 3 ＋ C-93 新增 3 ＝ 181；另复核推翻 11 行单列；卡改动 43 处按块列（2.16）。
- 裁定：**改 103 / 待拍 78 / 不改 0 独立项**；报错的 11 条全部落在 2.15 复核推翻（撤报 10＋卡错 1）。78 条待拍已逐条落进第四节 4.1～4.8，无漏项。
- 建议首窗：**W1 SDK 冻结窗**，文件范围 `finshin/sdk/src/**` 加 3.2 所列同批落点（`src/bot/{_plugin_hosts,_access_host,_catalog_host,_network_host,_paths_host,_task_queue_host,_describe_host}.py`、`src/utils/{logger/__init__.py,network/__init__.py,network/_link.py,network/_client.py,plugin/_register.py:103}`、`src/bot/_managers/_service.py:144`、`src/services/tasks/{_queue.py,_service.py}`、`src/system/plugin_manifest.py:134,232`、`src/utils/check/_verify.py:185`、`finshin/bundled/grant/src/_commands.py:12-22`、`finshin/adapter/tg/src/{entry.py,_credential.py}`、`finshin/bundled/ai/src/services/{_ai_chat.py,_receipt.py}`、`finshin/adapter/tg/src/{_plan.py:18,_media.py:68-101}`）。
- 机器读数引用：闸门全范围 硬性 0 / 待核 18 / 豁免 21（9 个目标）；超 250 行 32 只、其中 >300 九只（本窗 `wc -l` 复核：`packaging/launch/runtime.py` 401、`packaging/build.py` 358、`src/system/migrations/_0002_ai_layout.py` 339、`finshin/bundled/ai/src/_config.py` 334、`src/ui/_dialogs/_settings/__init__.py` 318、`src/ui/_guide/_form.py` 308、`src/ui/_dialogs/_settings/_chrome.py` 308、`src/ui/_guide/_panel.py` 304、`packaging/gen_release.py` 303）。
- 本窗对坐标做了两轮脚本核：第二节完整路径 296 处行号全部在文件行数内；短名坐标按块包根补齐后 0 处越界；表结构逐行同列数。
