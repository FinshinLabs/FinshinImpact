# 开发手册

面向贡献者与维护者，用户侧安装与更新见 [README.md](../README.md)，发布操作见 [发布工作流](release-workflow.md)，构建见 [打包教程](packaging.md)。
代码风格、静态检查、回归用例与文案分别见 [代码规范](coding-style.md)、[规范扫描器](style-checker.md)、[测试](testing.md) 与 [写作规范](writing-style.md)，实测约束与踩坑见 [工程经验](lessons/README.md)。
写插件见 [开发手册（插件作者）](development-plugin.md)，写平台适配器见 [开发手册（适配器作者）](development-adapter.md)。

## 环境搭建

1. 安装 `Python 3.11+`（勾选 Add to PATH）。
2. 克隆本仓库：`git clone <地址>`，装载根与接口包两棵不在版本库里，按 [挂载子仓](#挂载子仓) 自己 clone 进去。
3. 在项目根创建虚拟环境：`python -m venv .venv`，激活：`.venv\Scripts\activate`。
4. 安装依赖与开发工具：`uv sync --all-packages`，镜像源可自行配置。
5. 启动：`python -m bootstrap`，先弹"选择机器人"，选定或新建实例后出现管理面板。
6. 首次运行点"新建"，平台下拉只列本机装着适配器包的平台，装新的走下拉右侧"管理平台组件"，按提示填凭证即生成 `instances/<身份码>/`，启动后按配置向导填写。
7. 实例目录含 `config/`（`config.toml`、宿主迁移备份 `.bak`、插件配置备份 `backups/`、文件型配置项目录与 `pending.json`）、`profile.json`（凭证、主人 id、插件启用集与目录指纹）、`data/<插件>/`、`data/media/`（取图缓存）、`db/`（`bot.db` 与 `backups/`）、`logs/`，整体不进版本库。
8. 凭证存 `profile.json`，不进配置面板，改凭证走选实例窗的编辑入口。
9. 身份码经环境变量 `FINSHINIMPACT_PROFILE` 传递，选窗在任何业务模块 import 前写入，发布包手动运行 `runtime\python.exe main.py` 也会先弹选择窗。
10. `config/config.toml` 由本体按来源与配置项身份读写。文件型配置项的主文件、生效存档与模板戳放在 `config/<来源.段.键>/`。旧实例位置由迁移脚本读取，运行期不回落旧位置。

## 挂载子仓

开发只在克隆出来的的仓库里做，发布物没有工具配置、用例树与 `.git`。

- 挂载点：平台适配器 `finshin/adapter/<平台码>`，接口包 `finshin/sdk`，分发名与导入名由 `[project].name` 派生，连字符换下划线。
- 适配器仓 [`FinshinAdapterTG`](https://github.com/FinshinLabs/FinshinAdapterTG)，接口包仓 [`FinshinSDK`](https://github.com/FinshinLabs/FinshinSDK)。
- 适配器留空壳时装载侧跳过，接口包缺位时本体 import 失败。
- 闸门由 `devtools/subrepos.py` 按 `package-dir` 动态发现挂载子仓，并把子仓源码目录一并交给规范扫描。

1. 挂载：`git clone <子仓地址> <挂载点>`。
2. 日常改动在挂载点提交，推送跑 `git -C <挂载点> push origin main`，只推子仓自己那笔。
3. 改完跑 `.venv\Scripts\uv.exe sync --all-packages --reinstall-package <分发名>`，普通 sync 不重装子仓。
4. 面板与运行时读环境里那只包，不重跑这步，版本号与行为还是旧源码。
5. 更新跑 `git -C <挂载点> pull`，主仓 pull 不带动子仓，摘掉时连目录删除。
6. 主仓不记子仓提交号，版本对齐看各自声明的版本号。

## 迁移

宿主迁移树分两处：版本目录在 `src/migration/`，执行器、TOML 渲染与门面在 `src/system/_migration_runner/`。对外入口仍是 `system.run_all`、`run_instance`、`run_database`，另有插件配置与私有库的 `run_plugin_config`、`run_plugin_database`。适配器只走 `run_plugin_config`。

- 插件与适配器各有自己的 `src/migration/` 登记表与版本目录，宿主不代写。配置迁移在宿主 `run_instance` 之后、装配之前按启用集跑，适配器只跑当前平台那一只。

- `src/migration/__init__.py` 是登记表，只列 `VERSIONS` 元组，顺序即执行顺序，登记串与目录名逐字一致。
- 点号目录不能按包名导入，加载器按文件路径把版本目录接成包（`spec_from_file_location` 带 `submodule_search_locations`），门面与相对导入照常。
- 迁移形状从 `finshin_sdk.migration` 取。每个版本目录一个 `__init__.py` 门面，内部脚本按功能取名。门面交 `MIGRATIONS`（配置与文件计划）、`ROOT_FILE_MIGRATIONS`（复杂配置与根档案脚本）与 `DATABASE_MIGRATIONS`（只含删除声明的 `DbPlan`），缺省空元组。根档案脚本交 `matches(instance)` 与 `apply(instance)`，后者回「有没有动成」与逐条说明。
- 计划条目是 `ConfigChange` 与 `PathChange`。`ConfigChange` 按 `before`／`after` 地址判改名、删除或补值。改名只许同级，目标已有非空键与段优先，键名目标为空时由旧值补，说明子表随段整块走，目标已有说明子表时以目标为准。补值只碰缺值或空值，可按目标段的键加 `requires_present`／`requires_absent` 条件。`notes` 与 `id` 是保留名。复杂段合并与自定义逻辑仍写根档案脚本。
- 执行顺序：计划 → 根档案脚本 → 配置写回，库结构另行。不设版本账本。
- 计划里的文件搬移（`PathChange`）先整份预检，同名不同内容交 Windows 三键框：是＝备份后覆盖，否＝保留新件，取消或关窗＝停下启动。备份从 `.bak` 起按 `.bak.1` 顺延。路径只许实例内相对写法，绝对路径、盘符、反斜杠与 `..` 即整份停下。
- 对象是实例目录、`config.toml` 与实例库。配置写回前留 `config/config.toml.bak`，已有则保留首次那份。库结构先探声明目标，一个都不在即不备份、不删，直接按最新建表语句补表。有则整库备份到 `db/backups/`，按版本顺序一版一个事务，失败回滚。收尾按最新建表语句补表，建表归主仓数据层，插件私有库另归插件开库脚本。
- 宿主计划形状不合规只跳过该实例，插件配置计划形状不合规按该只失败处理。冲突按停或覆盖前备份失败即停启动。根档案脚本单支出错这份实例整份停下，不再写回 `config.toml`，已写出的 `profile.json` 与已搬文件不回滚。库结构出错即停，此前版本各自提交，启动随之中断。
- 发布启动器用 `run_all` 扫全部实例。源码直跑由 `src/bootstrap/_slot.py` 抢到实例锁后补本实例。两处都注入原生三键询问回调，正文共用 `MigrationMessage`。
- 插件与适配器的配置迁移只按版本里的 `MIGRATIONS` 计划改表、搬文件。插件库迁移只读 `DATABASE_MIGRATIONS` 删除声明，适配器只跑配置迁移。配置与库迁移各记一笔每进程成败，配置失败即拦住该只的库迁移。
- 插件私有库与配置迁移的写法见 [开发手册（插件作者）](development-plugin.md#私有库与迁移)。

## 新增规范扫描分节

1. 先在 [代码规范细则](coding-style-details.md) 写条文，写明判据与后果。总纲只补动手顺序与文档地图。
2. 在 `devtools/_style_checks/` 新建模块，默认只依赖 `_common` 与 `_shared`。仓形状分节可另用 `devtools/subrepos.py` 与接口包领域常量。单文件检查导出 `check(files)`，跨模块检查导出 `check(files, graph)`。
3. 在 `_common.py` 的 `SECTION_SCOPES` 加同名项并标归属，`SECTIONS` 由它派生，单文件检查进 `_registry.py` 的 `_FILE_CHECKS`，导入图检查在 `run_checks` 里单独调用。
4. 在 `devtools/tests/test_style_checker_meta.py` 的 `_SAMPLES` 补样本，要求见 [加用例的判据](testing.md#加用例的判据)。
5. 跑 `python devtools\check_coding_style.py devtools` 自查，再跑 `python -m pytest devtools/tests/test_style_checker_meta.py`。

## 更新方式

- **"版本变化"按钮**：点开先拉全部 release，用最新一版 tag 与本机版本比对，有新版先提示一句，再照常打开全版本清单，旧版本照样能翻，比对不当场更新，升级由启动器完成。
- **开发版**：手动拉取新代码（`git pull` 或下载源码覆盖），依赖有变动时重跑 [环境搭建](#环境搭建) 的 `uv sync --all-packages`。
- **打包版**：启动器每次拉起主程序前自动比对版本，弹窗确认后下载升级，用户配置、数据与日志一律保留。
  - 启动器本体随升级当场更换，换壳机制见 [升级换源码与启动器](packaging.md#升级换源码与启动器)。
  - 接口包版本由 `pyproject.toml` 的 `sdk-version` 钉住，升级程序才换到新版，启动器按本机记录核对，缺这一版或指纹不符时重取。
  - 各版本走自动升级还是手动整包，见 [旧版迁移](../README.md#旧版迁移)。

## 从 dev4 及更早的写法改过来

1. 模块属性 `spec` 那套改在 `__init__.py` 里写一只 `BasePlugin` 子类，一只模块只准有一只。
2. 领域词表从 `core.domain` 搬进 `finshin_sdk.domain`，归一快照从 `core.dto` 搬进 `finshin_sdk.dto`，`HandlerContext` 与 `CapabilityCall` 从 `finshin_sdk.contracts` 取。
3. `PluginRoute` → `MessageRoute`、`PluginPredicate` → `RouteMatcher`、`PluginBackground` → `BackgroundLoop`、`TaskHandler` → `QueuedAction`、`timings` → `subscriptions`（`EventSubscription(时机, 覆盖项, 协程)`）、`PluginTimingRun` → `MomentRun`，`PluginSpec` 删除。
4. 内置对话动作名由 `chat` 改成 `ai.chat`。
5. 接口包撤掉 `ContentDTO` 的 `file_token` 与 `origin_ref`、`AdapterFieldSpec.default`、`BoundCommand.value_of`、`PrincipalRepository.find_by_key`，用到哪改哪。
6. 适配器声明从 `adapter.toml` 搬进 `pyproject.toml`，旧 TOML 插件标题、说明、资源与帮助搬进 `declaration.py`，依赖搬进同目录 `pyproject.toml`。
7. 外部插件名从同目录 `pyproject.toml` 的 `[project].name` 读取，必须写成 `finshin-plugin-<目录名>`，`dependencies` 写明 `finshin-sdk` 区间，缺行或本机不在区间即不加载。
8. 外部插件入口文件由 `plugin.py` 改名 `entry.py`，仍用 `plugin.py` 的插件不会装载。
