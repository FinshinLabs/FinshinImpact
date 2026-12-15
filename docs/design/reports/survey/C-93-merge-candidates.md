状态：待拍

# C　93 条「可合并榜」现码对账（2026-12-08）

只读对账窗产出。对象是 2026-12-01 普查汇总第三节的 93 条，逐条回现码判现在还成不成立。不改任何源码、配置、契约与既有文档。

## 一、范围与基数

- 原件：[99-汇总.md](99-汇总.md) 第三节（原档 :126-257）。
- 逐块实点：块01 18、块02 9、块03 5、块04 6、块05 7、块06 1、块07 22、块08 18、块09 3、块10 4，合计 **93**，与原件总数一致。
- 编号出入（非条数出入）：块01 编号跳号（D01-D21 之间缺 D18/D19/D20/D22），实为 18 条；块07 无 #18（#1-#17、#19-#23），实为 22 条。原件小标题「18 条」「22 条」与本表逐条数一致。
- 判档五档：已合并 / 已判保留不并 / 仍成立 / 不成立 / 形状已变。合计：**已合并 21、已判保留不并 4、不成立 1、形状已变 8、仍成立 59**。
- 点名：块05 C-01 与 B 报告 S06-01 判向相反（详第三节），本表按台账第三节落「已判保留不并」并把冲突顶到第四节，不自行改判。

## 二、逐条对账表

### 2.1 块 01（ui-guide，18 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| D01 | 两窗 `closeEvent` 逐行同体，宿主 `_thread_retention.py` | `_platform.py:99-105` 与 `_versions_dialog.py:96-102` 仍是同体：`isRunning()` 即 `_RUNNING.add(task)` + `finished.connect(lambda: _RUNNING.discard(task))`；`_guide/_thread_retention.py` 不存在（目录内 18 只无此件） | 仍成立 | B 重合：S02-06（待核）。宿主文件仍缺，两窗各自持有 |
| D02 | 两模块 `_RUNNING` 同结构、元素类型不同 | `_platform.py:46` `set[CatalogTask]`、`_versions_dialog.py:39` `set[VersionsTask]`，两枚模块级集合分住 | 仍成立 | 随 D01 同收；B 重合：S02-06 |
| D03+03-C5 | `_guide` 关窗暂养线程 ↔ `_windows` 的 `abandon`，宿主 `_threads.py` 补自摘开关 | `_windows/_controllers/_threads.py:16-28` `abandon()` 完整版仍在（`_ORPHANS` + `finished` 自弃）；`_guide` 侧未改，且 `guide-pre-profile-safe` 禁 `_guide` 直引 `_windows` | 仍成立 | 跨子包，契约禁直引；宿主须落 `_primitives` 或 `services` 才可共用。B 重合：S02-06 |
| D04 | 两只取数线程 `run` 四段骨架，宿主 `_progress.py` 线程基类 | `_catalog_task.py:19-40` 与 `_versions_task.py:18-45` 仍是同骨架：`asyncio.run(取数)`、异常族记 `log_ops` 后 `reported.emit(None, …describe_error…)`、兜底 `type(e).__name__`，信号均 `Signal(object, str)` | 仍成立 | `_progress._Task` 只收回调，未收这两只。B 重合：S02-04（硬） |
| D05 | `VersionsTask` ↔ `_ReleaseNotesWorker`，宿主 `_progress` + `services.release_feed` | `_release_notes.py:25-63` 现为 `done = Signal(str, list, bool, bool)` 并带 `check_latest` 比对；`VersionsTask` 为 `reported = Signal(object, str)` 单仓 URL 取回，载荷与流程已分家，只剩「try + asyncio.run + 异常族」壳 | 形状已变 | 原「同宿主」仅剩壳可并，而壳已被 D04 覆盖；`services.release_feed` 那半仍适用 |
| D06 | `_Task` ↔ 两只专用线程，保留 `_Task` 为唯一壳 | `_progress.py:45-75` `_Task`（收逐行回调）、`_catalog_task.py:19`、`_versions_task.py:18` 三只线程类并存，`_Task` 未被二者复用 | 仍成立 | — |
| D07 | `run_with_progress` ↔ `run_waiting_worker` | `_progress.py:157-166`（起窗、`exec`、交失败项表）与 `_workers/_controllers/_worker.py:10-39`（收帧、关窗摘回执、中断等退场）仍是两条「起线程 + 模态 + 收结果」路径；后者多 `finally` 摘连接 | 仍成立 | 跨子包（`_guide` 禁引 `_windows`），宿主需下沉到可共引层 |
| D08 | `show_popup` ↔ `NoticeDialog`，前者收一行包装 | `_popup.py:30-45` `show_popup`/`confirm_popup` 仍是 `QMessageBox`；`_notice.py:133-158` 是 `NoticeDialog.notify/require` | 仍成立 | B 重合：S02-13（待核） |
| D09 | `_LaunchWaitDialog` ↔ `WaitDialog`，宿主 `_wait.py` 参数化图标与正计时 | `_launch.py:27` 起 `_LaunchWaitDialog`（无边框、置顶、`Tool`、正计时 `_tick`）与 `_wait.py:23` `WaitDialog` 各自成类 | 仍成立 | — |
| D10 | `_label_of` ↔ `_launch.py` 内联同式 | `_picker.py:37-42` `_label_of` 在；`_launch.py:33-34` 仍内联 `f"{remark}（{code}）" if remark else code` | 仍成立 | B 重合：S02-03（硬） |
| D11 | `_tick` ↔ `_waiting_text` 正计时刷新 | `_launch.py:75-81` `_tick` 与 `_platform.py:122-130` `_waiting_text` 同为 `int(time.monotonic() - self._start)` 秒数入文案 | 仍成立 | B 重合：S02-05（硬） |
| D12 | `_sync_flow` ↔ `_cache_flow` 同文件提 `_confirmed_flow` | `_maintain.py:35-41` 与 `:50-56` 仍是「`confirm_popup` 不过即空表，过了即 `run_with_progress`」两段同形 | 仍成立 | 同文件内，成本低 |
| D13 | 两建钮函数合同 `_detail_button` | 已挪位：`_conflict.py:118-125` `make_clash_button` ↔ `:128-146` `make_command_button`，仍各自 `make_button` + `clicked.connect(lambda: _show_conflicts(...))` | 仍成立 | 原报 :118-125/:128-137，现下段延到 :146 |
| D14 | 凭证探测段提基类 `_probe_credential` | 已挪位：`_form.py:195-217` `NewProfileDialog._on_platform_changed` ↔ `:259-266` `EditProfileDialog.__init__` 尾段，均 `credential_of` → 取不到即 `_hide_credential`、取到即 `_apply_credential` + 聚焦（编辑侧无换平台清空分支） | 仍成立 | 原报 :138-142/:210-217/:257-270，现坐标见左 |
| D15 | 提交段提基类 `_commit(platform, save)` | `_form.py:219-247` `_on_ok` ↔ `:269-304` `_on_ok`，同为「空地拒绝 → 取 spec → 推导身份码 → `create/update_profile` → `OSError` 即 `_warn(FORM_SAVE_FAIL)` → `accept`」 | 仍成立 | 编辑侧多「码不变」分支，等价部分仍可提基类 |
| D16 | 三张枚举→文案表，内联那张提模块常量 | 已部分收敛：`_platform_text.py:19-24` `_SOURCE_TEXT`、`:27-31` `_ORIGIN_TEXT` 已是模块级字典；`:84-90` `version_state_text` 仍用函数内联字典 | 形状已变 | 前两张已定型，第三张（`version_state_text`）仍可提模块常量。B 重合：S02-12（待核） |
| D17 | 四处失败换行拼接收 `_platform_text` | `_platform_flow.py:46` `"\n".join(str(note) …)`；`_startup.py:79-81` `"、".join(dropped)` + `"\n".join(map(str, failed))`；`_panel.py:298` `"\n".join(failed)`，仍在三文件四处 | 仍成立 | 文案模板各异（顿号/换行），抽「明细拼行」助手仍可行 |
| D21 | `_fallback_font` ↔ `_progress.py` 内联 `QFont` 丢 Monospace | `ui/_font.py:24-28` `_fallback_font` 带 `setStyleHint(QFont.StyleHint.Monospace)`；`_progress.py:100` 仍 `QFont(FONT.mono_family, _LOG_FONT_SIZE)` 不带提示 | 仍成立 | 宿主 `ui/_font.py` 存在，导出公开函数即可 |

