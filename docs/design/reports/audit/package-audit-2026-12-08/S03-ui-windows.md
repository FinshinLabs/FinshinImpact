状态：待施工

# S03　ui（_windows／_bridge／_lifecycle／顶层两件）扫描报告

## 一、范围与基数

- 本块目录：`src/ui/_windows`（6 个 .py）、`src/ui/_windows/_controllers`（14 个 .py）、`src/ui/_bridge`（3 个）、`src/ui/_lifecycle`（3 个）、顶层 `src/ui/__init__.py` 与 `src/ui/_font.py`（2 个）。
- 合计 28 个 .py，`wc -l` 实测 2520 行（含 controllers 1533 行）。
- 排除：`__pycache__`、`src/ui/_dialogs`、`src/ui/_guide`、`src/ui/_primitives`（属别块，只作对照读）；测试、`build/`、`.venv` 不计。
- 未读：本块范围内无。28 个文件均全文读完（最长的 `_main_window.py` 230 行、`_source_probe.py`／`_save.py` 各 234 行均整读）。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S03-01 | 轮子 | `src/ui/_windows/_file_reviews.py:19-23` 对 `src/bot/_managers/_initialization.py:38-44` | 两侧各写一份同三字段（source／item／root）的冻结数据类，字段名与类型逐一对齐 | 准则 1；能否删一处需判断（P5「归谁」仍待拍，`cleanup-ledger-2026-12-05.md` 记 03 判 D3、04 判可合并） | 待核 |
| S03-02 | 轮子 | `src/ui/_windows/_file_reviews.py:26-34` 对 `src/bot/_managers/_initialization.py:47-57` | 两侧各写一份同七字段的冻结数据类，仅字段声明顺序不同（ui 旧/新在前，bot 来源在前） | 准则 1；同上 P5 待拍，顺序不同使「直接删一处」不成立 | 待核 |
| S03-03 | 多路 | `src/ui/_windows/_controllers/__init__.py:25-31` 与 `:42` | 「哪些控制器只拿 GUI 引用」由 `_CONTROLLER_CLASSES` 元组与另一行显式实例化分两处定义，诊断控制器单独成路 | 准则 6：同一族清单只能在一处定义 | 硬 |
| S03-04 | 形状 | `src/ui/_windows/_file_reviews.py:50-51` | `_root(root: object)` 对本体自己经信号送来的 root 做 `isinstance(root, Path)` 兜底 | 准则 8：包内自发对象不再做类型兜底（卡 9 已列同坐标） | 硬 |
| S03-05 | 形状 | `src/ui/_bridge/_mediator.py:19,20-22,23,29-31,32-34,44-46,47-49,53-55,56-58,63` | 十路信号的载荷声明成 `object`（ConfigRef、Path\|None、ProbeRecord 字典、进度帧、错误字典、退出源窗），消费方取到的都是无类型值 | 准则 8：同一进程内自造载荷不该逼消费方再校验（另见第四节第 4 条：Qt 信号对类型有限制，可能只能写 `object`） | 待核 |
| S03-06 | 形状 | `src/ui/_windows/_controllers/_settings.py:94-112`、`_source_probe.py:147,161`、`_main_window.py:213,225` | 消费方对上游载荷再做 `isinstance(errors, dict)`、`isinstance(record, ProbeRecord)`、`isinstance(outcomes, tuple)` 兜底；`show_file_update`／`show_file_resolve` 仍以 `root: object` 下传 | 准则 8：同上，兜底只应加在外来输入处 | 待核 |
| S03-07 | 边界 | `src/bootstrap/_slot.py:23`（使用于 `:217-218`） | `_GUI_MODULES = ("ui._windows", "ui._bridge")` 由包外的 bootstrap 经 `importlib.import_module` 直接导入 ui 的两个私有子包，绕过 `ui` 门面 | 准则 2／`docs/coding-style-details.md`「包外从门面取 `_` 名算违规」；这是启动期预热刻意绕门面，是否属例外待判 | 待核 |
| S03-08 | 孤儿 | `src/ui/_bridge/_mediator.py:23`（读方 `src/bot/_main.py:167-168`、`src/bot/_managers/_manager.py:136`） | `config_sources_verified` 全仓无 `.emit` 发端，只有连接与处理；生产代码里是「只有读方没有写方」 | 准则 3：接上发端或删读方（`cleanup-ledger-2026-12-05.md` §二点七 已记此信号删／补发端待拍） | 硬 |
| S03-09 | 孤儿 | `src/ui/_windows/_controllers/_verify.py:57` | `VerifyCoordinator.start_round()` 生产代码零调用，唯一调用方是 `devtools/tests/test_connectivity_check.py:883,896,914` | 准则 3：用例不算消费方，留作测试钩子需明说，否则删 | 硬 |
| S03-10 | 孤儿 | `src/ui/_bridge/_signal.py:17,29,35-40` | `_SafeSignalInstance.disconnect(tag)` 及其 `_slots` 簿记只服务 `devtools/tests/*` 的按 tag 摘连接，生产代码无一处按 tag 摘除 | 准则 3：只为用例服务的簿记与入口按本判据应删或接生产读方 | 待核 |
| S03-11 | 多路 | `src/ui/_windows/_controllers/_base.py:43`、`src/ui/_windows/_main_window.py:129,166` | 按钮 id 的 `f"btn_{…}"` 约定在三处各自拼装（控制器属性、工具栏装配、关窗直接拼 SHUTDOWN） | 准则 10／准则 11：按钮键只在一处定义、消费方直连 | 待核 |

