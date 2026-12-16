状态：待施工

# S07 skin／data／exceptions 扫描报告（2026-12-08）

## 一、范围与基数

- 范围：`src/skin`（29 个 `.py`，2,607 行）、`src/data`（13 个，791 行）、`src/exceptions`（9 个，405 行），合计 51 个、3,803 行。
- 分目录：`skin/messages` 11 只 798 行，`skin/qss` 9 只 1,060 行，`skin/theme` 8 只 745 行，`skin` 根 1 只 4 行；`data` 根 2 只 109 行（`__init__` 15、`_schema` 94），`data/_migrations` 3 只 193 行，`data/_sqlite` 8 只 489 行；`exceptions` 9 只 405 行。
- 全部 51 只逐只读过；门面 `skin/__init__.py`、`messages/__init__.py`、`qss/__init__.py`、`theme/__init__.py`、`data/__init__.py`、`data/_sqlite/__init__.py`、`data/_migrations/__init__.py`、`exceptions/__init__.py` 全读。唯一超 250 行的是 `skin/theme/_dialogs.py` 266 行，按前言读前 80、末 40 与全部类签名，通读全文（`_dialogs.py` 全文 266 行已整读）。
- 排除：无测试、夹具、`build`、`__pycache__`；`finshin/**/build/lib` 与 `.venv` 仅作对照未计入。
- 跨包只读对照：`core/_repository.py`、`services/tasks/_ledger.py`、`services/adapter_credential.py`、`bot/_access_host.py`、`bot/_managers/_initialization.py`、`bot/_managers/_session_carry.py`、`bot/error_guard.py`、`bot/_describe_host.py`、`system/native_dialog.py`、`system/profile_env.py`、`utils/plugin/_register.py`、`utils/paths.py`、`finshin/sdk/src/domain/_platform.py`、`finshin/sdk/src/dto/_identity.py`、`finshin/sdk/src/exceptions/_contracts.py`、`finshin/bundled/ai/src/core/_session.py`、`finshin/adapter/tg/src/entry.py`、`devtools/style_waivers.toml`。
- 官方扫描器 `devtools/check_coding_style.py` 跑 `src/skin src/data src/exceptions`：14 节全 0 条（硬性 0、待核 0），已豁免 5 条且均在册。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S07-01 | 孤儿 | `src/skin/messages/_check.py:61` | `CheckMessage.LOCAL_ONLY = "本地校验完成"`，全仓生产代码零引用，用例亦无，仅定义处自存 | 准则 3：无读无写的常量连定义一起删 | 硬 |
| S07-02 | 孤儿 | `src/skin/messages/_check.py:66` | `CheckMessage.REASON_RECHECK = "复验"` 零消费者；同组 `REASON_STARTUP:64`、`REASON_SAVE:65` 由 `ui/_windows/_controllers/_verify.py:199`、`_save.py:110` 在用 | 准则 3：`REASON_RECHECK` 删；保留的两个有读方 | 硬 |
| S07-03 | 孤儿 | `src/skin/messages/_check.py:81` | `CheckMessage.WRITTEN = "新值已写入磁盘"` 全仓生产零读，用例也无 | 准则 3：删 | 硬 |
| S07-04 | 孤儿 | `src/skin/theme/_settings.py:113` | `SettingsDialogTheme.pending_color = "#D7BA7D"` 全仓无 `SETTINGS_DIALOG.pending_color` 读方；`ui/_dialogs/_table.py:30` 的 `cfg.pending_color` 取的是 `FiveStateDialogTheme`（`theme/_dialogs.py:71`），非本类 | 准则 3：无读字段删；该色值只此一处、无他处消费者 | 硬 |
| S07-05 | 孤儿 | `src/data/_sqlite/_principal.py:46-52` | `_to_dto(row)` 模块级函数全仓零调用（`upsert:20-43` 不调，类内无他方法调），主体表查询路径不存在 | 准则 3：无读方即删；`PrincipalRepository` 也只剩 `upsert` | 硬 |
| S07-06 | 孤儿 | `src/data/_schema.py:40-51` | `group_message` 表与 `idx_groupmsg_msg:50`、`idx_groupmsg_time:51` 在宿主侧零读写（生产 SQL 只有 `_session_carry.py:13` 读旧库同名表）；全仓唯一引用是 `devtools/tests/test_data_layer.py:56` 的表名断言 | 准则 3：宿主新库不该再建这张零消费者表；已定口径 `current-conclusions-2026-12-07.md:55` 要求 0.4.0 前撤三张旧会话表 | 硬 |
| S07-07 | 孤儿 | `src/data/_schema.py:22-38`＋`src/data/_sqlite/_media.py` 全只＋`src/data/_sqlite/_factory.py:29,38` | `session`/`session_message` 表已排 0.4.0 前撤；`media_asset` 表（`_schema.py:66-79`）与三方法 `register:19`/`locate:45`/`delete_by_principal:66` 生产零调用（`repos.media` 无任何生产读，`_ledger.py` 只用 `principal`/`task`），仅 `devtools/tests/test_data_layer.py:471-486` 调用 | 准则 3、准则 5；12-08 已拍「宿主不另建媒体索引…`media_asset` 随消息表撤」（`current-conclusions-2026-12-07.md:117`）；`Repositories.media:29` 与整个 `MediaRepository`（`core/_repository.py:53-66`）随之成死链 | 硬 |
| S07-08 | 形状 | `src/data/_schema.py:16` | `principal.display_name` 列在 `_principal.py:28,31,38` 只有写（`upsert` 的 ON CONFLICT 刷值），全仓无任何 `SELECT`/`row["display_name"]` 读；`PrincipalRepository` 只有 `upsert` 一个方法 | 准则 5：库表列既无 ORDER BY 也无索引读方即死；写方连带 `upsert` 的 `display_name` 形参一并删 | 硬 |
| S07-09 | 多路 | `src/exceptions/_gui.py:43-50` 对 `src/exceptions/_plugins.py:68-76` | 两族兜底策略不同：`GUI_MAP` 收族基类 `FontError:44` 当兜底句（子类没登记也有一句），`PLUGINS_MAP` 不收 `PluginsError` 基类，未登记子类由 `describe_error` 退类名（`_describe.py:46`） | 准则 4：同一「异常→人话」语义两条兜底策略，并到一处（P14 已点） | 硬 |
| S07-10 | 多路 | `src/exceptions/_gui.py:11` 对 `src/exceptions/_plugins.py:10` | `GUIError` 公开名不上门面（靠 `devtools/style_waivers.toml:86-90` 保留），`PluginsError` 上门面（`exceptions/__init__.py:37`）且有生产消费 `_register.py:20,48,57,104`；同为族基类两种公开处理 | 准则 2／4：族基类公开与否两族不一，按三问定一处（P13 已点） | 待核 |
| S07-11 | 多路 | `src/exceptions/_adapter.py:21-22` | `PlatformMissingError.__str__` 返回 `ADAPTER_MAP[PlatformMissingError]`（`src/utils/paths.py:23` 抛出该异常时人话走 `__str__`），同库另有 `describe_error`（`_describe.py:31-46`）从 `_TEXTS` 走 MRO 取同一句；同一「异常→人话」两条出口，且 `__str__` 只服务这一个子类 | 准则 4／10：一个名字一条出口，删 `__str__` 或让 describe 归一 | 待核 |
| S07-12 | 孤儿 | `src/skin/messages/_misc.py:48-49` | `BTN_CLEAR`/`BTN_LOG`/`BTN_SHUTDOWN` 仅供同文件 `TOOLBAR_BUTTONS:66-73` 组表用，表交 `ui/_windows/_assembly.py:26`；三常量无独立外部读方，属半孤儿（只服务于表字面量） | 准则 3：半孤儿（仅写方/组表用），可内联进表或收成表内元组；`BTN_SHUTDOWN:50` 标注「该按钮应隐藏」属 UI 布局数据住 skin，详见 S07-13 | 待核 |
| S07-13 | 形状 | `src/skin/messages/_misc.py:65-73` | `TOOLBAR_BUTTONS`（含按钮键与「该按钮应隐藏」注释、顺序即排布）是 UI 布局数据，落在 `skin.messages` 文案类里；卡 7「skin 只出文案、样式与令牌」 | 卡 7：布局/排布顺序不属文案，宜上移 UI 或只留文案 | 待核 |
| S07-14 | 轮子 | `src/skin/theme/__init__.py:46-70` | 21 只同源散装模块级单例（6 核心＋10 弹窗＋5 引导），全部 `frozen` 且只建一次、无重绑；它们是「同源的散装模块级变量」而非可变全局桶 | 细则 5 第 75 行：攒够三五件即收进命名空间类（卡 7 已点）；不触准则 7（无重绑、无只增不清） | 待核 |
| S07-15 | 轮子 | `src/skin/theme/_dialogs.py:83` 对 `:121`、`:84` 对 `:122` | `CheckDialogTheme` 与 `WaitDialogTheme` 两个兄弟类各自重抄同值 `spinner_frames`（同 10 帧串）与 `tick_ms=120`；删一处另一处不能工作（分属两类） | 准则 1：同值动画常量两份，收成模块级共用常量两处引用 | 待核 |
| S07-16 | 轮子 | `src/skin/theme/_dialogs.py:47-48` 对 `:212-213`、`:37` 对 `:199` | `ShutdownDialogTheme` 与 `LinkDialogTheme` 各自重抄 `bg_color="#2b2b2b"`、`text_color="#ffffff"`、`font_name="Microsoft YaHei"`；`_settings.py:115` 另抄一份 `"Microsoft YaHei"`，`_global.py:46` 与 `_dialogs.py:229` 各抄 `"Consolas"` | 准则 1：同值字面量在 2～3 处各写一遍，收调色板/字体令牌一源 | 待核 |
| S07-17 | 轮子 | `src/skin/qss/_guide.py:118-141` | 引导窗滚动条 QSS 直接硬写 `width: 10px`、`border-radius: 5px`、`min-height: 20px`、`height: 0px`；同包 `_global.py:40-64` 与 `_settings.py:124-149` 都读 `SCROLLBAR.width/min_handle_height/arrow_height` 令牌 | 准则 1（判例同款）：滚动条尺寸两份，一处读令牌一处写字面量；改令牌时该处不跟 | 待核 |
| S07-18 | 轮子 | `src/skin/qss/_guide.py:11-13` | `from ..theme import PALETTE as SURFACE` 给调色板另起别名 `SURFACE`，同包 `_global.py`、`_settings.py` 均用 `PALETTE` 本名 | 准则 10／命名漂移：一个名字一个叫法，别名多余即删 | 待核 |
| S07-19 | 多路 | `src/skin/qss/_settings.py:179-192` | 设置弹窗成品串手工重拼 `DIALOG_BASE_QSS`＋`DIALOG_LABEL_QSS`＋`DIALOG_PREVIEW_QSS`＋`build_button_qss()`，与 `_base.with_dialog_base:41-53` 同一装配语义的第二条路；其余弹窗都走 `with_dialog_base` | 准则 4：弹窗底串组装两条路，并到 `with_dialog_base` | 待核 |
| S07-20 | 轮子 | `src/skin/messages/_picker.py:55` | `PLATFORM_NAMES = {"tg":"Telegram","qq":"QQ"}` 手写平台显示名；适配器 `SourceDeclaration.title`（`finshin/adapter/tg/src/entry.py:32` `title="Telegram"`）是同一显示名的另一来源，经 `parts().source.title` 取（`bot/_managers/_config_sources.py:40`）；`qq` 无适配器、只在手写表里有 | 准则 1／6：平台显示名两份来源，宜由发布方（适配器声明）单源，skin 不该手写清单 | 待核 |
| S07-21 | 轮子 | `src/data/_sqlite/_task.py:131` 对 `src/data/_sqlite/_media.py:83` | 两处都 `split(".", 2)` 把 `PrincipalKey` 拆回平台/容器/用户段；SDK 只提供 `platform_of_key`（`finshin/sdk/src/domain/_platform.py:31` 按首点切平台），无回拆函数 | 准则 1：同形键拆分两份；可收成一处或由 SDK 提供回拆 | 待核 |