### 2.2 块 02（ui-dialogs，9 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| C01 | 两窗 `_advance` 三行同体，抽帧推进助手 | `_check.py:130-133` 与 `_wait.py:72-75` 仍是 `self._idx = (self._idx + 1) % len(self._frames)` + 回写 `_spinner` | 仍成立 | B 重合：S01-07（硬）。`_primitives` 无此件 |
| C02 | 两窗 `_cancel` 同形，收 `BaseDialog.cancel_and_close()` | `_check.py:279-283`（`_running=False` + `FREE` + `reject`）↔ `_wait.py:103-106`（`FREE` + `reject`）；`_primitives/_dialog.py` 方法表无 `cancel_and_close` | 仍成立 | 宿主方法仍缺 |
| C03 | 两 `_make_buttons` 同「HBox + stretch + OUTLINE 拒 + PRIMARY 允」 | `_settings/_change.py:108-118` ↔ `_file/_sync.py:87-99`，同布局、同角色，仅文案与 `default=True` 差 | 仍成立 | `_primitives/_buttons.py` 只有 `make_button`，无按钮行助手 |
| C04 | 两静态模态入口收 `BaseDialog.run_modal` | `_file/_edit.py:93-104` `FileEditorDialog.edit` ↔ `_settings/_list_widget.py:152-162` `_ConfigListDialog.edit`，均 `dialog.exec() != DialogCode.Accepted` 返回；`BaseDialog` 无 `run_modal` | 仍成立 | — |
| C05 | `make_diff_cell` ↔ `make_long_diff_cell` 合带 `long` 参 | `_diff.py:208-218` 与 `:221-232`，前五句同（ObjectName、只读、不折行），仅「填 html」与「纵向滚动条策略」两处不同 | 仍成立 | B 重合：S01-06（待核） |
| C06 | `split_diff` ↔ `split_diff_aligned` 合单函数带默认参 | 已实质达成：`_diff.py:64-70` 与 `:73-84` 都只是 `_diff_rows(old, new, pad=…, context=…, skip_text=…)` 的薄包装，公共体在 `:87-104` | 形状已变 | 公共算法已单源；是否再并成一只带 `pad/context` 的函数只剩外观取舍 |
| C07 | `notify` ↔ `require` 保留双入口或合 `show(must_confirm)` | `_notice.py:133-141` `notify`（`exec`）↔ `:143-158` `require`（`must_confirm` + `present(on_top…)`），仍两入口 | 仍成立 | 原判「保留双入口或合并」未决 |
| C08 | `switch_to_setup` ↔ `switch_to_edit` 合 `switch_mode(setup)` | `_settings/__init__.py:231-239` 与 `:241-247` 仍是镜像两段：改 `_mode`、`set_close_policy`、`_chrome.rebuild`、`apply_errors`、`_sync_discard` | 仍成立 | 需先定读写态边界（原判附条件） |
| C10 | 七只静态模态入口族收敛 | 实点七只：`_notice.py:133`、`:143`、`_release_notes.py:62`、`_file/_edit.py:93`、`_file/_sync.py:62`、`_file/_resolve.py:90`、`_settings/_list_widget.py:152`、`_settings/_change.py:47`（`notify`/`require` 计两只共八入口） | 仍成立 | 收敛前需定返回值语义 |

