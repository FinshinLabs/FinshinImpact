状态：待施工

# S02　ui._guide 与 ui._primitives 扫描报告

## 一、范围与基数

- 范围：`src/ui/_guide`（18 个 .py，2,478 行，含门面 `__init__.py` 14 行）＋ `src/ui/_primitives`（10 个 .py，750 行，含门面 `__init__.py` 35 行）。
- 排除：`__pycache__`、测试、`build`、`dist`；两目录外文件只作消费方证据读取，不改不报。
- 拆分判据：300 行硬线（`docs/coding-style-details.md:13`、`devtools/_style_checks/_s2_split.py:23`）。超线文件两只：`src/ui/_guide/_form.py`（308 行）、`src/ui/_guide/_panel.py`（304 行）。
- 逐字典数见第六节；本报告零代码改动。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S02-01 | 轮子 | `src/ui/_guide/_panel.py:136`、`src/ui/_guide/_panel.py:183`、`src/ui/_guide/_search.py:39` | 同一条「显示名＝标题否则短名」在本块算三遍（`:136` 拼 titles 字典、`:183` 拼行名、`:39` 拼搜索名），发布方 `src/services/env_setup/deps_manifest.py:59` 已有同一算法。 | 判据 1：三处同算法且同包，删两处留一处不影响任何调用方。 | 硬 |
| S02-02 | 轮子 | `src/ui/_guide/_conflict.py:96`、`src/ui/_guide/_conflict.py:113`、`src/ui/_guide/_search.py:49` | 「遍历 `declaration.help` 取每条 `command.cmd`」在本块出现三遍，其中 `_conflict.py:96` 与 `src/utils/plugin/_manifest.py:44` 的 `_declared_commands` 逐字同形。 | 判据 1：本块三处应合一；与 utils 那份隔 `guide-pre-profile-safe` 契约（`_guide` 禁直连 utils），两份必须留时需在对侧写明隔开理由。 | 待核 |
| S02-03 | 轮子 | `src/ui/_guide/_picker.py:42`、`src/ui/_guide/_launch.py:37` | 「备注名＋（身份码），无备注只回身份码」的拼法两处各写一遍。 | 判据 1：同包同算法，删一处另一处照原样工作。 | 硬 |
| S02-04 | 轮子 | `src/ui/_guide/_catalog_task.py:24-40`、`src/ui/_guide/_versions_task.py:27-45` | 两只 QThread 子类的 `run` 结构逐行同形：`asyncio.run(取数)`、异常族记 `log_ops` 后 `reported.emit(None, …describe_error…)`、兜底 `type(e).__name__`；信号都声明成 `Signal(object, str)`。 | 判据 1：同一「后台取数线程＋失败降级」骨架两处实现，抽一只后另一只可删。 | 硬 |
| S02-05 | 轮子 | `src/ui/_guide/_launch.py:62`、`src/ui/_guide/_platform.py:61` | 两处都记 `self._start = time.monotonic()` 并在 tick 里算 `int(time.monotonic() - self._start)` 正计时秒数。 | 判据 1：同包同算法，正计时壳可只留一份。 | 硬 |
| S02-06 | 轮子 | `src/ui/_guide/_platform.py:46`、`src/ui/_guide/_versions_dialog.py:39` | 「关窗时线程未回则塞进模块级 `_RUNNING` 集合、finished 自摘」两份各写一遍；`src/ui/_windows/_controllers/_threads.py:11` 另有 `_ORPHANS`＋`abandon()` 完整版。 | 判据 1：本块两份同算法应先合一；与 `_windows` 那份隔 `guide-pre-profile-safe`（`_guide` 禁直连 `_windows`），跨包两份须写明隔开理由。 | 待核 |
| S02-07 | 轮子 | `src/ui/_guide/_startup.py:32`、`src/ui/_guide/_panel.py:70` | 两处都用 `[pin for pin in manifest.deps if not is_pin_installed(pin)]` 逐项查缺库，一份取列表一份取计数。 | 判据 1：同一「缺了哪些 pin」判定，抽一只后两处共用。 | 待核 |
| S02-08 | 轮子 | `src/ui/_guide/_picker.py:102`、`src/ui/_guide/_picker.py:150` | 同一窗里「按选中置灰按钮」两套机制：`:102` 用列表自带的 `enable_on_selection`（只罩启动钮），`:150` 又手写 edit/delete/plugin 三钮的 enabled 计算。 | 判据 4：同语义应只留一条路径（列表已有联动件）。 | 待核 |
| S02-09 | 形状 | `src/ui/_guide/_form.py:308` | 单文件 308 行，超 300 行拆分硬线（`docs/coding-style-details.md:13`、`devtools/_style_checks/_s2_split.py:23`）。 | 细则 2：超线即拆；`devtools/style_waivers.toml` 无本文件条目，不属豁免。 | 硬 |
| S02-10 | 形状 | `src/ui/_guide/_panel.py:304` | 单文件 304 行，超 300 行拆分硬线。 | 细则 2：超线即拆；`devtools/style_waivers.toml` 无本文件条目，不属豁免。 | 硬 |
| S02-11 | 形状 | `src/ui/_guide/_platform.py:112`、`src/ui/_guide/_versions_dialog.py:108`、`src/ui/_guide/_panel.py:261` | 三处对本体自己线程/自己列表交出的值做 `isinstance` 兜底（`Catalog`、`tuple`、`PluginManifestDTO`）来分成功与失败，源头是 `_catalog_task.py:22`、`_versions_task.py:21` 把结果声明成 `Signal(object, str)`。 | 判据 8：信号由包内自己发出，不该逼消费方再校验；信号应带确定类型。 | 硬 |
| S02-12 | 形状 | `src/ui/_guide/_platform.py:38`、`src/ui/_guide/_platform_text.py:20` | 消费方手写发布方成员清单：`_SECTIONS` 把 `ComponentBucket` 三档逐条列出；`_SOURCE_TEXT`／`_ORIGIN_TEXT` 把 `ComponentSource`／`InstallOrigin` 各成员逐条映射，发布方加档时这里静默漏。 | 判据 6：这一族有哪些应由发布方给，消费方不另写名单（按档文案属哪侧仍需判）。 | 待核 |
| S02-13 | 多路 | `src/ui/_guide/_popup.py:16`、`src/ui/_dialogs/_notice.py:132` | 「给用户弹一句提示／要一次确认」有两条实现：引导期 `_popup` 走 `QMessageBox`（`show_popup`／`confirm_popup`），主界面走 `NoticeDialog.notify/require`；`src/bot/_main.py:150` 在实例落定后仍用 `_guide.show_popup` 发致命错误。 | 判据 4：同一件事两条代码路径；两侧隔 `guide-pre-profile-safe` 契约，留双需在对侧写明。 | 待核 |
| S02-14 | 边界 | `src/ui/_primitives/_dialog.py:87` | `hold_on_top` 是公开方法，全仓只有 `:82` 的 `present(on_top=True)` 调它，无外部调用方。 | 判据 2／3：仅内部使用的成员应带 `_` 或收进内部路径。 | 待核 |
| S02-15 | 边界 | `src/ui/_primitives/_list.py:22` | `set_fine_scroll` 是公开方法，全仓只有 `:20` 的构造函数调它，无外部调用方。 | 判据 2／3：仅内部使用的成员应带 `_`。 | 待核 |
| S02-16 | 轮子 | `src/ui/_guide/_search.py:27`、`src/ui/_guide/_panel.py:60`、`src/ui/_guide/_picker.py:30` | 三个文件各自定义 Qt 数据角色，数值撞车（`0x0100` 出现在 search/picker、`0x0101` 出现在 panel/picker），各挂各的列表、彼此不知道对方。 | 判据 1：同包同一族常量散成三份，需判是否收一处（或按列表归属各留并写明隔开）。 | 待核 |

