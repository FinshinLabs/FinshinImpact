状态：待施工

# S10 tg 与 ai 包扫描报告（2026-12-08）

## 一、范围与基数

- 范围一：`finshin/adapter/tg/src`，19 个 `.py`，合计 1,988 行；根 17 只、`features/` 2 只。
- 范围二：`finshin/bundled/ai/src`，20 个 `.py`，合计 2,462 行；根 11 只、`core/` 4 只、`services/` 5 只。
- 合计 39 只 4,450 行。
- 排除：两侧 `tests/`、`build/lib`、`__pycache__`；发布与打包副本不计入。`finshin/plugin/` 旧壳归 S08/S12，本块不核。
- 39 只全部读过（短文件全读；超 250 行按前言读广度读前 80 行、末 40 行与全部签名）。
- 跨包只读对照：`finshin/sdk/src/contracts/_assembly.py`、`_task.py`、`finshin/sdk/src/_link.py`、`_log.py`、`_describe.py`、`finshin/sdk/src/dto/_content.py`、`_interaction.py`、`_session.py`、`finshin/sdk/src/domain/_platform.py`、`_container.py`；宿主 `src/bot/_adapter_host/_parts.py`、`src/services/adapter_credential.py`、`src/skin/messages/_check.py`、`src/exceptions/_describe.py`、`src/utils/network/_link.py`、`src/utils/middleware.py`、`src/data/_sqlite/_media.py`、`src/bot/_task_queue_host.py`。
- 定稿卡与口径：卡 13、卡 14、十条横切判据、附表一至四；`docs/design/adapter-design.md` §十四；`docs/design/current-conclusions-2026-12-07.md`；`docs/design/cleanup-ledger-2026-12-05.md` §三、§六。
- 附表一 C2（`src/services/adapter_credential.py:25` 第二条导入路）归 S06，本块不重复报。
- 机器读数（`.venv/Scripts/python.exe devtools/check_coding_style.py finshin/adapter/tg/src finshin/bundled/ai/src`）：
  - tg：合计 0 条（硬性 0，待核 0），扫描 1 个目标，已豁免 1 条（`entry.parts`，`devtools/style_waivers.toml:20-24`）。
  - ai：合计 4 条（硬性 0，待核 4）：`_config.py:233` AIConfig 方法 19 个、`_config.py:334` 单文件 334 行、`core/_store.py:65` purge 族 7 个、`plugin.py:106` 无消费者。
  - `plugin.py:106` 属准则 9 已知误报（卡 14 判例），不计入违例。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S10-01 | 形状 | `finshin/adapter/tg/src/_media.py:68-101`（实例化 `_interaction.py:46`） | `PhotoIdCache` 把 TG 远端 `file_id` 按 `(local_path, mtime_ns, size)` 存进进程级 dict，上限 64 条、重启即空；这正是卡 13 声称「已守、无实例」的平台独有机制，也落在 §十四 明定该住 `features/` 的一类 | 对卡 13「不许做什么」第二条；对 `docs/design/adapter-design.md` §十四「按远端 id 复用已传文件是 TG 专属…住 features」；对已定口径 `current-conclusions §一`「`file_id` 作适配器私有列随表落库、不留进程内存过渡；缓存名只用内容摘要」 | 硬 |