### 2.3 块 03（ui-windows，5 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| C1 | `GUI.Diagnose` 字面双写，提 `_LOGGER_NAME` | `_diagnose.py:27` `get_logger("GUI.Diagnose")` ↔ `:76` `LOGGER_NAME = "GUI.Diagnose"` | 仍成立 | 同文件两处 |
| C2 | `GUI.ReleaseNotes` 字面双写 | `_release_notes.py:22` ↔ `:63`，同上 | 仍成立 | — |
| C3 | 三处硬拼 `f"btn_{key}"`，抽 `button_id(key)` | `_windows/_controllers/_base.py:41-43` `btn_id` 属性；`_main_window.py:129` `f"btn_{key}"`；`:166` `f"btn_{ToolbarKey.SHUTDOWN}"` | 仍成立 | B 重合：S03-11（待核） |
| C4 | 块内 2 处直调 `setContentsMargins(0,0,0,0)` 改走 `set_margins` | `_windows/` 整目录已零 `setContentsMargins` 直调；`_primitives/_layout.py:12` `set_margins` 在。同式直调残留在 `_primitives/_buttons.py:45`、`_primitives/_release_panes.py:71`、`_dialogs/_file/_resolve.py:156,236`、`_dialogs/_settings/_chrome.py:304`、`_guide/_conflict.py:48`、`_guide/_form.py:84`、`_guide/_platform_block.py:126,182`、`_guide/_versions_dialog.py:74` | 形状已变 | 块 03 原对象两处已在 `af34d97d` 前后消失；残留不在本块，原判断对「块 03」不再适用 |
| C6 | `_result_owner` ↔ `bring_front` 同取 `activeModalWidget` | `_main_window.py:43-49` `_result_owner` 与 `_primitives/_stack.py:34-44` `bring_front` 仍各自 `QApplication.activeModalWidget()` | 仍成立 | 宿主 `_stack.py` 已在，收一处可行 |

### 2.4 块 04（bundled-bot，6 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| C4 | 「权限授权」两处各写，门面改引 `DECLARATION.title` | 副本已挪位：`grant/src/declaration.py:7` `title="权限授权"` ↔ `grant/src/plugin.py:33` `SourceDeclaration(title="权限授权", …)`；原报的 `grant/__init__.py:29` 已无此串 | 形状已变 | 改引 `DECLARATION.title` 的方向仍适用，对侧由 `__init__` 换到 `plugin.py` |
| C6 | 两份 `_purge_records`，宿主 `core/_store.py` 出 `sweep_records` | `finshin/bundled/ai/src/core/_store.py:116-128`（按目录删 `*.md` 交 `bool`）↔ `services/_cleanup.py:44-64`（按 mtime 删并回收会话键） | 仍成立 | 两签名不同，抽公共件前需并返回值语义 |
| C7 | 四只命令表出口，不设宿主 | 实为三模型：`ai/src/_commands.py:78` `get_routes(config)`、`grant/src/_commands.py:122` `build_routes(declaration, flow)`、`help/src/_commands.py:157` `ROUTES` 常量 | 仍成立 | 原判「不设宿主、SDK 定对外形状」继续适用 |
| C8 | 三份 `declaration.py` 同骨架，保持各自一份 | ai / grant / help 三份均在，结构同（`DECLARATION` + `SectionHelp/CommandHelp`） | 仍成立 | 原判继续适用 |
| C10 | 六只 `bind_plugin_*` 由 `bind_plugin_hosts` 汇总，不设宿主 | `src/bot/_plugin_hosts.py:11-21` 仍是汇总入口（access/paths/catalog/network/task_queue/describe 六绑） | 仍成立 | 原判继续适用；但已定口径 S09-15 要「撤八只 bind_* 收单入口」，届时此族形状将变（见第三节） |
| C23 | 命令字在路由表与声明各写一遍，声明作单源 | `ai/_commands.py:81-82` `CommandMatch("history"/"clear")` ↔ `ai/declaration.py:16,21` `CommandHelp`；`grant/_commands.py:163-165` 三命令 ↔ `grant/declaration.py:14,20,26` | 仍成立 | 双写仍在两侧 |