## 三、卡与现码不符

1. 卡说：第 9 卡违例预判把 `src/ui/_guide/_form.py:308`、`src/ui/_guide/_panel.py:304` 归为「扫描器待核与豁免各半」。现码：`devtools/style_waivers.toml:27-42` 的拆分豁免只有 `_dialogs/_check.py`、`_dialogs/_file/_resolve.py`、`_dialogs/_settings/__init__.py` 三笔，本块两文件无任何豁免条目，该句的「豁免」半不成立。
2. 卡说：卡 9「谁注入它」称 `src/bot/_main.py:31-41` 取十二只。现码：该段只导入九只（`BaseController`、`BotGUI`、`SettingsController`、`ShutdownController`、`create_gui`、`ensure_app`、`gui_bridge`、`open_platform_dialog`、`show_popup`）。
3. 卡说：卡 9 公开面称 `ensure_app`、`pump_events` 的消费方是 `src/bot/_main.py:38-39`。现码：`ensure_app` 在 `src/bot/_main.py:37`；`pump_events` 不在 `src/bot/_main.py`，消费点在 `src/bootstrap/_slot.py:145`。
4. 卡说：卡 9 公开面把 `pick_profile`、`show_launch_wait`、`show_popup`、`open_panel`、`open_platform_dialog`、`MODE_AUTO`、`settle_runtime` 的消费方笼统写成 `src/bot/_main.py:32-41` 与 `src/bootstrap/_slot.py`。现码：`src/bot/_main.py` 只取 `open_platform_dialog`（:39）与 `show_popup`（:40），其余五只在 `src/bootstrap/_slot.py:72,83,100,128,134,261` 延迟导入。
5. 卡说：卡 9「实测引 `system`（`src/ui/_lifecycle/_app.py:14`）」只列一只。现码：本块 `src/ui/_guide/_form.py:24`、`src/ui/_guide/_panel.py:36-37` 也直连 `system`，卡列举不全。

