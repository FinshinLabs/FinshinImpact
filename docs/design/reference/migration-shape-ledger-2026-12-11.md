# 迁移操作形状讨论账（2026-12-11）

口径：迁移声明化已落码，现行结论见 [`conclusions.md`](../conclusions.md) 第 8 节；本文只作 2026-12-11 讨论与已核现码快照的来历。

## 一、本账怎么用

- 已定项写“已拍”，附拍板日期与落点。
- 未定项写“待拍”，一次只把一项摆给用户拍。
- 施工看当时的交接档（已归档，不在本分支内）；旧设计档 `migration-declaration-2026-12-11.md` 已作废，只作来历，第六节留冲突清单。
- 盘面事实以文件与行号为准，不凭记忆。

## 二、已核现码（2026-12-11 施工前快照）

### 2.1 配置

- SDK 旧出口：`finshin/sdk/src/contracts/_migration.py` 58–90 行定义 `ConfigAddress(source, section, key)` 与 `FillConfig`／`MoveConfig`／`DropConfig`；93–112 行是 `load_version_modules`。
- 宿主旧执行：`src/system/_migration_runner/_runner.py` 25–32 行从 `finshin_sdk.contracts` 取旧类型；477–520 行校验旧三型；523–659 行按类型执行填／搬／删。`_fill` 会在来源块或段缺时新建（568–595 行），与 AI 补默认值只补旧段的要求不同。
- 宿主配置路径：`_migration_plan` 只收集宿主 `CONFIG_MIGRATIONS` 与根脚本（433–450 行）；宿主“文档没变就返回”在 228 行。
- 插件配置路径：360–415 行只收同步 `matches(instance)`／`apply(instance)` 模块；文档没变提前返回在 388 行。
- AI 现脚本：`finshin/bundled/ai/src/migration/0.1.0/_ai_layout.py` 66–82 行补默认值；85–104 行来源改名并合并；125–154 行段名与键名映射、删 `temperature`、说明子表随段；157–189 行人设三件搬家与空目录删除。
- TG 现脚本：`finshin/adapter/tg/src/migration/0.4.0/_proxy_keys.py` 45–58 行按映射换键，新键已有值保留新值，说明子表不动。
- 说明子表真实形状：`src/utils/config/_io.py` 253–263 行把段表里的 `notes` 子表摘出，说明是段内嵌表，不是顶层独立段。
- 宿主 dev10：`src/migration/1.0.0.alpha.7.dev10/__init__.py` 20 行宿主 `CONFIG_MIGRATIONS` 交旧声明空元组；22–30 行三支根脚本与两支库脚本。
- 插件与适配器版本门面：AI `finshin/bundled/ai/src/migration/0.1.0/__init__.py` 10 行、TG `finshin/adapter/tg/src/migration/0.4.0/__init__.py` 10 行，均交模块元组。

### 2.2 文件

- 根数据区脚本 `src/migration/1.0.0.alpha.7.dev10/_data_layout.py` 90–120 行搬单件，同内容删旧重复件、异内容留旧件、单件失败继续；127–133 行只删空目录。
- AI 人设：`_ai_layout.py` 157–189 行只搬三件，目标已有则留旧件，最后 `rmdir` 旧空目录；`rmdir` 在 try 外。

### 2.3 库结构

- `src/migration/1.0.0.alpha.7.dev10/_db_drop_surplus.py` 17–37 行要删 12 个列、3 个索引，还要删 `schema_version` 旧账本表（49–65 行）。
- `src/migration/1.0.0.alpha.7.dev10/_db_drop_legacy_tables.py` 12–17 行要按顺序删 4 张旧表。
- 现插件侧没有库迁移目录；宿主库脚本 async，插件库脚本 sync。

### 2.4 历史核对（2026-12-11）