合计 21 条：硬 9（S07-01～09）、待核 12（S07-10～21）。

## 三、卡与现码不符

- **K1** 卡 7 写 skin「实测零外部导入（`src/skin/messages/*`、`_qss/*`、`_theme/*` 全部只引本包）」。现码 `src/skin/theme/_global.py:9` 引 `from system.profile_env import ASSET_EMOJI_FONT_NAME, ASSET_FONT_NAME, ASSETS_DIR`，是全包唯一外部导入。层位允许引 `system`（卡 7 拿什么也写「只许引 `system`、`finshin_sdk`」），但「零外部导入」这句不成立。
- **K2** 卡 7 公开面写 `skin.qss` 代发「十二只 `build_*_qss`」。现码 `src/skin/qss/__init__.py:6-24` 实为 13 只：`_business` 3（change/check/error_label）＋`_dialog` 6＋`_global` 1＋`_guide` 1＋`_settings` 2。卡少计 1 只。
- **K3** 卡 4 违例预判写 `_connection.py:15 _connections`「准则 7：模块级桶…无显式清空以外的出口」。现码 `close_all:37-45` 逐键 `pop` 并 `wal_checkpoint(TRUNCATE)`＋`close`，是显式清空出口且每次退出都走；该桶按「显式键缓存并带清空出口」合规，不触准则 7。卡把「键含事件循环」当可疑，判据不支持。
- **K4** 卡 4 违例预判写「`_schema.py:57` 与 SDK `_task.py:25` 同名不同命，须分开判」。复核成立：`sequence` 列活（`_task.py:113` ORDER BY、`:119-122` 递增、`:63` 索引），SDK `TaskItem.sequence` 死（已归 S03/S06 侧）。此条卡对，非不符，仅登记已复核一致。