## 三、卡与现码不符

1. 卡 9「公开面」Ticker 条（`docs/package-cards-2026-12-08.md:402`）写「只被包内 `src/ui/_windows/_link_watcher.py:15` 经子门面取用」。现码 `Ticker` 共 9 处取用：`_windows/_link_watcher.py:15`、`_windows/_main_window.py:31`、`_windows/_controllers/_settings.py:28`、`_windows/_controllers/_shutdown.py:19`、`_dialogs/_check.py:22`、`_dialogs/_table.py:19`、`_dialogs/_wait.py:14`、`_guide/_launch.py:23`、`_guide/_platform.py:25`。结论「包内件」仍成立，但消费面被写窄。
2. 卡 9 违例预判（`:412`）写「五路信号把 `ConfigRef` 与 `Path | None` 声明成 `object`」，只给四段坐标 `29-31,32-34,53-55,56-58`。现码 `object` 载荷信号是十路，位置为 `_mediator.py:19,20-22,23,29-31,32-34,44-46,47-49,53-55,56-58,63`；卡的「五路」与枚举都不完整。
3. 卡 9「谁注入它」（`:379`）写 `ui` 门面由 bot 取件，未提 bootstrap 经 `_slot.py:23` 直接导入 `ui._windows`／`ui._bridge` 两个私有子包。卡 1 虽点名 `_GUI_MODULES`，卡 9 的注入口径漏了这条非门面入口。

## 四、判法缺口

1. 准则 7（单例／全局桶）在五类里没有落点，本块两处模块级可变桶无处归类：`src/ui/_font.py:21` `_FAMILY_CACHE`（只增不清、无清空出口）、`src/ui/_windows/_controllers/_threads.py:11` `_ORPHANS`（靠 `finished` 自弃，无整体清空）。是否算违例需补一条类别或归到某类。
2. 协调器跨类直连宿主私有字段不属「边界混」三种定义：`src/ui/_windows/_controllers/_save.py:66,137,170-171,177,186-189,194-195,209,216,225,233`、`src/ui/_windows/_controllers/_verify.py:70,74-75,130,136-137,158,193`、`_source_probe.py:107,136,157,230` 均以 `self._host._panel/_verify/_save/_probe/_config_ready` 直取私有成员。判据未覆盖此写法。
3. 自建联合类型靠 `isinstance` 分派与准则 8 有张力：`src/ui/_windows/_file_reviews.py:97` `isinstance(review, _ContentReview)` 用来区分本包自己构造的两种复核记录，属必需判别还是应删兜底，判据未给口径。
4. Qt 信号载荷的类型表达无处判：`SafeSignal(*types)` 把类型透传给 `PySide6.Signal`，`Path | None`、`ConfigRef` 不能直接作信号参数，故只能写 `object`（`_bridge/_signal.py:53`、`_bridge/_mediator.py` 多处）。准则 6／8 未说明这种情况下消费方校验是否算违例。
5. 「包外取私有名」的定义只覆盖「从门面取 `_` 符号」，未覆盖 bootstrap 这种「按私有模块路径字符串导入子包」的写法（`src/bootstrap/_slot.py:23,217-218`）。
6. 惰性门面的两份手工名表无判据管同步：`src/ui/__init__.py:9-25` 的 `_SYMBOL_MODULES`（运行期 15 键）与 `:27-48` 的 `TYPE_CHECKING` 影子导入（同 15 名）各写一遍，加键漏改任一处即出现类型面与运行面不一致；细则只说「惰性表即出口集」，未说这两份如何保持同源。

## 五、未读与没判

- 未读：无（本块 28 个文件全读）。
- 没判：
  - 三只协调器 `SaveCoordinator`／`VerifyCoordinator`／`SourceProbeCoordinator` 拆成三文件是否过度（无对应判据）。
  - `VerifyCoordinator.start_round`（S03-09）究竟是有意留的测试钩子还是漏了生产调用方，需作者意图。
  - `_font._FAMILY_CACHE`（第四节第 1 条判法缺口）是否真需清空出口，还是字体缓存本就进程级一次性。
  - `_threads._ORPHANS` 是否算准则 7 的全局桶（有自弃出口，可能合规）。
  - `SafeSignal`／`TextHandler`／`_LogSignal` 等私有模块内公开名仅包内用是否应降 `_`（扫描器已覆盖，不重复判）。

## 六、自证

- 扫了 `src/ui/_windows`（含 `_controllers`）、`src/ui/_bridge`、`src/ui/_lifecycle`、`src/ui/__init__.py`、`src/ui/_font.py`，共 28 个 .py、2520 行；`find` 与 `wc -l` 两路对账一致。
- 违例 11 条：硬 4（S03-03、S03-04、S03-08、S03-09），待核 7。
- 卡与现码不符 3 条；判法缺口 6 条；没判 5 项。
- 本块最脏的是 `src/ui/_bridge/_mediator.py` 一带：十路信号全声明成 `object`，一路（`config_sources_verified`）还没有发端，消费方被迫连环 `isinstance`，形状／孤儿／判法缺口三样都压在它身上。
- 确认零代码改动，只写了本报告一个文件。