- 旧 AI 迁移在 `src/system/migrations/_0002_ai_layout.py`（提交 `5be01b4c`）对每个段套同一张 `_KEYS`，`waiting→check_interval` 不区分段。
- 同一提交的旧测试 `test_renames_ai_and_moves_owner` 写的是来源块 `plugin.AI` 下的 `[source.data] waiting = 1.5`，断言落到 `plugin.ai.data.check_interval`；`[source.chore]` 只有 `owner`／`triggers`。dev8 实档把 `waiting` 写在 `core.data`，先由宿主 `_old_layout` 搬进 `plugin.AI.data`，再在 AI 计划里改名。现 AI 测试的 `chore.waiting → chat.check_interval` 与历史不符。
- 旧 dev8 测试 `test_dev8_defaults_fill_the_gap` 的 `temperature` 只写在 `[source.model]`；dev9 的 `temperature` 已固定在代码里，不是配置键。历史里没有 chat／data 的 `temperature`。
- 旧脚本说明行写“取 dev8 默认值”，但旧测试只断言值、不断言文案；现 AI 测试断言“dev8”是后来加的。
- SDK 0.3.0 没有 `contracts/_migration.py`；旧三型与加载入口是 0.4.0 未发内容，0.4.0 无 tag。
- 上一轮迁移改造四仓同日提交：SDK `119aac8`、AI `deffcd2`、TG `069294a`、宿主 `c9ed2404`；四仓当前都干净、未推。

## 三、判断：压成一个行不行

### 3.1 配置：行，但有两个硬点

- **行**：改来源名、改段名、改键名、删键、增键，可以压成一个 `ConfigChange`。`before` 与 `after` 都非空即改，只有 `before` 即删，只有 `after` 即增；层级由地址已填到哪一段判断，不需要另存模式。
- **硬点一：点号数量不能当层级。** 现来源 `id` 带点：`plugin.ai`、`adapter.tg`、`plugin.AI` 都自带点。`plugin.ai.api.url` 有三个点，但来源 `plugin.ai` 已占一个；`plugin.ai` 单来源名有一个点。按总点数判断会把来源、段、键算乱。必须用结构化地址 `(source, section, key)`，缺的段／键用 `None`。
- **硬点二：增的“值”不在地址里。** 改名／删除只搬位置或删位置；增键要写值。压成一个操作时得留 `value` 字段，且“补旧段默认值”是“同一条件下补多个键”，要允许 `after` 指向段、`value` 交一张键值表，条件对段内多个键一起判。否则 AI 的两项默认值写成两条独立增键，第一条补完 `base_url` 后，第二条再判“两键都缺”会失败。
- **不能省的语义分支**：来源／段改名要合并整块，新值优先，说明子表随段走；键改名只搬一个值，不碰说明子表；三者数据形状可以一样，执行仍按层级分派，不是同一个函数完全不分支。

#### 3.1.1 去掉两项条件会怎样（2026-12-11 记）

前提：仍按“只补缺键、不覆盖已有键”，只是不判 `api_key` 与两个默认键。默认值是地址 `https://maas.qianwenaiapi.com/compatible-mode/v1`、模型 `qwen3.7-flash`。

| 旧段现状 | 现规则 | 无条件补 | 后果 |
| :--- | :--- | :--- | :--- |
| `api_key = ""`，无地址无模型 | 不补 | 地址、模型都补 | 未配置的实例看起来已有地址与模型；用户只填密钥时，请求会发到默认地址 |
| `api_key` 非空，地址是用户自己的，模型缺 | 不补 | 补默认模型 | 用户代理拿到默认模型，可能不存在或不是用户想要的 |
| `api_key` 非空，模型是用户自己的，地址缺 | 不补 | 补默认地址 | 用户的密钥与模型会发到默认地址，不是用户选的接口方 |
| `api_key` 非空，地址、模型都缺 | 补两项 | 补两项 | 相同，这是 dev8 兼容要救的那一档 |
| `api_key` 非空，地址为空串，模型缺 | 不补 | 补默认模型 | 空地址配默认模型，仍不成对；若把空串也当缺而覆盖，还会擦掉用户主动清空的值 |

结论：`requires_present` 拦“没密钥也补”，`requires_absent` 拦“用户已管了其中一项，还硬配另一项默认值”。`before`／`after` 只决定“改哪里、是改／删／增”，不决定“这组默认值该不该成对注入”。

2026-12-11 已拍：空值算 `absent`，`requires_present` 与 `requires_absent` 对同一个键正好互斥。按此口径，上表第五行不再是“不补”：`api_key` 非空、地址为空串、模型缺时，判地址与模型都 `absent`，两项默认值一起补，空地址会被默认地址替换。这是“空即未配”的明确选择，不再保留“键在但空”的第三种状态。

### 3.2 文件：可以单独一个，但空目录删除要归进去