## 四、判法缺口

1. `ui._primitives` 不在 `guide-pre-profile-safe` 的 `source_modules`（`.importlinter:144-153` 只列 `ui._guide`），于是 `src/ui/_primitives/_dialog.py:38` 函数体里的 `from utils.logger import get_logger` 属「运行时取件」，既没契约管、10 条判据也没盖住。本块 `_guide` 未发现同类绕行；这条落在 `_primitives`。
2. 五类不含「注释与紧邻代码不符」。实例：`src/ui/_guide/_conflict.py:60-61` 注释称「视口凑不满整行就露半条再加一条空带」，而 `:62-63` 的实算只有整行高度与框宽，并没有半条与空带。
3. 判据 1 对「因契约隔离必须留两份」只要求每份写明对方与理由，没规定写在哪里。本块 S02-02、S02-06、S02-13 三组同形件，清理册 `docs/design/cleanup-ledger-2026-12-05.md` 只收已拍条目，没有可登记的位置。
4. 判据 8 未说明「QThread 跨线程信号」算不算外来输入。S02-11 按「信号由包内自己发出」判硬；若调度把线程边界算外部，则需降为待核。

## 五、未读与没判

- 未读：无。本块 28 只 .py（`_guide` 18、`_primitives` 10）逐份通读，含两只门面。
- 没判（4 条）：
  1. `X as X` 写法在 ui 子门面普遍存在（`src/ui/_guide/__init__.py:6-14`、`src/ui/_primitives/__init__.py:7-34`、`src/ui/_lifecycle/__init__.py:10`），规范原文本轮未读，是否违规未判。
  2. `src/ui/_primitives/_dialog.py:38` 函数体内取 `utils` 是否算「第二条取件路径」，契约不覆盖、判法未给口径，未判（见第四节 1）。
  3. S02-02、S02-06、S02-13 三组跨包同形件是否「必须留两份」，需调度当次裁定，本窗只给坐标与对侧证据，未判。
  4. `_primitives` 门面导出的 `TickedCheckBox`（仅 `src/ui/_guide/_panel.py:208` 用）与 `MarqueeLabel`（仅 `_guide/_conflict.py:58`、`_guide/_panel.py:194,196` 用）是否该收进 `_guide` 私有，属归属取舍，未判。

## 六、自证

- 扫了 `src/ui/_guide`（18 只，2,478 行）与 `src/ui/_primitives`（10 只，750 行），共 28 只逐份通读；`__pycache__` 未计。
- 超 300 行拆分硬线两只：`src/ui/_guide/_form.py:308`、`src/ui/_guide/_panel.py:304`。
- 违例清单 16 条，硬 7 条（S02-01、03、04、05、09、10、11），待核 9 条（S02-02、06、07、08、12、13、14、15、16）。
- 卡与现码不符 5 条；判法缺口 4 条；没判 4 条。
- 零代码改动：仅新建本报告一份。