### 2.5 块 05（services-system，7 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| C-01 | `_BACKUP_SUFFIX=".bak"` 三处同值，宿主 `_runner.py` | 仍在三处：`system/migrations/_runner.py:28`、`_0001_old_layout.py:35`、`_0002_ai_layout.py:53`，各带本地定义 | 已判保留不并 | 台账第三节「历史迁移脚本快照，不加跨脚本抽取」；B 报告 S06-01 判硬，与本档相反，顶第四节 |
| C-02 | 两份 `_find_block`，宿主迁移公共模块 | `_0001_old_layout.py:131` 与 `_0002_ai_layout.py:188` 仍在，函数体各自为政 | 已判保留不并 | 台账第三节同上（历史迁移自洽） |
| C-03 | 两份 `_platform_of`，宿主 `adapter_catalog.py` | `services/adapter_catalog.py:169` ↔ `services/adapter_manifest.py:253`，同包两处「空串→None、余转 `PlatformCode`」 | 仍成立 | B 重合：S04-04（待核） |
| C-04 | `_CONFIG_NAME`/`_CONFIG_DIR_NAME` ↔ `utils/paths.py`，真源留 utils | `_runner.py:26-27` 仍自写名；`utils/paths.py:26-27` `CONFIG_DIR`/`CONFIG_FILE` 独立成对 | 仍成立 | 原判「迁移侧只补旧位置」仍适用：两处语义是「旧布局名」对「现行路径」 |
| C-07 | `VersionState` ↔ `ComponentBucket` 两套三态，宿主 `platform_rows.py` | `platform_rows.py:47-58` `ComponentBucket`（LOCAL/UPGRADABLE/ONLINE/TREE/NONE）↔ `platform_state.py:38-46` `VersionState`（CURRENT/LOCAL/NETWORK），同包两侧 | 仍成立 | 成员语义不同（归桶 vs 版本可得性），「是否同义」需拍，见第四节 |
| C-08 | `sdk_requires` 与 `requires_of` 同取 `Requires-Dist`，宿主 `system/distributions.py` 增 wheel 元数据源 | 已收一半：`services/env_setup/_wheel_install.py:120-146` `sdk_requires` 仍负责拆 wheel zip 取 METADATA，但末尾已改调 `system/distributions.py:47` `requires_of(pins, SDK_DISTRIBUTION)` | 形状已变 | 解析侧已单源；原「宿主内建 wheel 读取」只剩搬 zip 读取这半。B 邻近：S12-08（另一对 packaging↔distributions） |
| C-09 | `_scan_dirs` ↔ `_scan_rows` 同目录遍历，各自保留 | 全仓只剩 `services/adapter_manifest.py:106` `_scan_dirs`；`_scan_rows` 已无定义、无调用 | 不成立 | 对侧对象不存在（反证：`grep def _scan_rows` 零命中） |

### 2.6 块 06（utils-core，1 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| C-01 | `check/_diagnose.py:32` ↔ `check/_verify.py:32` `_never_stop` 同体 | `utils/check/_verify.py:32` 现为公开 `never_stop`；`_diagnose.py:27` 已改导入并用于 `:83`，本地副本消失 | 已合并 | 台账第二节 :34（批二提交 `76130059`） |