| S10-02 | 孤儿 | `finshin/adapter/tg/src/_event.py:118-133`（字段定义 `finshin/sdk/src/dto/_content.py:34`） | 每条入站媒体都填 `MediaEntryDTO.file_id`，全仓生产代码零读方；TG 只在 `_media.py:65,201` 读自己外发回执里的 `file_id`，与入站字段无关 | 准则 3／5（半孤儿：只有写方，连写方与取值分支一并处理） | 硬 |
| S10-03 | 孤儿 | `finshin/adapter/tg/src/_event.py:180`（字段定义 `finshin/sdk/src/dto/_interaction.py:63`） | 每条归一事件都写 `created_at=message.date.timestamp()`，全仓生产代码无 `event.created_at`／`inbound.created_at` 读方 | 准则 3／5 | 硬 |
| S10-04 | 轮子 | `finshin/adapter/tg/src/features/album.py:36-46` 对 `:49-59`，复制点 `:114-119` | `AlbumBatch` 与 `_Pending` 四字段逐个相同（`items`／`handler`／`event`／`data`），`_flush` 再把 `_Pending` 四字段逐项抄进 `AlbumBatch` | 准则 1（删 `_Pending` 后另一处照原样工作） | 硬 |
| S10-05 | 孤儿 | `finshin/bundled/ai/src/_bot_messages.py:16-21` | AI 自己的 `BotMessage` 七名里六名（`CMD_NOT_FOUND`／`CMD_FORMAT_ERROR`／`CMD_USAGE_FLAGS`／`CMD_USAGE_ARGS`／`CMD_USAGE_HINT`／`CMD_FLAG_HELP_DESC`）在本插件零消费，只有 `CMD_NO_PERMISSION` 在 `_commands.py:53,68` 用；这六名的生产读方都落在 help 自己的同名副本 | 准则 3／5 | 硬 |
| S10-06 | 形状 | `finshin/adapter/tg/src/entry.py:20-25`（契约 `finshin/sdk/src/contracts/_assembly.py:44`） | `_assemble(token: str, proxy: str\|None, platform)` 仍是裸参三参；已定口径要求 `assemble(view, platform, media_dir)`，零新增视图类型直接复用 `SourceConfig` | 对卡 13「该做什么 交出…装配」；对 `current-conclusions §一`「适配器装配形状」三条 | 硬 |
| S10-07 | 形状 | `finshin/adapter/tg/src/_credential.py:26-32`（契约 `finshin/sdk/src/contracts/_assembly.py:16-31`） | `CredentialSpec` 仍是单 `item=ConfigRef(...)` 加单串回调 `instance_code(token, platform)` | 对卡 13「该做什么 交出…凭证声明」；对 `current-conclusions §一`「凭证一组具名格子：`section`＋`fields`，`instance_code` 收键值表」 | 硬 |
| S10-08 | 形状 | `finshin/bundled/ai/src/services/_receipt.py:55,81`（契约 `finshin/sdk/src/contracts/_task.py:47,51`） | 补说停机欠账仍取全表 `pending_items()`（无短名）并在收尾调 `fail_dead()` | 对 `current-conclusions §一` 排队与断电「`fail_dead` 撤；`pending_items(短名)` 只取本趟刷掉未交代的」；对附表二 D5 | 硬 |
| S10-09 | 形状 | `finshin/bundled/ai/src/services/_ai_chat.py:26-32`（契约 `finshin/sdk/src/contracts/_task.py:22-23`） | 入队同时填 `container_key` 与 `principal_key`，串行键没有按已定口径用 `f"{principal_key}.{kind}"` 并只填 `principal_key` | 对 `current-conclusions §一`「串行键不加字段」 | 硬 |
| S10-10 | 形状 | `finshin/bundled/ai/src/_markdown.py:1-54` | 清洗仍是纯正则：无 `html.parser`、无表格/列表，斜体用 `_ITALIC_RE` 而非 CommonMark flanking 加栈，且 `_HEADING_RE`／`_FENCE_RE` 先剥行首空格与 `#`／`=` 整行 | 对 `current-conclusions §一`「模型输出清洗：HTML 用 `html.parser`、Markdown 补表格列表、强调斜体抄 CommonMark flanking 加栈、不先剥空格」 | 硬 |
| S10-11 | 多路 | `finshin/bundled/ai/src/_config.py:301-309`、`core/_store.py:76-82` 对 `core/_store.py:131-147`、`_utils.py:74-80`（入口 `_worker.py:121`、`_commands.py:36`） | 「发模型正文是否变过」有两套判定：人设订阅路用内存 `_prompt_version`（未记过即判变），问答与历史两路用库内首行内容比对 `matches_prompt`；同一 `_purge_history` 被三处入口经两套判定触发 | 准则 4（同一形状一种判定、一条路） | 硬 |
| S10-12 | 形状 | `finshin/bundled/ai/src/_config.py:1-334` | 单文件 334 行，过 300 硬线（扫描器 `:334` 已报待核） | 细则 §2 拆分（单文件超 300 行） | 硬 |
| S10-13 | 形状 | `finshin/bundled/ai/src/_config.py:233`（类体至文件尾） | `AIConfig` 单类 19 个方法/属性，超 12 条（扫描器 `:233` 已报） | 细则 §2 拆分（单类方法超 12 个） | 硬 |
| S10-14 | 形状 | `finshin/bundled/ai/src/core/_store.py:65,76,84,116,131,150,163` | `purge*` 同族顶层 7 个（含两只私有辅助 `_purge_history`／`_purge_records`），超 6 条；私有辅助是否计入同族需人判 | 细则 §2 拆分（同族顶层函数 5～6 个） | 待核 |
| S10-15 | 轮子 | `finshin/adapter/tg/src/_normalize.py:63-66` 对 `:81-84` | `HandlerContext(event=..., interaction=self._interaction)` 两处各写一遍，单条流与相册流共用同一形状却无共用件；两处都不能删，也都没点名对方 | 准则 1（同形状两处，须抽一件或互相点名说明为何隔开） | 待核 |
| S10-16 | 轮子 | `finshin/adapter/tg/src/_messages.py:15` 对 `src/skin/messages/_check.py:18` | “直连”同一字面量在适配器与本体检查文案表各一份，两边均未点名对方；属跨包边界副本，可能落入台账 §三「保留不并」 | 准则 1（隔边界双份须互相点名并说明为何隔开） | 待核 |
| S10-17 | 轮子 | `finshin/bundled/ai/src/core/_session.py:222-225` 对 `finshin/sdk/src/domain/_platform.py:31` | AI 自拆会话键取平台段（`PlatformCode(platform)` 手拼），SDK 已有 `platform_of_key`；因还要拆容器段不能整只替换 | 准则 1（同算法两处） | 待核 |
| S10-18 | 孤儿 | `finshin/bundled/ai/src/_config.py:236-237`（同值定义 `core/_client.py:96-97`） | `AIConfig.temperature`／`request_path` 与 `AIClient` 同值且本类零读方；台账 §六 列为「删或改读待拍」 | 准则 3／5；处置按台账 §六待拍，不替它定 | 待核 |
| S10-19 | 形状 | `finshin/bundled/ai/src/core/_store.py:22`（写入点 `:48,60`） | `_write_locks` 是模块级 `defaultdict(asyncio.Lock)`，只按会话键新增、全仓无删除出口，键也不含事件循环 | 准则 7（模块级只增不清的桶） | 待核 |

