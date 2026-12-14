# 开发手册

本页介绍源码环境与子仓维护。安装发布包见 [README.md](../README.md)。

| 我想做什么 | 读哪份 |
| --- | --- |
| 搭环境、跑起来、挂载子仓、更新 | [环境搭建](#环境搭建)、[挂载子仓](#挂载子仓)、[更新方式](#更新方式) |
| 写插件或适配器 | [插件作者](development-plugin.md)、[适配器作者](development-adapter.md) |
| 迁移宿主实例、插件或适配器 | [迁移细节](development-migration.md) |
| 构建发布件、生成在线目录、发版 | [打包教程](packaging.md)、[在线目录](packaging.md#在线目录)、[发布工作流](release-workflow.md) |
| 跑用例、加回归 | [测试](testing.md) |
| 查写法、判违规 | [代码规范](coding-style.md)、[细则](coding-style-details.md)、[规范扫描器](style-checker.md)、[新增规范扫描分节](#新增规范扫描分节) |
| 写提交、CHANGELOG 与用户文案 | [写作规范](writing-style.md) |
| 查踩过的坑 | [工程经验](lessons/README.md) |

## 环境搭建

1. 安装 Python 3.11 或更高版本和 `uv`，确保命令行能找到两者。
2. 克隆主仓，按 [挂载子仓](#挂载子仓) 补齐开发依赖。主仓不会自动拉取子仓。
3. 在主仓根目录运行 `uv sync --all-packages`，创建或更新 `.venv`。
4. 运行 `.venv\Scripts\python.exe -m bootstrap`。在 "选择机器人" 窗口中选择实例，或点 "新建"。平台列表只显示已安装的适配器，添加平台用 "管理平台组件"。
5. 按提示填写凭证，启动后完成配置向导。以后改凭证用选择窗口的编辑入口。

实例保存在 `instances/<身份码>/`，不进版本库。`profile.json` 保存凭证、主人 ID 和插件启用集，`config/` 保存配置和文件型正文，`data/`、`db/`、`logs/` 分别存放运行数据、实例库和日志。

## 挂载子仓

子仓是独立仓库，挂载目录不在主仓里。开发环境用子仓源码，发布包里的接口包和插件是 wheel，不含源码。先按 `devtools/pyproject.toml` 的 `[tool.uv.sources]` 核对所需目录，再从主仓根目录执行 `git clone <子仓地址> <挂载点>`。

| 类型 | 挂载点 |
| --- | --- |
| [接口包](https://github.com/FinshinLabs/FinshinSDK) | `finshin/sdk/` |
| 平台适配器 | `finshin/adapter/<平台码>/`，每只一个独立仓 |
| 随包插件 | `finshin/bundled/<短名>/` |
| [示例插件](https://github.com/FinshinLabs/FinshinPluginDemo) | `finshin/plugin/demo/` |
| 外部插件 | `finshin/plugin/<短名>/` |

- 修改或拉取子仓源码后，在主仓根目录执行 `.venv\Scripts\uv.exe sync --all-packages --reinstall-package <分发名>`。分发名取子仓 `pyproject.toml` 的 `[project].name`。普通同步不保证重装，运行时和测例可能仍读到旧包。
- 子仓单独提交和更新。`git -C <挂载点> pull` 只更新该仓，主仓不记录子仓提交号。摘除前确认开发依赖不再指向该目录，并保存子仓改动，再移走目录。
- 挂载目录不受主仓跟踪。检索时显式指定子仓目录，避免遗漏。闸门按 `package-dir` 发现子仓源码，测例收集范围见 [测试](testing.md)。

## 新增规范扫描分节

1. 在 [代码规范细则](coding-style-details.md) 写明判据与后果，总纲只补动手顺序与文档地图。
2. 在 `devtools/_style_checks/` 新建模块，默认只依赖 `_common` 与 `_shared`。仓形状分节可另用 `devtools/subrepos.py` 与接口包领域常量。单文件检查导出 `check(files)`，跨模块检查导出 `check(files, graph)`。
3. 在 `_common.py` 的 `SECTION_SCOPES` 加同名项并标归属，`SECTIONS` 由它派生。单文件检查进 `_registry.py` 的 `_FILE_CHECKS`，导入图检查在 `run_checks` 里单独调用。
4. 在 `devtools/tests/test_style_checker_meta.py` 的 `_SAMPLES` 补样本，要求见 [加用例的判据](testing.md#加用例的判据)。
5. 跑 `python devtools\check_coding_style.py devtools` 自查，再跑 `python -m pytest devtools/tests/test_style_checker_meta.py`。

## 更新方式

- 开发版：在主仓运行 `git pull`。依赖有变动时重新同步环境，子仓另按 [挂载子仓](#挂载子仓) 更新。
- 发布版："版本变化" 只查版本，不执行升级。启动器在启动前检查更新，确认后升级。见 [升级换源码与启动器](packaging.md#升级换源码与启动器) 和 [旧版迁移](../README.md#旧版迁移)。