### 2.7 块 07（skin-data，22 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| #1 | 三份迁移脚本 `_has_column` 同体，宿主 `data/_migrations/_schema.py` | 只剩一份：`src/data/_migrations/_0001_dev10_drop_surplus/__init__.py:66` `_has_column`；其余迁移目录已撤，`_schema.py` 不存在 | 形状已变 | 三份已随迁移合并消失，三合一收益归零；单份留在唯一迁移内 |
| #2 | 四仓储 `__init__` 同体，宿主 `data/_sqlite/_base.py` | `src/data/_sqlite/_base.py:9-12` `SqliteRepositoryBase.__init__` 已建，四仓储多继承 | 已合并 | 台账第二节 :32（提交 `76130059`） |
| #3 | `_business.py` 检查窗 QDialog 底冲 `DIALOG_BASE_QSS`，改走 `with_dialog_base` | `qss/_business.py:71-76` `build_check_dialog_qss` 已 `with_dialog_base(WAIT_QSS, _CHECK_TABLE_QSS)`；`_CHECK_TABLE_QSS` 只剩 ROW_VIEW 段、无 QDialog 底 | 已合并 | 落点 `af34d97d` 建 `_base.with_dialog_base`；非台账批次，按提交推定 |
| #4 | 两兄弟类重抄 `spinner_frames`/`tick_ms`，提共用基类字段 | `theme/_dialogs.py:83-84` `CheckDialogTheme` 与 `:121-122` `WaitDialogTheme` 仍各抄同帧串与 `tick_ms=120` | 仍成立 | B 重合：S07-15（待核） |
| #5 | `"Microsoft YaHei"` 三处硬写，收 `FONT_FAMILY` | `_dialogs.py:37`、`:199`、`_settings.py:115` 仍在 | 仍成立 | B 重合：S07-16（待核） |
| #6 | 同窗 `title`/`file_title` 同取 `NOTICE_TITLE` | `_dialogs.py:151` `title` ↔ `:158` `file_title` 均 `DialogMessage.NOTICE_TITLE` | 仍成立 | — |
| #7 | `MENU_SYNC` 与 `PROGRESS_SYNC` 同值，复用后者 | `PluginMessage.MENU_SYNC` 已删，维护菜单改取 `PROGRESS_SYNC`（`_maintain.py` 引用） | 已合并 | 台账第二节 :33（提交 `76130059`） |
| #8 | `MENU_CACHE` 与 `PROGRESS_CACHE` 同值 | 同上，`MENU_CACHE` 已删 | 已合并 | 台账第二节 :33 |
| #9 | Shutdown/Link 两窗底色与文字色同值，共享常量 | `_dialogs.py:47-48` `bg_color="#2b2b2b"`、`text_color="#ffffff"` ↔ `:212-213` 同值同款 | 仍成立 | B 重合：S07-16（待核） |
| #10 | 引导滚动条五段硬写 vs 令牌版，抽 `scrollbar_qss(prefix, bg)` | `qss/_guide.py:118-141` 仍硬写 `width: 10px`/`border-radius: 5px`/`min-height: 20px`/`height: 0px`；`_global.py:40-64` 走 `SCROLLBAR` 令牌 | 仍成立 | B 重合：S07-17（待核） |
| #11 | 两处 `QTextEdit` 五条声明逐字同，抽 `DIALOG_TEXTEDIT_QSS` | `_dialog.py:74-82` `_RELEASE_NOTES_VIEW_QSS` ↔ `_business.py:57-65` `_CHECK_TABLE_QSS` 的 ROW_VIEW 段，五句同值（TOOLBAR.bg / BODY.color / 边框 / 圆角 / padding） | 仍成立 | — |
| #12 | 通用 `QTextEdit` 多选中/聚焦两条，归 #11 模板开关 | `_settings.py:94-110` `_TEXTEDIT_QSS` 仍带 `selection-background/color` 与 `QTextEdit:focus` 两条；其余的 ROW_VIEW/RELEASE_NOTES_VIEW 无此两条 | 仍成立 | 作为 #11 模板可开关项仍待 |
| #13 | 两处列表四段同值，抽 `list_qss(selector, row_pad_v, row_pad_h)` | `_dialog.py:44-72` `_RELEASE_NOTES_LIST_QSS` ↔ `_guide.py:86-115` `_LIST_QSS`，四段同值（list_bg/item_bg/sel/hover），行距同 `6/10` | 仍成立 | 原报「同值」成立，选择器与令牌源不同（PALETTE 对 SURFACE 别名） |
| #14 | `_INPUT_QSS` ↔ `_LINEEDIT_QSS` 同形、内边距 7 vs 8，参数化单源 | `_guide.py:32-45` 用 `GUIDE_FIELD.padding_v=5` / `padding_h//2=7`；`_settings.py:79-91` 用 `input_padding_v=6` / `input_padding_h=8` | 仍成立 | 数值已漂成 5/7 对 6/8；同形不同值的参数化判断未变 |
| #15 | 引导底座+标签两条与 `_base` 同值，直拼 `DIALOG_BASE_QSS`+`DIALOG_LABEL_QSS` | `_guide.py:22-30` `_DARK_QSS` 的 `QDialog bg` / `QLabel color` 与 `_base.py:16-20`/`:22-25` 同值；但 guide 标签条多一句 `background-color: transparent`，`_base.DIALOG_LABEL_QSS` 无 | 仍成立 | 直拼会丢 QLabel 透明底，需先补对侧，见第四节 |
| #16 | 两处私有描边宽 1，抽 `qss/_base.py` 常量 | `_buttons.py:22` `_BORDER_WIDTH=1` ↔ `_guide.py:19` `_BORDER_PX=1` | 仍成立 | — |
| #17 | `WaitDialogTheme` 硬写 ✓/✗，改走 `DialogMessage` | `_dialogs.py:132-133` `ok_mark="✓"`/`fail_mark="✗"`；同文件 `:66/:68` `CheckDialogTheme` 已走 `DialogMessage.MARK_OK/MARK_FAIL` | 仍成立 | 同文件两档并存 |
| #19 | 两条 `QLabel` 规则同体、仅 objectName 不同 | `_dialog.py:86-91` `PLATFORM_SECTION` ↔ `:96-101` `PLATFORM_NAME`，均 `font-size: name_font_size; font-weight: bold` | 仍成立 | 同规则两写 |
| #20 | 五个「异常中断/启动失败」文案成员同族，统一「详情见日志」后缀 | `_check.py:35` SELF_CRASH「检查异常，详情见日志」、`_version.py:14` CRASH「…详情见日志」、`_plugin.py:84` TASK_FAIL「…详情见运行日志」、`_misc.py:31` STARTUP_FAIL_HINT 与 `:34` STARTUP_CRASH「…写入调试日志」 | 仍成立 | 后缀三档（详情见日志 / 运行日志 / 调试日志）仍并存 |
| #21 | `item_border_color` 与 `list_bg` 同 `#3C3C3C` | `_palette.py:23` `list_bg="#3C3C3C"`、`_settings.py:133` `item_border_color="#3C3C3C"`，另 `_dialogs.py:243` `grid_color="#3C3C3C"` 也同值；`_settings._LIST_ITEM_QSS:154` 以 `item_border_color` 当容器底 | 仍成立 | 现为三处同值，原「两处」少算一处 |
| #22 | `#2D2D2D` 四种角色，PALETTE 提 `base_surface` | 已部分收敛：`_global.py:66` `ToolbarTheme.bg = PALETTE.input_bg`；余 `_palette.py:21-22` `input_bg`/`item_bg` 与 `_settings.py:28` `tab_bg` 三处硬值，前两处同住 PALETTE | 形状已变 | 工具栏已改引用，剩输入/行/标签页三名未收 |
| #23 | `tab_bg` 硬写调色板同值，改 `PALETTE.input_bg` | `_settings.py:28` `tab_bg="#2D2D2D"` 仍未改引 | 仍成立 | 与 #22 同族，现仅此一处硬写 |