## 三、卡与现码不符

- **K1** 卡 13 拿什么写 SDK 实测引用坐标：`_event.py:15-21`、`_plan.py:9-20`、`entry.py:7-12`。现码分别是 `_event.py:16-24`（`:18-24` 的 `from finshin_sdk.dto` 续到第 24 行）、`_plan.py:10-24`（`:10-19` 契约块、`:20-23` 配置块、`:24` 平台码）、`entry.py:6-12`。
- **K2** 卡 13 违例预判写 `_probe.py:8-10`、`_session.py:9-10` 且称两文件「各引一次」。现码 `_probe.py:14-15`（`import aiohttp_socks`、`from aiohttp import ClientOSError`）与 `_session.py:10-11`（`import aiohttp`、`import aiohttp_socks`）；`_probe.py:117,120` 还按异常类用到 `aiohttp_socks.ProxyTimeoutError`／`ProxyError`／`ProxyConnectionError`，不止导入行。
- **K3** 卡 13 公开面写「其余十八只模块全部 `_` 前缀」。现码 19 只里 `entry.py` 是公开入口、`features/album.py` 与 `features/__init__.py` 无下划线前缀，只有其余 15 只带 `_`。
- **K4** 卡 13 违例预判把 `_session.py:16` 的 `link_down`／`link_up` 与 `_log.py:6` 的 `LogLevel`／`log` 判为准则 10 多出口。现码 SDK 这两个门面是唯一取路；宿主侧 `src/utils/network/_link.py:139` 的 `bind_link_report` 与 `src/utils/logger/__init__.py:51` 的 `bind_logger` 是注入实现的落点，不是第二个取名字的出口。
- **K5** 卡 13「不许做什么」第二条写「不许在平台实现层放平台独有机制…已守，无实例」。现码 `_media.py:68-101` 的 `PhotoIdCache` 就是实例，`_interaction.py:46` 直接实例化（见 S10-01）。
- **K6** 卡 13 拿什么只列四只模块实测引 `finshin_sdk`（`_adapter.py`、`_event.py`、`_plan.py`、`entry.py`）。现码 `_log.py:6` 取 `LogLevel`／`log`、`_session.py:16` 取 `link_down`／`link_up`，都不在这四只之列；另有 `_credential.py`、`_interaction.py`、`_errors.py` 经子门面取，未逐行核（见第五节）。