- 搬文件＝前后都非空；删文件＝前非空后空；增文件＝前空后非空。形状与配置同构，但执行是磁盘 I/O，另有同内容／异内容冲突与单件失败继续，不能和内存里的配置合并成一条无分支执行路。
- 空目录删除不必另开形状：把“删”定义为“文件就删；目录只在空时删，非空跳过”，`persona` 旧空目录就能用同一条删除表达。
- 增文件现在没有真实需求；要开口得带内容来源，不能只给空路径。建议本轮只开搬与删，增等真实需求再开。

### 3.3 库结构：能压，但“删列”一个不够

- 现宿主库脚本不只删列：还删旧账本表与三个旧索引。一个库操作若只认 `(表, 列)`，会漏掉表和索引；要压成一个，地址必须带对象种类（表／列／索引）。
- 库执行与配置、文件都不同：连接、事务、备份、async／sync 两条路。压成同一种数据形状可以，压成同一个执行器不行。
- 现宿主侧是两支库脚本；插件侧现无库迁移，但外部插件可能有任意 DDL 脚本。压成只认地址的删除族会把建表能力挤出迁移。
- 2026-12-11 定案：建表／补表不归迁移，归主仓 `apply_schema` 与子仓自己的建库脚本；迁移只留删除。宿主与插件库因此同交 `DbChange(target)`，不再保留“插件库脚本”这一支。代价是外部插件旧库脚本不能建表／改表／回填，要按新形状改；SDK 0.4.0 未发，窗口还在。

### 3.4 配置和文件并成一族：可行但不推荐先做

- 概念上文件也是配置；形状上可用一个带标签的地址联合（配置地址或文件路径）压成一个操作。
- 执行上两者差得远：配置改内存并最后写回一次；文件当场动盘，同内容删旧、异内容留旧、单件失败继续。并成一族不会减少校验与执行分叉，只减少一个类名，反而让每条操作都带用不上的字段。
- 建议配置、文件各一族，但用同一套“前后地址＋空侧推断”的写法；库另说。

## 四、目标形状（已拍）

### 4.1 配置族

```python
@dataclass(frozen=True, slots=True)
class ConfigAddress:
    source: str
    section: str | None = None
    key: str | None = None

@dataclass(frozen=True, slots=True)
class ConfigChange:
    before: ConfigAddress | None
    after: ConfigAddress | None
    value: Any = None
    requires_present: tuple[str, ...] = ()
    requires_absent: tuple[str, ...] = ()

MigrationPlan = tuple[ConfigChange | PathChange, ...]
```

- 版本门面交 `MIGRATIONS: MigrationPlan`；一项一条，顺序即执行顺序，配置与文件仍各用各的类型。宿主根文件脚本仍单独走 `ROOT_FILE_MIGRATIONS`，不进本计划。

模式推断：

- `before` 与 `after` 都非空：改名。层级必须相同；段／键级要求来源相同；来源级允许换来源并合并。
- `before` 非空、`after` 为空：删除。本轮只开键级删除；来源／段删除不开口。
- `before` 为空、`after` 非空：增／补。本轮只开“已存在的来源块与段内补键”：`after` 指向键就补一键，指向段就按 `value` 表补多键；不新建来源或段。
- `value`：改名／删除必须为空；增／补必须非空。键级增是单值；段级补是键值表。TOML 写不出 `None`，所以 `None` 不当作合法新增值。
- 条件只用于增／补，键名相对 `after` 所指段；段级补在写任何键之前整组判一次。
- 条件只看“存在性”：`present`＝键在且值非空，`absent`＝键缺或值为空；同一个键不能同时出现在两张表。空值口径建议定为缺失、`None`、纯空白字符串、空列表、空表；`0` 与 `False` 算有值。
- 增／补的值本身也必须非空，否则写下去仍是 `absent`，下次还会再补一遍；本轮默认值都是非空字符串。
- `notes` 与 `id` 是保留名：不能作为段名、键名，也不能出现在改名映射、删除键、补值表或条件里。
- 说明子表随来源／段合并整块走，键级改名／删除跳过 `notes`；目标段已有 `notes` 保留新的；合并后空 `notes` 清掉；键级操作不单独清空 `notes`。
- 地址形状：`source` 非空；`section` 可空；`key` 非空时 `section` 必须非空。空串、纯空白、`notes`、`id` 不是合法段名／键名。
- 键级改名：同来源、同段，前后键都非空；目标键已存在时保留目标值并删旧键；目标键不能是 `notes`／`id`。
- 段级改名：同来源；目标段不存在即整段搬走，已存在即合并，目标段同名键优先；`notes` 整块随段，目标段已有 `notes` 优先。
- 来源级改名：可跨来源合并；目标来源同名键优先，`notes` 整块随来源，目标来源已有 `notes` 优先；合并后空 `notes` 清掉。
- 补：`after` 指键时只补该键，指段时按 `value` 表补多键；只补当前缺失／空值，不覆盖已有非空值；来源或段不存在即整条不命中，不新建。
- 条件只服务补；键名相对 `after` 段；段级补写任何键前整组判一次；同一个键不能同时在两张条件表。
- 版本内按 `MIGRATIONS` 元组顺序，版本间按 `VERSIONS` 元组顺序；条目只认 `ConfigChange` 与 `PathChange`，其它类型整份停。