### 2.8 块 08（devtools，18 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| D0-1 | 五处 `_f` 同体，收 `_common` 唯一构造器 | `devtools/_style_checks/_shared.py:32` `finding()` 在，各节 `partial` 绑节名 | 已合并 | 台账第二节 :17（提交 `fa1682be`） |
| D0-2 | `_is_name_main` 两处，收 AST 助手 | `_shared.py:43` `is_main_guard()` 在 | 已合并 | 台账第二节 :18 |
| D0-3 | `_camel_to_upper` 两处 | `_shared.py:52` `camel_to_upper()` 在 | 已合并 | 台账第二节 :19 |
| D0-4 | `_SEMICOLON_RE` 两份 | `_shared.py:23` `SEMICOLON_RE` 在 | 已合并 | 台账第二节 :20 |
| D0-5 | `_CN_BREAK_RE` 两份 | `_shared.py:24` `CN_BREAK_RE` 在 | 已合并 | 台账第二节 :20 |
| D1-1 | 十一处四参 `_f` 并入统一构造器 | 同 D0-1 落点 | 已合并 | 台账第二节 :21 |
| D1-2 | 三处三参 `_f` 并入 | 同 D0-1 落点 | 已合并 | 台账第二节 :21 |
| D1-3 | 五份 docstring 判定，收 `_common` | `_shared.py:57` `docstring_node()`、`:70` `docstring_holders()` 在 | 已合并 | 台账第二节 :22 |
| D1-4 | `_docstring_ranges` ↔ `_docstring_lines` 泛化两视图 | 已按台账「不完全合并」：共用 holders 与首句判定，两视图形状各自保留 | 已合并 | 台账第二节 :23（记录为不完全合并） |
| D1-5 | `_s12` 的 `_SECTION` 改取表项 | `_s12_buttons.py:24` 现 `partial(finding, SECTIONS[-1])` | 已合并 | 台账第二节 :24 |
| D1-6 | `_waivers.py` 的 `_SPLIT_SECTION` 改按名查表 | `_waivers.py:52` 现按 `SECTIONS[1]` | 已合并 | 台账第二节 :24 |
| D1-7 | `_s5f_consumers.py:54` 内联 `"devtools/"` 改常量 | 已改 `DEVTOOLS_PREFIX` | 已合并 | 台账第二节 :25 |
| D2-1 | 两套常量命名正则取严版 | `_shared.py:27` `UPPER_CONST_RE` 严版在，`_s5c` 侧引用 | 已合并 | 台账第二节 :35 |
| D2-2 | 两套日志调用识别收 `_s7` | `_s7_text.py:78` `_log_call()` 单处 | 已合并 | 台账第二节 :36 |
| D2-3 | `_outside_consumed_names` ↔ `_outside_consumers` | `_s5f_consumers.py:159` `outside_production_consumers()` 单处 | 已合并 | 台账第二节 :37 |
| D2-4 | `_public_exports` ↔ `_public_forwarders` 收 `_s5f_consumers` | 仍两份，未收 | 已判保留不并 | 台账第五节（2026-12-05 改判：硬合会丢私有来源出口） |
| D2-5 | `_run_commented` ↔ `_group_commented` 共用判据 | `_shared.py:82` `comments_between()`、`:87` `comment_above()` 在 | 已合并 | 台账第二节 :38 |
| D2-6 | 两分节 `check` 装配骨架同构，不建议合并 | 按原判只登记，未动 | 已判保留不并 | 台账第二节 :39 |

