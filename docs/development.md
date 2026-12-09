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
7. 实例目录含 `config/`（`config.toml`、迁移前备份 `.bak`、文件型配置项目录与 `pending.json`）、`profile.json`（凭证、主人 id、插件启用集与目录指纹）、`data/<插件>/`、`db/`（`bot.db` 与 `backups/`）、`logs/`，整体不进版本库。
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
