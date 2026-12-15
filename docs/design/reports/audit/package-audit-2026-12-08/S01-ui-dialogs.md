状态：待施工

# 块 S01　ui._dialogs 违例扫描（2026-12-08）

## 一、范围与基数

- 目录：`src/ui/_dialogs` 全部（含 `_settings/`、`_file/` 两个子包）。
- 基数：25 个 `.py`（不含 `__pycache__`），合计 3,539 行。
- 排除：测试、`build`、`dist`、`__pycache__` 未计入。
- 门面 `src/ui/_dialogs/__init__.py`（31 行）全读。

文件清单（行数）：`__init__.py`31、`_check.py`283、`_diff.py`232、`_file/__init__.py`9、`_file/_base.py`47、`_file/_edit.py`122、`_file/_panel.py`58、`_file/_resolve.py`289、`_file/_sync.py`99、`_file_row.py`175、`_link.py`95、`_notice.py`185、`_release_notes.py`68、`_restart.py`56、`_settings/__init__.py`318、`_settings/_change.py`118、`_settings/_chrome.py`308、`_settings/_field.py`209、`_settings/_inputs.py`134、`_settings/_list_widget.py`229、`_settings/_reset.py`76、`_settings/_source_button.py`50、`_shutdown.py`56、`_table.py`186、`_wait.py`106。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S01-01 | 边界 | `src/ui/_dialogs/_settings/__init__.py:66,73` | 子包门面既在 `:45` 代发 `_change.ChangeConfirmDialog`，又在 `:66`、`:73` 本地定义 `ConfigMode` 与 `SettingsDialog`，门面同时当实现模块。 | 对卡 9 违例预判（细则 5、细则 9）：门面只留代发，定义移至实现模块。 | 硬 |
| S01-02 | 形状 | `src/ui/_dialogs/_settings/__init__.py:1-318` | 单文件 318 行，超过 300 行拆分硬线（`docs/coding-style-details.md:13`、`devtools/_style_checks/_s2_split.py:23`）。 | 对拆分硬线：拆到 300 行以内。 | 硬 |
| S01-03 | 形状 | `src/ui/_dialogs/_settings/_chrome.py:1-308` | 单文件 308 行，超过 300 行拆分硬线。 | 对拆分硬线：拆到 300 行以内。 | 硬 |
| S01-04 | 多路 | `src/ui/_dialogs/_file_row.py:164-165`、`src/ui/_dialogs/_file/_resolve.py:107-108` | 「新旧两份正文相同就只提示同一句 `file_resolve_same`」写两处：`_on_open_file_clicked` 调用方预检一次（`disk == applied`），`FileResolveDialog.resolve` 内部又同判一次（`old == new`）。同文件 `:104-105` 用的是 `file_no_change`（编辑后未见改动），属另一义，不属本句重复。 | 对准则 4（同一判定一条路）：删调用方预检（`:164-165`），统一由 `resolve` 判；`:104-105` 的 `file_no_change` 另判保留。 | 硬 |
| S01-05 | 轮子 | `src/ui/_dialogs/_settings/__init__.py:103-105`、`src/ui/_dialogs/_settings/_chrome.py:83-85` | 未存大类、未存页签、告警大类三份状态在 `SettingsDialog` 与 `ChromeBuilder` 各存一份，靠 `set_error_marks` 每次整份抄写保持同步。 | 对准则 1（同一数据形状一处）：只留一处持有，另一处按需读。 | 待核 |
| S01-06 | 轮子 | `src/ui/_dialogs/_diff.py:208-218,221-232` | `make_diff_cell` 与 `make_long_diff_cell` 前六句逐行同设（锁只读、同 ObjectName、不折行），仅差纵向滚动条策略与是否先填 html。 | 对准则 1（能删一处而不影响另一处即并）：抽公共构造。 | 待核 |
| S01-07 | 轮子 | `src/ui/_dialogs/_check.py:130-133`、`src/ui/_dialogs/_wait.py:72-75` | 转圈动画推进三行逐字相同（`self._idx = (self._idx + 1) % len(self._frames)` 后回写 `_spinner`），两窗各写一份。 | 对准则 1（同算法一处）：抽到共用件。 | 硬 |
| S01-08 | 轮子 | `src/ui/_dialogs/_settings/__init__.py:182-186,304-308` | 「过滤掉本来源既有错误再并入新错误」的 dict 推导在 `source_saved` 与 `apply_source_errors` 各写一遍，逐字同形。 | 对准则 1（同算法一处）：合并为一处。 | 硬 |