### 2.9 块 09（sdk，3 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| RC-01 | 8 份 `_UNBOUND` 同句式，收 `_injection.py`/`unbound(kind)` | 八处仍在：`_access.py:11`、`_catalog.py:10`、`_describe.py:8`、`_link.py:12`、`_log.py:21`、`_network.py:8`、`_paths.py:9`、`_task_queue.py:8`，句式同「X件还没绑上实现」 | 仍成立 | 与已定口径 S09-15「撤八只 bind_* 收单入口」联动，届时形状将变 |
| RC-02 | 8 个注入模块「槽=None→bind→判 None 抛」，收 `_slot.py` | 同八模块均「私有槽 → `bind_*` → 判 None 抛 `RuntimeError(_UNBOUND)`」 | 仍成立 | 同上，随单入口收口重写 |
| RC-03 | `AdapterManifestDTO` ↔ `PluginManifestDTO` 可留两份、统一字段语义 | `finshin/sdk/src/contracts/_manifest.py` `PluginManifestDTO(name/module/deps/declaration/distribution/version/entry/bundled)` ↔ `dto/_adapter.py` `AdapterManifestDTO(platform/deps/sdk_requires/entry)`，字段域仍不同 | 仍成立 | 原判「留两份、统一语义」继续适用；两份职责不同 |

### 2.10 块 10（tg，4 条）

| 原号 | 原候选一句 | 现码坐标与实况 | 判档 | 去向 / 证据 |
|---|---|---|---|---|
| C-01 | `AlbumBatch` ↔ `_Pending` 类体相同，只留一个 | `finshin/adapter/tg/src/features/album.py:37-46` `AlbumBatch` ↔ `:50-59` `_Pending`，四字段逐个相同；`_flush:109-121` 逐字段抄入 | 仍成立 | B 重合：S10-04（硬） |
| C-02 | 三只 `ConfigPath` 构造器同形，收 `_config_path_of`/搬 `_config.py` | `_probe.py:186` `proxy_item`、`:194` `mode_item`、`:206` `_credential_item`，同形三只 | 仍成立 | — |
| C-03 | `ProxyMode` 转人话分住四表/四处，收 `_messages.py` 一表 | `_config.py:26-31` `_PROXY_MODE_LABELS`；`_plan.py:135-137` absent 表、`:172-178` `_row_title`、`:181-187` `_via_label` 三分支 | 仍成立 | 共四处 |
| C-04 | `_photo_id_of` ↔ `_event._entry_of` 照片分支同取值，两端都要则抽 `file_id_of` | `_media.py:58-65` `_photo_id_of(sent)` 取外发回执 `sizes[-1].file_id`；`_event.py:113-137` `_entry_of` 按 `kind` 取入站 `photo[-1].file_id`，语义一出一入 | 仍成立 | 原判「两端都要则抽、否则不合并」仍属低优先待核，见第四节 |

## 三、与 B 阶段 12 份的重叠与推翻

### 3.1 同一对象对被 B 重报（本表按前两档收）

| 本表 | B 编号 | B 置信 | 判向是否一致 |
|---|---|---|---|
| 01-D01 / D02 / D03 | S02-06 | 待核 | 一致（都未落码） |
| 01-D04 | S02-04 | 硬 | 一致 |
| 01-D10 | S02-03 | 硬 | 一致 |
| 01-D11 | S02-05 | 硬 | 一致 |
| 01-D08 | S02-13 | 待核 | 一致 |
| 01-D16 | S02-12 | 待核 | 一致（且 D16 已部分收敛） |
| 02-C01 | S01-07 | 硬 | 一致 |
| 02-C05 | S01-06 | 待核 | 一致 |
| 03-C3 | S03-11 | 待核 | 一致 |
| 05-C-03 | S04-04 | 待核 | 一致 |
| 07-#4 | S07-15 | 待核 | 一致 |
| 07-#5 / #9 | S07-16 | 待核 | 一致 |
| 07-#10 | S07-17 | 待核 | 一致 |
| 10-C-01 | S10-04 | 硬 | 一致 |

### 3.2 判向不同 / B 将改变本表结论

- **05-C-01（`.bak` 三处）**：B 报告 S06-01 判「硬性可并、删两处留 `_runner` 一份」；台账第三节判「历史迁移脚本快照，不加跨脚本抽取」。两条现行规则相撞，本表按台账落「已判保留不并」，冲突顶第四节，不自行改判。
- **04-C10（六只 `bind_plugin_*`）**：本表按现码判「仍成立（原判不设宿主）」。但已定口径 S09-15 要求「撤八只 `bind_*` 收单入口」，一旦落码，C10 的原判断对象消失。判向不同源于时间差，不是矛盾，顶第四节定先后。
- **09-RC-01 / RC-02**：本表判「仍成立」，同样受 S09-15 收口口径影响；届时「八份 `_UNBOUND` + 八个槽」将被一处替代。已在本表去向栏互指。

### 3.3 B 报告重报但非同一对象（不并入）

