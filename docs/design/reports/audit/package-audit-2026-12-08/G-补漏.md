状态：待施工

# G 补漏报告（2026-12-08）

只读补漏窗。目标：找出 10 条横切准则与 `docs/lessons/rejected.md`、`docs/lessons/layering.md` 已判死的反模式都盖不住、而 S01～S12 又没列过、但现码确有违反的实例。

## 一、范围与方法

- 扫了 `src/` 全部一级目录（`ui`、`bot`、`bootstrap`、`services`、`system`、`core`、`skin`、`data`、`utils`、`exceptions`），以及 `finshin/sdk`、`finshin/bundled/ai`、`finshin/bundled/help` 的现码；排除测试、夹具、`build/`、`.venv`、`__pycache__`。
- `rejected.md` 全篇逐条核过：模型节、界面节与其余各节死法逐条 grep 验现码，零命中清单见第四节。
- `layering.md` 各节逐条核过：门面转发（:28）、枚举 auto() 编号（:42）、中间层纯转发（:46）、单 NewType 文件（:48）、注入取值≠实时数据（:65）、`frozen=True` 只锁顶层字段（:76）。:76 命中共 5 只冻结容器，按「宁少勿错」只报 1 只可证实原地改的，其余 4 只进第三节。
- 与 12 份 S 报告逐条对照，已列条目不重复；已判「保留不并」（`cleanup-ledger-2026-12-05.md` §三）不报。
- 每条只给实例与坐标，不写判据草案。

## 二、补漏实例表

| 编号 | 类别 | 命中来源 | 坐标 | 现码事实（一句） | 为何漏 |
|---|---|---|---|---|---|
| G-01 | 反模式 | `layering.md:76`（`frozen=True` 只锁顶层字段，容器一律用 tuple） | `src/system/migrations/_runner.py:32-41`；`src/system/migrations/_0001_old_layout.py:89,91,108,121,126,147`；`src/system/migrations/_0002_ai_layout.py:163,205,209,215,222,227,246,265,278,281,283` | `MigrationInstance` 标 `frozen=True`，但 `document: dict` 被两个迁移脚本原地改（`del`／`remove`／`setdefault`／`[]=`／`pop`），冻结只锁住字段引用、锁不住字典内容 | S06 只列同一 `_BACKUP_SUFFIX` 三处重复（S06-01），未列此条；10 准则只管容器落谁名下，不管冻结容器被原地改 |
| G-02 | 反模式 | `rejected.md:55`「按钮尺寸用 `min-width == max-width` 钉死」，判据见 `gui-and-styles.md:21`「钉住了，不是复现了」 | `src/skin/qss/_buttons.py:132-135`（取尺寸 `src/skin/theme/_settings.py:45` `reset_btn_size = 26`；唯一消费 `src/ui/_dialogs/_settings/_reset.py:45`） | 恢复默认按钮的 QSS 把 `min-width`/`max-width`/`min-height`/`max-height` 四边都钉成同一个 26px，逐字复刻已判死的写法 | S07 只扫 skin 静态件（S07-14～19 均为轮子/孤儿），未列此条；S01 未列；10 准则无一条管样式形态 |
| G-03 | 反模式 | `layering.md:28`（服务层包门面只留 docstring 不做转发，消费方直连具体模块） | `src/services/tasks/__init__.py:3-7`（消费 `src/bot/_managers/_service.py:72`、`src/bot/_task_queue_host.py:7`；合规对照 `src/services/env_setup/__init__.py:1-4`，其消费 `src/bootstrap/_slot.py:99` 直连 `services.env_setup.deps_manifest`） | 同层两个服务子包：`env_setup` 门面只留 docstring、消费方直连具体模块；`tasks` 门面却逐名 re-export `TaskLedger`／`configure_task_service`／`get_task_service`，包外消费全走门面 | S04 列了 `tasks` 的另两处违例（S04-02 `_service`、S04-03 `_queue`），违例表未列 `__init__.py` 的转发；10 准则无一管「门面该不该转发」 |

合计 3 条，均为反模式类；判法缺口类 0 条（见第三节把 4 只冻结容器压到「判据不够」而非「无判据」）。

## 三、疑似但判据不够（留顶档裁）

`layering.md:76` 字面要求「容器一律用 tuple」。全仓 AST 扫描「`frozen=True` 且带 dict/list/set 字段」共 5 只，除 G-01 外余 4 只只读、无原地写，规则原意针对原地改，是否按字面判违例留顶档裁：