## 四、判法缺口

- **G1** 建表语句与「排期撤表」的口径缺少判据。`src/data/_schema.py:22-38`、`:40-51` 仍 `CREATE TABLE IF NOT EXISTS` 三张旧会话表，而 `current-conclusions-2026-12-07.md:55` 定「0.4.0 前撤」。准则 3 只判「当前有无消费者」，判不出「已排期撤掉但新库仍复建」；S07-06/07 我按准则 3 报了孤儿，但「新库不该重建排期撤的表」本身无专条。
- **G2** 文档/注释与现码漂移无一类对应。`src/exceptions/_plugins.py:20-24` docstring 写「写明是模块里没有子类，还是有多个」，现码 `src/utils/plugin/_register.py:154-157` 只有一句单分支（不是子类即报，无「多个」判定）。卡 5 把它挂在准则 4，但准则 4 讲代码路径不讲话术漂移；本块按「可疑但判据没盖住」记此，不写进违例清单。
- **G3** 准则 7 与「显式键缓存」措辞相撞。判据正文允许「按显式键缓存并带清空出口」，而卡 4 预判把带 `close_all` 出口的 `_connections` 仍列为可疑；同一桶按判据合规、按卡预判可疑，判据与卡自相冲突（K3）。
- **G4** 「半孤儿」常量的删法无细则落点。`BTN_CLEAR`/`BTN_LOG`/`BTN_SHUTDOWN`（`_misc.py:48-50`）只被同文件表引用，准则 3 说「只有写方连簿记删」，但它们是「表字面量的一部分」还是「独立常量」无判例；我记 S07-12 待核。