## 四、判法缺口

- **G1** 251–300 行的「接近拆分线」没有判据落点。前言 §六 只允许记进第五节；`_probe.py` 283、`_plan.py` 282 落此区间，按 300 线不算违例，但也无「该不该拆」的判定口。
- **G2** 同一适配器包内两个模块各直引同一第三方库（`_session.py:10-11`、`_probe.py:14-15`）不在准则 4「导入某个入口」的语义内；它管入口导入路径，不管同包内多个模块各引一次第三方库。
- **G3** 进程级可变标定值与事件（`_utils.py:115` 的 `_turn_overhead`、`_cleanup.py:26` 的 `_wakeup`）不在准则 7 列举的四类外部来源实例内，套不上「只增不清／重绑换对象」的可判条件。
- **G4** 准则 1 要求「不能删则两份都要点名对方」，但跨边界禁引使「点名」不可编码：S10-16 的 tg 与宿主各一份「直连」字面、`_probe.py:63-78` 的 `_describe` 与 `src/exceptions/_describe.py:31-46` 同体，适配器不许引宿主，代码里写不出对方坐标。
- **G5** 同族顶层函数计数是否含下划线私有辅助无判据；`_store.py` 的 7 只 `purge*` 里 `_purge_history`／`_purge_records` 是私有辅助，计入则超 6，不计入则 5，S10-14 的待核正卡在这里。

## 五、未读与没判

- `_probe.py` 283、`_plan.py` 282 属「接近拆分线」，不列违例；两者函数体是否过 60/80 线未逐只量。
- AI `_probe.py` 268、`_utils.py` 276、`core/_client.py` 293 均未过 300，未判函数体线。
- AI 私有 `sessions.db` 自建 `session`／`session_message` 两表（`core/_session.py:20-40`）：与待拍第 3 条「插件不建表」口径冲突尚未拍，按「待拍不许替它定」不列违例。
- `_cleanup.py:67-69` 调全局 `task_queue().release()`，宿主侧仅 `src/bot/_task_queue_host.py:21-23` 转调、AI 是唯一生产调用者；是否属「同件两路」未判。
- `_errors.py` 异常族与宿主 `src/exceptions/_connectivity.py:6-9` 的族与文案关系未逐条比对。
- `reply_media`／`fetch_media` 与消息表相关字段：已定口径明写「与消息表同批、同一版上线」，该批未开工，`_event.py:159-181` 现无 `reply_media`，不按当前违例计。
- `_utils.py:115` 的 `_turn_overhead` 与 `_cleanup.py:26` 的 `_wakeup` 是进程级共享可变状态，已记 G3，未单列违例。

## 六、自证

- 扫了 `finshin/adapter/tg/src`（19 只 1,988 行）与 `finshin/bundled/ai/src`（20 只 2,462 行），合计 39 只 4,450 行；逐文件 `wc -l` 与分目录计数已对上。
- 违例 19 条：硬 13（S10-01～13），待核 6（S10-14～19）。
- 卡与现码不符 6 条（K1～K6）。
- 判法缺口 5 条（G1～G5）。
- 没判 7 条（第五节）。
- 机器读数：tg 硬性 0／待核 0／豁免 1；ai 硬性 0／待核 4，其中 `plugin.py:106` 为准则 9 已知误报未计。
- 零代码改动：本轮只做 Write/Edit 本报告文件与只读核对，未改任何 `.py`、配置、`.importlinter`、`pyproject.toml`、定稿卡或别块文件；未动记忆目录，未写记忆。