- **07-#3**：本表判「已合并」（检查窗已走 `with_dialog_base`）；S07-19 的待核对象是**设置窗** `build_settings_dialog_qss` 仍手拼，属另一窗的另一条路，不是同对象重报。
- **05-C-08**：本表判「形状已变」（wheel 读取留在 `_wheel_install`、解析已调 `requires_of`）；S12-08 的待核对象是 **packaging 的 `gen_release._sdk_requires` 对 `distributions.requires_of`**，另一对，只是同吃 `Requires-Dist` 一族。
- **08 块全 18 条**：S11 未重报这 18 条（S11-01～09 是 devtools 新条目：重复扫描、导入图范围、子仓清单漂移、`_is_plugin_entry` 不识别别名入口等），故本表 16 条按台账「已合并」、2 条按「已判保留不并」收，不与 S11 对撞。
- **01-D09**：S02-13 只覆盖「弹窗对弹窗」（`show_popup` 对 `NoticeDialog`），未覆盖 `LaunchWaitDialog` 对 `WaitDialog`，故 D09 由本表独立判「仍成立」。

## 四、判不了要顶档裁的

1. **05-C-01 `.bak` 三处**：`system/migrations/_runner.py:28`、`_0001_old_layout.py:35`、`_0002_ai_layout.py:53`。纠结点：B 报 S06-01 判硬性可并，台账第三节判历史迁移脚本快照不许跨脚本抽取。两条规则同权重，需裁「历史迁移脚本是否豁免合并硬线」。
2. **04-C10 与 09-RC-01/RC-02 的先后**：`src/bot/_plugin_hosts.py:11-21`、`finshin/sdk/src/` 八注入模块。纠结点：S09-15 已定「撤八只 `bind_*` 收单入口」，先做收口则 C10/RC-01/RC-02 三族一并重写、现判断作废；先做合并则白做一遍。需裁施工顺序。
3. **05-C-07 两套三态**：`services/env_setup/platform_rows.py:47`、`platform_state.py:38`。纠结点：`ComponentBucket` 是「该装/该升/只有在线」，`VersionState` 是「当前/盘上有/只能联网」，成员名有交集（LOCAL）但语义不同。是否真同义、能不能并，属产品语义，本窗判不了。
4. **07-#15 直拼底座会丢 QLabel 透明底**：`_guide.py:22-30` 对 `_base.py:16-25`。纠结点：`_DARK_QSS` 的标签条比 `_base.DIALOG_LABEL_QSS` 多一句 `background-color: transparent`，直拼会改引导窗观感。需裁「给 `_base.DIALOG_LABEL_QSS` 补透明底」还是「保留引导侧一段」。
5. **10-C-04 照片取值两端要不要共件**：`finshin/adapter/tg/src/_media.py:58-65` 对外发回执、`finshin/adapter/tg/src/_event.py:113-137` 对入站消息。纠结点：原判挂在「两端都要则抽 `file_id_of`」，但两端一处取已发消息、一处取入站，是否同一函数需适配器负责人拍。

## 五、自证

- 扫读文件（源码，只读）：`src/ui/_guide/` 18 只（含 `_platform/_versions_dialog/_launch/_picker/_form/_conflict/_maintain/_progress/_popup/_catalog_task/_versions_task/_platform_text/_platform_flow/_startup/_panel` 等）、`src/ui/_dialogs/` 相关（`_check/_wait/_diff/_notice/_release_notes/_file/_edit/_sync/_resolve/_settings/_change/_list_widget/__init__`）、`src/ui/_primitives/`（`_dialog/_stack/_layout/_buttons/_release_panes`）、`src/ui/_windows/`（`_main_window/_controllers/_base/_diagnose/_release_notes/_threads/_worker`）、`src/ui/_font.py`；`src/skin/qss/`（`_base/_guide/_global/_settings/_dialog/_business/_buttons`）、`src/skin/theme/`（`_dialogs/_settings/_global/_palette/__init__`）；`src/services/`（`adapter_catalog/adapter_manifest/env_setup/platform_rows/platform_state/_wheel_install`）；`src/system/`（`migrations/_runner/_0001/_0002/distributions/plugin_manifest`）、`src/utils/`（`paths/check/_verify/_diagnose`）、`src/data/_sqlite/_base.py`、`src/data/_migrations/_0001_dev10_drop_surplus/__init__.py`、`src/bot/_plugin_hosts.py`；`finshin/bundled/`（`ai/core/_store`,`ai/services/_cleanup`,`ai/_commands`,`grant/declaration`,`grant/plugin`,`help/_commands`）；`finshin/sdk/src/`（八注入模块、`contracts/_manifest`、`dto/_adapter`）；`finshin/adapter/tg/src/`（`features/album`,`_probe`,`_config`,`_plan`,`_media`,`_event`）；`devtools/_style_checks/_shared.py` 及 `_s12_buttons/_waivers/_s7_text/_s5f_consumers`；`.importlinter`。
- 输入文档全读：`99-汇总.md` 第三节、`cleanup-ledger-2026-12-05.md` 全文、`current-conclusions-2026-12-07.md`、`package-audit-2026-12-08/` 下 S01～S12 与 `_前言之判法.md`。
- 表内条数：93（18+9+5+6+7+1+22+18+3+4），每块逐条与原件标题对齐，无跳过、无合并行。
- 零代码改动：本窗仅新建本文件；`git status` 仍只有用户先前的 `README.md`、`docs/coding-style-details.md` 改动与未跟踪 `fontsample/`，未触碰。