## 五、未读与没判

- 未读：无，51 只全读。
- 卡／任务单坐标错位（非本块违例，点出）：任务单要求「把 `_0002`/`_0003` 对照到 `data/_schema.py` 最终形状」。现码 `data` 下迁移只有 `_0001_dev10_drop_surplus`（`_runner.py:21`），`_0002_ai_layout.py`、`_0003_data_layout.py` 实在 `src/system/migrations/` 下，属**文件配置迁移**（TOML 布局）不是 DB 形状迁移，与 `data/_schema.py` 无可对照关系。任务单此句按现状落不了地。
- 拿不准未列条：
  - `src/data/_sqlite/_task.py:83,96` 的 `TaskRepository.find` 只被 `patch` 内部自用，包外零直接调；但它是 `core/_repository.py:42` 抽象方法，属契约面，不按准则 3 判孤儿。
  - `src/data/_migrations/_runner.py:62-63` `purge_dead_tasks` 的 `WHERE status IN (FAILED, PENDING, RUNNING)` 含 `FAILED`，把已是终态的行再置 `FAILED`；语义上是「重补欠账」注释已明说，不判违例（非五类）。
  - `src/system/native_dialog.py:14 describe` 是 `exceptions.describe_error` 之外的第二条「异常→人话」路径（`bootstrap/_slot.py:19` 用），但属 S08/system 块，本块只在此点名，不报。
  - `src/bot/_access_host.py:15` `_grant_repo` 模块级桶、`_LazyGrantRepository` 转调，属 bot 块，本块仅确认 `data` 侧 `_grant` 四方法都有经它到达的生产消费。
  - `src/skin/messages/_misc.py:50` `BTN_SHUTDOWN` 注「该按钮应隐藏」，隐藏逻辑在 `ui/_windows/_main_window.py`（`_hidden_actions`），skin 只给注释，未单列。
  - 测试面：`devtools/tests/test_data_layer.py` 仍测 `media.locate`/`delete_by_principal`/`group_message` 表名，按准则 3「用例不算消费方」不作翻案依据，但若删生产码须同批删测试。

## 六、自证

- 扫了 `src/skin` 29 只 2,607 行、`src/data` 13 只 791 行、`src/exceptions` 9 只 405 行，合计 51 只 3,803 行；`find | wc -l` 与逐文件 `wc -l` 对得上（skin 29/2607、data 13/791、exceptions 9/405）。
- 违例 21 条：硬 9（S07-01、02、03、04、05、06、07、08、09）、待核 12（S07-10、11、12、13、14、15、16、17、18、19、20、21）。
- 卡与现码不符 3 条（K1～K3；K4 为复核一致，不计不符）。
- 判法缺口 4 条（G1～G4）。
- 没判 0 条（全读）；拿不准未列 6 处见第五节，卡坐标错位 1 处见第五节。
- 官方扫描器 `devtools/check_coding_style.py src/skin src/data src/exceptions`：14 节 0 条（硬性 0、待核 0），已豁免 5 条均在册（data 迁移 `apply/matches`、`messages/_check.py` 两条「启动/保存」、`exceptions/_gui.py` `GUIError`）。
- 零代码改动：本轮只读、grep 与自建临时审计脚本（均在 `%TEMP%`，未落仓），未改任何 `.py`、配置、`.importlinter`、`pyproject`、定稿卡与别块文件；`README.md`、`docs/coding-style-details.md`、`fontsample/` 未触。
