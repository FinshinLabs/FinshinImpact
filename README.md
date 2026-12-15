# 🐳 Finshin Impact

[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://docs.python.org/3.11/)
[![License](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![Changelog](https://img.shields.io/badge/changelog-CHANGELOG.md-blue.svg)](CHANGELOG.md)

> 基于 `Python` 的异步机器人，通过适配器接入平台，并提供 `PySide6` 桌面管理面板。
>
> 当前支持平台：[Telegram](https://github.com/FinshinLabs/FinshinAdapterTG)。
>
> *鱼神，启动！*
>
> **仅限 `Windows` 用户使用。**

升级前请先查看 [旧版迁移](#旧版迁移)，确认需要手动处理的事项。

## 快速开始

1. **下载**：下载最新发布包 `FinshinImpact-X.Y.Z.zip`。建议使用[国内镜像 1](https://gh-proxy.com/https://github.com/FinshinLabs/FinshinImpact/releases)或[国内镜像 2](https://ghproxy.net/https://github.com/FinshinLabs/FinshinImpact/releases)。
2. **解压**：解压到可写目录，例如 `D:\FinshinImpact`。
3. **首次启动**：双击 `FinshinImpact.exe`。启动器会准备运行环境并安装程序依赖，请保持联网并等待完成。
4. **新建实例**：在实例选择窗口点「新建」。平台列表只显示已安装的适配器，若没有可选平台，先点「管理平台组件」安装 Telegram 适配器，再填写凭证并创建实例。
5. **安装插件**：选中实例并打开「插件设置」。随包插件已随程序安装，需要其他插件时，可从面板安装并启用。
6. **启动实例**：选中实例并点「启动」。首次运行或配置需要补全时，按提示完成配置后即可使用。

程序内确认升级时会替换程序文件，并保留 `instances\` 与运行环境。手动整包升级前请先备份 `instances\`。不要把自定义文件放在 `src\` 或 `assets\` 中，这两个目录会随程序更新替换。

## 目录

[快速开始](#快速开始) ｜ [功能特点](#功能特点) ｜ [技术栈](#技术栈) ｜ [开发与维护](#开发与维护) ｜ [旧版迁移](#旧版迁移) ｜ [温馨提示](#温馨提示) ｜ [许可证](#许可证)

## 功能特点

- **免安装运行**：解压后即可启动。启动器会准备 Python 运行环境、安装核心依赖，并按程序指定版本获取接口包。
- **桌面管理**：通过面板管理配置、平台组件和插件，主窗口可查看运行日志，并提供网络诊断等工具。
- **平台组件管理**：在线安装、更新或选择其他版本的适配器。当前支持 Telegram。
- **多实例**：不同实例的数据分别保存。同一身份码同时只能运行一个实例。
- **权限管理**：提供主人、管理员和成员三档权限，授权与撤销由主人管理。
- **插件扩展**：帮助、权限管理和 AI 对话为随包插件。外部插件可从面板安装、启用和选择版本，启动前会检查启用插件所需的依赖。

## 技术栈

| 组件 | 版本/描述 |
| :--- | :--- |
| **语言** | [`Python 3.11+`](https://docs.python.org/3.11/)，异步运行基于 `asyncio` |
| **桌面面板** | [`PySide6`](https://www.qt.io/qt-for-python) |
| **存储** | [`SQLite`](https://www.sqlite.org/)，按实例分库并使用 WAL 模式 |
| **接口包** | 本体、插件和适配器共用的接口，独立仓库 [`FinshinSDK`](https://github.com/FinshinLabs/FinshinSDK) |
| **平台适配器** | Telegram 适配器独立仓库 [`FinshinAdapterTG`](https://github.com/FinshinLabs/FinshinAdapterTG) |

## 开发与维护

- **搭建环境与更新**：见 [开发手册](docs/development.md)。
- **编写插件或适配器**：见 [插件开发手册](docs/development-plugin.md) 和 [适配器开发手册](docs/development-adapter.md)。
- **迁移与打包**：见 [迁移细节](docs/development-migration.md) 和 [打包教程](docs/packaging.md)。
- **代码与交付规范**：见 [代码规范](docs/coding-style.md)、[写作规范](docs/writing-style.md)、[规范扫描器](docs/style-checker.md)、[测试](docs/testing.md) 和 [发布工作流](docs/release-workflow.md)。
- **旧克隆重新拉取**：仓库历史已重写，此前克隆的本地仓库无法直接拉取更新，请重新克隆。

## 旧版迁移

以下说明按旧版本列出升级前要做的事，以及启动时会自动处理的迁移。若从较早版本升级，请从当前版本向下检查，直到找到原版本对应的条目。

### 1.0.0-alpha.7.dev10

**需要手动处理**

- **整包升级**：本版发布包名称不再带版本号前缀 `v`，旧版启动器无法识别新版本。退出程序并备份 `instances\`，删除旧程序文件但保留 `instances\`，再将新版完整解压到原目录。
- **更新 Telegram 适配器**：到「环境维护」→「管理平台组件」将适配器更新到 `0.4.0`。接口包首启会自动更新到 `0.4.0`，旧版 `0.3.x` 适配器与新版接口包不兼容。
- **备份需要留存的旧对话**：启动迁移会删除宿主数据库中的四张旧会话与媒体表，旧对话历史不会导入 AI 插件的新库。需要留存时，请在升级前备份 `instances\`。
- **插件与适配器作者**：插件声明文件由 `_declaration.py` 改为 `declaration.py`，插件不再使用入口点，由包内 `entry.py` 提供 `Plugin`。适配器仍使用 `finshin.adapters` 入口点。契约类型从 `finshin_sdk.contracts` 导入，迁移类型从 `finshin_sdk.migration` 导入。适配器装配和凭证声明也需按新接口调整。具体改法见 [插件开发手册](docs/development-plugin.md)、[适配器开发手册](docs/development-adapter.md) 和 [迁移细节](docs/development-migration.md)。

**启动时自动处理**

- 实例配置文件和待办标记移入 `config\`，主人身份写入 `profile.json`。
- 可读取并成功迁入的 `plugins.toml` 插件状态写入 `profile.json`，旧文件改名为 `.bak`。
- 旧记录移入 `data\ai\records\`，帮助图移入 `data\help\`，免思考缓存移入 `data\ai\cache\`。
- AI 插件来源改为 `plugin.ai`，旧配置段与配置键按迁移规则改名。Telegram 代理配置键由 `proxy_mode`、`proxy` 改为 `mode`、`url`。

### 1.0.0-alpha.7.dev9

- 接口包首启更新到 `0.3.0`。Telegram 适配器也需更新到 `0.3.0`，旧版 `0.2.x` 适配器不兼容。
- 外部插件不再读取 `plugin.toml`。插件信息改由 `_declaration.py` 声明，依赖与接口包版本要求仍写在 `pyproject.toml`。改法见 [插件开发手册](docs/development-plugin.md)。

### 1.0.0-alpha.7.dev8 及更早版本

- **dev8 及更早配置**：dev10 启动迁移会处理可识别的旧配置段。旧配置迁入后请在面板检查配置是否完整。
- **dev6 与 dev5**：仓库迁至 `FinshinLabs` 后，旧版安装无法获取新版信息，需下载新版整包升级。发布包不再内置平台适配器，首次创建实例前需在「管理平台组件」中安装 Telegram 适配器。
- **dev4 及更早的插件或适配器**：入口、声明和接口包导入方式已多次调整，需按当前的 [插件开发手册](docs/development-plugin.md) 或 [适配器开发手册](docs/development-adapter.md) 更新。
- **dev1 与 dev2**：未修改过的人设会自动换成新版模板，首次对话会清空旧上下文和记录。需要留存时，请提前备份实例数据。
- **alpha.6 人设文件**：若自定义人设仍在实例根目录的 `persona.md`，请升级前移至 `persona\persona.md`。dev10 会迁移 `persona\` 中的旧人设文件名，但不会处理根目录文件。
- **alpha.5 及更早实例目录与记录**：旧实例目录名如 `tg-<id>` 需改为 `tg.<id>`，否则新版本不会识别该实例。旧 `data\` 不再读取。按用户拆分的记录也不再读取，需要留存时请先备份。
- **alpha.4 及更早版本**：从 alpha.2 及更早版本升级需手动整包：备份要保留的配置与数据，删除旧目录后解压新包，并在首次启动向导中重填 API Key、主人 id 与代理配置。旧命令 `/start`、`/time`、`/system`、`/change`、`/off`、`/on` 已移除，`/md` 与记录渲染图也不再提供。

## 温馨提示

程序仍在测试阶段。反馈问题时，请附上对应实例的 `instances\<身份码>\logs\` 日志。

- **接口包安装失败**：启动窗口会显示失败原因。检查网络后退出并重新启动，程序会继续安装。

## 许可证

MIT，详见 [`LICENSE`](LICENSE)。

Made by **lym2006**