### 4.2 文件族

```python
@dataclass(frozen=True, slots=True)
class PathChange:
    before: str | None
    after: str | None
```

- 前后都非空：搬文件；目标不存在复制核数后删旧，同内容按字节比对后删旧重复件；异内容不自动取舍，启动器弹 Windows 原生三键窗：是＝用旧文件覆盖（现有目标先留 `.bak`，重名顺延 `.bak.1`、`.bak.2`），否＝保留新位置文件并删除旧件（不再搬、不留后缀副本），取消／关闭＝停止本次启动。所有文件搬移先整体预检，任一冲突选停即整份不落盘。
- 覆盖前备份失败即停止本次启动，不覆盖；其余单件失败记一句继续。动作只认文件，目录只在删除时空目录才删。
- 问人动作由宿主执行器收一个 `resolve_conflict` 回调，启动器／引导层注入原生弹窗，插件包仍只交声明。回调收实例名、迁移账键、旧路径、新路径，回 `KEEP_NEW`／`OVERWRITE`／`ABORT`；没有注入回调时遇异内容冲突按 `ABORT` 处理，不静默选。交互面固定 Windows 原生弹窗，不走控制台菜单：发布包启动器编译为无控制台，迁移发生在控制台分配之前。
- 宿主执行器提供统一 `apply_plan(instance, plan, report, resolve_conflict)`，宿主配置与插件配置共用；子仓用例直接执行计划并注入假 resolver，不复制执行逻辑。
- 前非空后空：删；路径是文件就删，是空目录就删，非空目录跳过。
- 前空后非空：增；本轮不开口，等真实内容来源再定。
- 单件失败记一句继续；路径加载时词法校验，绝对路径、盘符、`..`、反斜杠、空串整份停。

### 4.3 库族（只定本族，config／file 不动）

```python
from typing import Literal

@dataclass(frozen=True, slots=True)
class DbTarget:
    kind: Literal["table", "column", "index"]
    name: str
    table: str | None = None   # 仅 column 用

@dataclass(frozen=True, slots=True)
class DbChange:
    target: DbTarget

DbPlan = tuple[DbChange, ...]
```

- 现宿主动作全是删除：旧账本表、3 个旧索引、12 个废弃列、4 张旧表，共 20 条。只留 `target`，不造永远为空的 `after`；增／改表等真实需求再开。
- 顺序即执行顺序：`schema_version` 表 → 3 索引 → 12 列 → 4 旧表（子表先、`session` 后）。
- 地址校验：`kind` 只认三种；`table` 只在 column 用；标识符只认 `[A-Za-z_][A-Za-z0-9_]*`，空串与带引号／空白／分号整份停。
- 执行：先探针查任一 target 在不在；不在即不备份、不删，直接按最新建表语句补表。有则整份备份后按版本计划跑，一个版本一个事务；失败不提交，关闭回滚；收尾仍 `apply_schema`。
- 宿主与插件库门面都交 `DATABASE_MIGRATIONS: tuple[DbChange, ...]`；建表／补表不归迁移，归主仓 `apply_schema` 与子仓自己的建库脚本。
- 2026-12-11 用户指正：只定 DB 形状，已拍的 config／file 不回改；DB 动作只留删除，旧数据不搬。撤编号／撤迁移只指 DB 层：DB 不设 `schema_version`，不再留两支库脚本；版本目录 `VERSIONS` 仍管执行顺序。

## 五、覆盖表