## 三、卡与现码不符

- 卡 9「拿什么」`:377-378` 把 `finshin_sdk`（含 `src/ui/_dialogs/_file_row.py:10`）列为 ui 允许的实测引用；同卡「违例预判」`:413` 却把同一处 `_file_row.py:10` 判为「层位违例」；卡 12 公开面表 `:540` 又把该文件记为 `inject_owner` 的生产消费方。三处互相矛盾，现码 `.importlinter:126-140` 明确允许 `ui` 引 `finshin_sdk`。
- 卡 9「违例预判」`:414` 把 `src/ui/_dialogs/_check.py`、`src/ui/_dialogs/_file/_resolve.py` 与 `_chrome.py:308` 并列为「细则 2：扫描器待核与豁免各半」；现码 `_check.py` 283 行、`_file/_resolve.py` 289 行，均在 300 行内，不构成细则 2 超长违例。

## 四、判法缺口

- 卡 9 层位判断自相矛盾，判据未给「视图层引用 SDK 是否违层」的裁决口径。实例：`src/ui/_dialogs/_file_row.py:10`。`.importlinter:126-140` 允许 `ui → finshin_sdk`，但卡又判为违例，两说并存，判据里没有一条能定夺。
- 子包门面代发的键，判据只给「包外门面（顶层）三问」，没给「子门面（`_dialogs/__init__.py`）代发同包私有件」的判法。实例：`src/ui/_dialogs/__init__.py:8-12` 的 `Round`/`current_check_window`/`open_check_window` 消费方全在 `src/ui/_windows`，三问全否，但准则 2 只写「包门面或 SDK 门面」，未明确子门面同判。
- 弹窗底栏各手工拼 `QHBoxLayout`＋`make_button`，而 `_primitives.ButtonBar` 已有装配。这属于「有没有现成件可用」的效率问题，10 条判据没有一条把它定为违例（准则 4 管的是「同一语义两条路」，不是「有无轮子不用」），故只记实例不给判据。实例：`src/ui/_dialogs/_notice.py:73-79`、`src/ui/_dialogs/_shutdown.py:41-53`、`src/ui/_dialogs/_settings/_change.py:108-118`、`src/ui/_dialogs/_settings/_list_widget.py:139-149`、`src/ui/_dialogs/_file/_sync.py:87-99`、`src/ui/_dialogs/_file/_resolve.py:228-250`。

## 五、未读与没判

- `src/ui/_dialogs/_settings/__init__.py:273-295` 的 `probe_plans` 调 `current_plan`、`read_token`、`detect_system_proxy`，与 `_chrome.py:211-212` 的 `current_plan` 取用是否算「同一外部来源两条取路」，未判（准则是「外部件实例」不是「外部件查询」）。
- `src/ui/_dialogs/_file/_sync.py:61-85` 的 `notify_update` 与 `src/ui/_dialogs/_file_row.py:87-115` 的编辑后比对，是否共用同一条「模板更新 → 拍板」流程，未跨 `_windows` 控制器读，未判。
- `src/ui/_dialogs/_settings/_chrome.py:228-267` 的字段显隐联动，是否与 `_reset.py` 的恢复钮显隐重估构成两条「值变则重估」路径，未判（两者重估对象不同：行显隐 vs 钮显隐）。
- 接近拆分线（不算违例、不进清单）：`src/ui/_dialogs/_check.py`（283）、`src/ui/_dialogs/_file/_resolve.py`（289）。

## 六、自证

- 扫了 `src/ui/_dialogs` 全目录（含 `_settings/`、`_file/` 两子包）共 25 个 `.py`；门面两份全读，超 250 行文件按前言读法读首尾与全部 `class`/`def`，函数体按需跳读。
- 违例清单共 8 条：硬 6（S01-01、02、03、04、07、08），待核 2（S01-05、06）。
- 卡与现码不符 2 条；判法缺口 3 条；没判 3 条（另有接近拆分线 2 处只记第五节，不入清单）。
- 本块零代码改动：只读了 `docs/design/package-audit-2026-12-08/` 两份判据文件、`docs/design/package-cards-2026-12-08.md` 卡 9 与横切判据段，以及 `src/ui/_dialogs` 全部源码；未碰代码、配置、`.importlinter`、`pyproject.toml`、别块文件、用户未提交件、记忆目录。
