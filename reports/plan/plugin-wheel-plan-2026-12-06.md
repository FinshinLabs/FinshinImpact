状态：待施工

# 插件 wheel 化施工计划（2026-12-06）

本计划接替 `plugin-wheel-plan-2026-12-05.md`，旧档已整份移仓外归档。阶段 0、1、5 与取消插件入口点已收笔；本档只写已收笔形状、阶段 6、阶段 7、硬点与不做项。

## 一、已收笔形状

### 子仓与包

- 内置三只住 `finshin/bundled/help`、`finshin/bundled/grant`、`finshin/bundled/ai`；demo 与外部插件住 `finshin/plugin/<短名>/`。
- 每个仓平铺 `src/` 当包根，`src/__init__.py` 保持轻量；仓根放 `pyproject.toml`、README、CHANGELOG、LICENSE 与 `tests/`。
- `pyproject.toml` 用一行 `package-dir` 把包名映射到 `src`；包名由 `[project].name` 连字符换下划线推出。
- `[project].name` 按族写 `finshin-bundled-<短名>` 或 `finshin-plugin-<短名>`；`[project].dependencies` 必须写明 `finshin-sdk` 区间。
- 包内固定 `plugin.py`（模块末尾交类 `Plugin`）与 `declaration.py`（交常量 `DECLARATION`）；插件入口点已取消，适配器仍保留 `finshin.adapters`。
- 插件不 import 同包 `declaration.py`；宿主读出声明后赋给插件实例的 `declaration`，命令绑定与帮助图都吃这一份。

### 宿主装载

- 目录路：扫 `finshin/bundled` 与 `finshin/plugin`，从项目声明取短名、包名与依赖，包内两文件齐全才收，挂载源码目录。
- 已装路：按 `importlib.metadata` 的发行件名筛插件两族，从 `dist.files` 定位 `包名/declaration.py` 与 `包名/plugin.py`，不导入插件包。
- 两路合并时源码仓在前，已装包在后；同名只认先成功读到的，后读到的进被顶掉表。
- 外部短名撞内置短名、SDK 区间缺失或不满足、外部件档位非 `NORMAL`，整只不收。
- 声明读取用 `ast` 检查顶层只许 `finshin_sdk` 导入、赋值与 `def`，默认值与装饰器同组检查，违规报「文件:行号」。
- 内置短名表保留 `help`／`grant`／`ai`，只用于外部同名校验与恒启用；档位从声明读，不再从表读。

### 打包与安装

- 发布包 SDK 与三只内置 seed wheel 同放 `_finshin`；`_fetch_sdk()` 只清 SDK 那一份，不得动内置件。
- 安装标记记 SDK 与三只内置件的版本；少一只或版本不符即重装。
- 装完再核三只内置件是否真在 `site-packages`，缺一只报名字并停启动。
- `packaging/build.py` 从 `finshin/bundled/*` 干净树就地打 wheel，核 wheel 内含 `包名/plugin.py` 与 `包名/declaration.py`。
- 在线目录只列 SDK、适配器与外部插件，`finshin-bundled-*` 显式跳过。
- 主仓发布包带 `_finshin`，不带 `finshin/`。

## 二、阶段 6：收口清理

> 已作废，现行口径见 [`conclusions.md`](../../conclusions.md)

### 动作

⚠️ 四件均已落：只删 `mount_module` 函数、保 `mount_package`（批次 A）；`PluginSdkError` 已删（`a28c508a`）；拒载日志已落（`38d3c833`）；三仓文档已齐。

- 删 `src/system/module_mount.py`；删后全仓复核无导入。
- `PluginSdkError` 二选一，等拍板后动：删掉并改用例，或接回一处真实抛出。未拍前不擅自删公开异常。
- 插件拒载原因是否补日志，等拍板；补则只在已有日志件里记短名、原因与位置，不新建日志设施。
- 三只内置仓各补 `README.md`、`CHANGELOG.md`、`LICENSE`，README 写短名、命令、配置与依赖，CHANGELOG 起 Unreleased。
- `plugin-ecosystem-plan.md` 状态行改指本计划，第三节、第七节、第八节的 zip、`plugins_installed/`、目录链接标作废。
- 同步 `docs/development-plugin.md`、`docs/development.md`、`docs/packaging.md`、`docs/release-workflow.md` 与 demo 仓 README／CHANGELOG；只写现形状，不写入口点旧方案。
- CHANGELOG：纯内部清理不补条；有用户可见的安装、装载或报错变化才补。

### 验收

- 全仓搜不到 `mount_module`、`bundled.` 导入、`plugins_installed`、`BUNDLED_PLUGINS_PKG`、`INSTALLED_PLUGINS_DIR`、`BUNDLED_PRIORITY_TABLE` 的代码引用。
- `.importlinter` 通过，主仓分层表无 bundled 根包。
- 主仓与各子仓扫描器各自跑，硬性与待核数如实记录。
- 三只内置仓文档齐全，链接无死链。
- 主仓五项闸门全绿；子仓测试各自绿。

## 三、阶段 7：端到端验收

### 动作

- 主仓五项闸门独立复跑。
- SDK、TG、demo、grant、help、AI 各自测试与构建。
- 发布构建 dry run：干净树、包内路径、wheel 内容、无 `finshin/`、无 `.git`。
- 真机升级：从 dev9 旧配置启动，内置三只迁移后人设、配置、会话与授权都在。
- 外部 demo 插件从 wheel 装、启用、配置、卸载；面板列表、帮助聚合与命令冲突正常。
- 内置件缺失、wheel 损坏、版本不符三条失败路径各演一次。

### 验收

- 任何一条失败都回到对应阶段，不带病进发版。
- 真机只给步骤，不给代跑命令。
- 发布、推 tag、网页 release 仍等用户当次点名。

## 四、硬点

- `_fetch_sdk()` 只清 `_finshin` 里的 SDK 那份；SDK 与内置 wheel 同目录后，清目录要按文件名挑。
- 声明读取不能执行插件主体；已装路走包文件定位，不 import 插件包。
- 子仓是非 editable 拷贝安装，改源码后必须重装，否则测试测到旧包；开发文档要写明。
- 内置三只只许引 SDK，不得顺手带宿主私有件；`external_scope` 无 bundled 豁免。
- 在线目录生成必须显式跳过 `finshin-bundled-*`，不能把内置件当插件或 SDK 写进目录。
- wheel 不是安全边界，拦不住会解压的人；防篡改要靠 sha256 或签名。

## 五、明确不做

- 不做 zip 安装，不建 `plugins_installed/`，不做目录链接。
- 不给 wheel 做路径解析或本地放路径链接。
- 不在这次改造里改面板观感、UI 线程、DTO 大合并与历史迁移脚本。
- 不把内置三只留在 `src/bundled` 做兼容层。
- 不宣称 wheel 能防篡改。
- 不 push、不打 tag、不发 release；发布链等用户当次点名。