| 现动作 | 压成后 | 备注 |
| :--- | :--- | :--- |
| AI 补 dev8 两项 | `ConfigChange(None, (old, "model"), value={...}, 两条件)` | 段级补，整组判一次；补在旧 model，value 用旧键 `base_url`／`model`，条件 `api_key` 在、`base_url`／`model` 缺；报告用通用“补默认值”，不加文案字段 |
| AI `model`→`api` | `ConfigChange((old,"model"), (old,"api"))` | 段级改名，说明随段 |
| AI `chore`→`chat` | `ConfigChange((old,"chore"), (old,"chat"))` | 同上 |
| AI 旧键改新名 | 每个键一条 `ConfigChange((old,sec,oldkey),(old,sec,newkey))` | api 4 条 + data 1 条；chat 不写；data 这项在 `plugin.AI.data`（dev8 的 `core.data` 先由宿主搬入）；先键改，后段／来源改名 |
| AI 删 `temperature` | `ConfigChange((old,"model","temperature"), None)` | 只旧 model 段（改名后即 api）；chat／data 不删 |
| AI `plugin.AI`→`plugin.ai` | `ConfigChange((old,), (new,))` | 来源级合并，新值优先 |
| AI 人设三件 | 三条 `PathChange(old,new)` | 目标已有同内容删旧；异内容弹原生三键窗，按人拍的覆盖／保留删旧／停止启动 |
| AI 删空 `persona` | `PathChange("persona", None)` | 目录空才删 |
| TG 代理两键 | 两条 `ConfigChange` | 说明子表不碰 |
| 宿主根脚本 | 不转计划 | `_old_layout`／`_owner`／`_data_layout` 仍脚本 |
| 宿主库脚本 | 20 条 `DbChange(target)` | 表／索引／列同族，只删 |
| 插件库脚本 | 也交 `DbChange(target)` | 只删；建表归子仓建库脚本 |

AI 计划顺序：补默认值（旧 model，旧键）→ 键改名（api 四项 + data 一项）→ 删 temperature（旧 model）→ 段改名 → 来源改名 → 人设三件 `PathChange` → 删空 `persona`。补默认值先落在旧段，后面改名一起搬走，避免“条件看旧键、值写新键”的歧义；文件条目也在这条 `MIGRATIONS` 元组里，执行前先做冲突预检。

## 六、与旧档冲突点

- 旧设计档 `migration-declaration-2026-12-11.md` 描述旧三型与脚本形状，2026-12-12 已标作废，只作来历，施工只按本账。
- 旧档 56、145 行写 `MigrationInstance` 只给宿主脚本、从 `contracts` 取；本次迁进 `finshin_sdk.migration`，插件配置不再收实例。
- 交接档第 16 项状态已回写为“施工中，按本账”；施工计划与窗口安排见第八节。
- 现目录是 `src/migration/` 与 `src/system/_migration_runner/`，不是旧文的 `src/_migration/`。

## 七、待拍账

### 已拍

- 2026-12-11：条件字段只留 `requires_present` 与 `requires_absent`；空值算 `absent`，两键对同一键互斥；`requires_nonempty` 删掉。落点：第四节 4.1、3.1.1。
- 2026-12-11：配置族按单一 `ConfigChange` 定案，不保留三型。用户以“下一条”过。落点：第四节 4.1。
- 2026-12-11：文件族按单一 `PathChange` 单独定案，删除兼空目录，增文件本轮不开。用户回“按推荐”。落点：第四节 4.2、细节拍第 4 条。
- 2026-12-11：库族按单一 `DbChange(target)` 定案，只删；`target` 带 table／column／index；宿主与插件库同形，建表归 data／子仓；旧数据不搬；DB 不设 `schema_version`，单子不带版本号。用户回“那就这样记”。落点：第四节 4.3、结构拍第 3 条。
- 2026-12-11：AI 键改名按真实段键写：api 四项 + `plugin.AI.data.waiting`（dev8 实档在 `core.data`，宿主先搬）；chat 不写。现测试的 `chore.waiting → chat.check_interval` 施工时改为 `data.waiting → data.check_interval`。落点：覆盖表、细节拍第 5 条。
- 2026-12-11：`temperature` 只删旧 model 段；chat／data 不删。落点：覆盖表、细节拍第 6 条。
- 2026-12-11：不给操作加文案字段；迁移报告用通用“补默认值”，dev8 由来留在 CHANGELOG。落点：覆盖表、细节拍第 7 条。
- 2026-12-11：旧三型不留别名；SDK 0.4.0 未发，0.3.0 无迁移文件。落点：细节拍第 8 条。
- 2026-12-11：迁移类型与加载函数搬进 `finshin_sdk.migration`，`contracts` 不再导出旧名，`pyproject.toml` 加包。落点：细节拍第 9 条。
- 2026-12-11：一窗三段（SDK → 宿主 → AI／TG），四仓末了提交，不推。落点：细节拍第 10 条。
- 2026-12-11：同名文件冲突不再静默留旧，改弹 Windows 原生三键窗问人；是＝覆盖（现有目标先留 `.bak`），否＝保留新位置并删除旧件，取消＝停止启动；文件搬移先整体预检，取消即整份不动。落点：第四节 4.2。
- 2026-12-12：版本门面改交单一 `MIGRATIONS` 序列（`ConfigChange`｜`PathChange`），一项一条、顺序执行；不再把配置与文件拆成两套门面字段。落点：第四节 4.1、4.2。
- 2026-12-12：改名／补／删的地址与合并语义按 4.1 收口；文件覆盖备份失败即停；无 resolver 时异内容冲突按停止处理。落点：第四节 4.1、4.2。
- 2026-12-12：宿主提供统一 `apply_plan`，子仓用例注入假 resolver 直接跑计划，不复制执行逻辑。落点：第四节 4.2。
- 2026-12-12：用户纠回切窗口径：维持一窗三段（SDK → 宿主 → AI／TG），不拆四窗、AI／TG 不并行。落点：细节拍第 10 条、第八节。