| 坐标 | 现码事实 | 读方（生产） |
|---|---|---|
| `src/services/adapter_catalog.py:75` `Catalog.adapters: dict` | 构造后只读不写 | `src/services/env_setup/platform_rows.py:235` |
| `src/utils/config/_source.py:32` `SourceSaveRequest.probes: dict = field(default_factory=dict)` | 构造 `src/ui/_windows/_controllers/_save.py:211`，之后只读 | `src/bot/_managers/_apply.py:145,172`、`_config_sources.py:42,78`、`_settings.py:95` |
| `src/utils/config/_sources.py:58` `SectionTable.probes: dict` | `assemble()`（:121）局部构建后构造、存 `_PLAN`，之后只读 | `src/ui/_dialogs/_settings/_chrome.py:212`、`src/ui/_dialogs/_settings/__init__.py:293`、`src/utils/check/_diagnose.py:51` |
| `src/utils/config/_sources.py:59` `SectionTable.template_roots: dict` | 同上 | 同上 |

（第 5 只即 G-01 的 `MigrationInstance.document`，已报。）

## 四、未核与没判

- `rejected.md` 其余死法逐条 grep 零命中或已排除：MySQL、pydantic DTO、tiktoken、wand、多进程 bot、module-level aiogram、事务接口、能力协商、旧路径转发吊桥、尽力读前向 schema、命令二段式人设、摘要进 system 角色、合并旧摘要、提示词防冒充、FSM 桥接、核心插件参数名单、断满 N 秒才弹、全局自定义字体作用于 GUI、启动包留窗体、内联键盘动作表。
- **`max_tokens` 非死法**：全仓仅 `finshin/bundled/ai/src/core/_client.py:112,123,124,236,250,264,275` 九处，全部在 `probe`／`_probe` 探测路径（调用处 `_probe.py:197-199` 固定传 `1`）；流式与生成路径调 `_payload`（`_client.py:153-171`）不传该参数，故不触 `rejected.md:44`「用 `max_tokens` 硬截输出」。
- **枚举编号无 `layering.md:42` 违例**：`src/bootstrap/_slot.py:35-44` `_SlotResult` auto() 但只做恒等分支（docstring 明写「值只作分支标识」）；`src/ui/_dialogs/_settings/__init__.py:66-70` `ConfigMode` auto() 只做 `==` 相等判断；`src/ui/_primitives/_dialog.py:26-31` `ClosePolicy` 与 `finshin/sdk/src/domain/_role.py:13-24` `CommandRole` 均写死号并留空位。
- **`layering.md:48` 单 NewType 文件不成立**：`src/skin/qss/_base.py:13` `Qss = NewType(...)` 与 `DIALOG_BASE_QSS` 等同文件共存；`finshin/sdk/src/domain/ids.py` 一族 12 只，合规。
- 已由 S 报告或既有口径占位、本窗不重复：`src/utils/logger/__init__.py:28,51` 导入期 `setLoggerClass`／`bind_logger`（S05-G3）；`src/utils/config/__init__.py` 顶层 17 def 与 `SectionTable` 导出（S05-10/S05-11）；帮助页导入期快照（`finshin/bundled/help/src/_services.py:109`）与 `docs/development-plugin.md:97`「不用重启」的口径冲突（S08-U5）；`finshin/bundled/ai/src/_config.py` `temperature`/`request_path` 字面重复（S10-18）；`src/utils/network/__init__.py:11-52` 惰性门面双名表与 `src/ui/__init__.py` 同类（S03 判法缺口 6 已登记 ui 版）。
- 本窗未重读 S09/S10/S11 全文，相关排除依赖既有结论；G-01 的迁移脚本判断基于 AST 全仓扫描与所引行号现读，未对 `_0003_data_layout.py` 单独逐行重读（S06 已全读）。

## 五、自证（零代码改动）

- 本轮只新建本报告 `docs/design/package-audit-2026-12-08/G-补漏.md` 一个文件。
- 未改任何 `.py`、配置、`.importlinter`、`pyproject.toml`、现有文档；未碰 `README.md`、`docs/coding-style-details.md` 与未跟踪目录 `fontsample/`；未写两个记忆目录与索引。
- 全部取证为只读 Read／grep／AST 扫描；引用的行号均为现读结果。