### 结构拍

1. **配置族是否按单一 `ConfigChange` 定案**：结构化地址、前后空侧推断改／删／增、增带 `value` 与两条件；不保留三型。状态：已拍（2026-12-11）。
2. **文件族是否单独一个 `PathChange`**：前后空侧推断搬／删，删除兼空目录；不与配置并族。状态：已拍（2026-12-11）。
3. **库族形状**：`DbChange(target)` 单一删除，`target` 带 table／column／index；宿主与插件库同形，建表归 data／子仓；DB 不设 `schema_version`，版本目录 `VERSIONS` 仍管执行顺序。状态：已拍（2026-12-11，用户回“那就这样记”）。

### 细节拍

4. 增文件是否本轮开口；开口要带什么内容来源。状态：已拍（2026-12-11）：本轮不开。
5. AI 键改名条数：按真实段键写（api 四项、data 一项），还是逐字保留旧脚本对每段的全映射。历史已核：真实旧键只有 api 四项与 `plugin.AI.data.waiting`（dev8 实档写作 `core.data`，宿主先搬）；现测试 `chore.waiting → chat.check_interval` 与历史不符。状态：已拍（2026-12-11）：按真实段键写；现测试施工时改为 `data.waiting → data.check_interval`。
6. AI `temperature` 只删 api，还是 chat／data 也删。历史已核：旧配置只把 `temperature` 写在 model 段，dev9 起固定在代码里；chat／data 无此键。状态：已拍（2026-12-11）：只删旧 model 段。
7. 配置增／补的说明行是否保留“dev8”字样；保留就要给操作加文案字段。历史已核：旧脚本有这句，旧测试不断言文案，现测试才断言。状态：已拍（2026-12-11）：不加文案字段；迁移报告用通用“补默认值”，dev8 由来留在 CHANGELOG。
8. 旧三型要不要留别名；倾向不留，SDK 0.4.0 未发。历史已核：0.3.0 无该文件，0.4.0 无 tag。状态：已拍（2026-12-11）：不留别名，旧三型整份删。
9. SDK 新包名与旧 `contracts` 迁移名字的删除范围。历史已核：0.4.0 未发，可从 `contracts` 整份搬走。状态：已拍（2026-12-11）：建 `finshin_sdk.migration`，把迁移类型与加载函数整份搬过去，`contracts` 不再导出旧名，`pyproject.toml` 加包。
10. 四仓切窗：一窗三段还是三窗。历史已核：上一轮四仓同日提交。状态：已拍（2026-12-11）：一窗三段（SDK → 宿主 → AI／TG），四仓末了提交，不推。2026-12-12 用户纠回：不拆四窗、AI／TG 不并行；三段同一施工窗串行，每段过三路再进下一段。

## 八、下一步

待拍账清零，2026-12-12 用户已授权施工。施工顺序：一窗三段，同一施工窗串行 SDK → 宿主 → AI／TG；施工窗不写 CHANGELOG。每段收件后由调度窗补该仓 CHANGELOG，再开三路只读审查，验真后才让同一窗进下一段；四仓全部通过后串行提交，不推。施工窗不得改本账，设计变更回调度窗。
