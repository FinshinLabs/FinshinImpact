# 打包教程

所有命令在项目根目录的 PowerShell 中执行，环境搭建见 [环境搭建](development.md#环境搭建)，发布顺序见 [发布工作流](release-workflow.md#总流程发布日按序执行)。

## 原理

发布物指构建出来的绿色便携目录，发布包指分发它的那只 zip 文件。

```text
FinshinImpact\
├── FinshinImpact.exe   启动器（用户双击这个）
├── _internal\          启动器运行库
├── _finshin\           接口包与三个随包插件的 wheel
├── main.py             程序入口，走引导层
├── runtime\            嵌入式 Python 原料，首启自装于此
└── src\                代码文件
```

- 首启从 `_finshin\` 安装接口包与 help、grant、ai 三个随包插件，准备运行环境、迁移旧配置后拉起主程序。
- 接口包版本由 `pyproject.toml` 的 `[tool.finshin-impact].sdk-version` 指定。构建时通过镜像下载接口包并核对 GitHub Release 附件自报的 SHA-256 指纹，取不到指纹或核验不符即中止。
- 启动器核对接口包附件指纹，不符时重新下载。断网时使用包内 wheel 的指纹。
- 构建和安装前都检查随包插件 wheel 的 `METADATA`。`Requires-Dist` 必须声明 `finshin-sdk` 的版本区间，且包含指定的接口包版本。
- 安装成功后删除 `_finshin\`，失败时保留供下次续装。
- 配置备份与迁移失败时的处理见 [执行顺序与失败](development-migration.md#执行顺序与失败)。

### 升级换源码与启动器

- 升级包带回接口包 wheel 时，同版本也会重装，本机版本更高时保留。
- 随包插件的 wheel 只提供推荐版本。已装插件兼容就保留，不论版本高低。缺失或不兼容时只补装对应插件。本机保留更高版本的接口包时，插件须同时兼容指定版本与本机保留的更高版本。
- 需要补装却缺少对应 wheel、待装插件不兼容、装完仍有插件缺失或不兼容时，启动器会列出插件名并停止启动。
- 启动器随升级换壳，新壳慢时旧壳兜底，接管失败下次重试，运行环境保留在原目录。
- 更新入口与触发方式见 [更新方式](development.md#更新方式)。

### 按名字找的文件

- `runtime\python-embed.zip` **改名会坏**，`payload\uv.zip` 供首启解出 `uv.exe`，取用后 payload 自动删除。

### 依赖清单

- `runtime\.installed` 记录核心依赖清单与安装过的种子 wheel 指纹，每个 wheel 一行，格式为 `分发名==版本#SHA-256`。
- 每次启动都读取三个随包插件的已装元数据。包内没有待装 wheel、运行环境已就绪、核心依赖清单未变、接口包版本和指纹核对通过、三个插件齐全且兼容时跳过安装。插件指纹行不限制已装版本。
- 启动器装依赖只追加，删库入口见 [装卸纪律](development-plugin.md#装卸纪律)，下载缓存放 `runtime\uv-cache`，装完不删，手动清理走选窗"环境维护"里的"清理下载缓存"。

## 构建

### 构建命令

版本定稿与构建次数见 [构建 zip](release-workflow.md#构建-zip)，zip 名取自 `pyproject.toml`。

```powershell
python -m PyInstaller --version
python packaging\build.py
```
成功标志：末行打印 `完成：dist\FinshinImpact-X.Y.Z.zip`。

### 构建步骤

- 构建前核两件——工作树干净（`git status --porcelain` 无输出），本地版本 tag 的树与 HEAD 相同。缺 tag 或树不同当场中止，tag 未推不影响构建。
- 编译启动器，白名单组装并排除 `*.egg-info` 等开发残留，只在临时副本里构建，或仓内构建后清 `build\`、`*.egg-info`、`dist\`，包内 `pyproject.toml` 与仓里那份一字一样。
- 下载嵌入式 `Python` 与 `uv`，只走镜像，zip 逐条目校验，`uv` 另比对官方 sha256，不过会中止，加速镜像名单只在 `github-mirrors` 键里维护。
- 用随包嵌入式解释器预编暂存区 `src` 与 `main.py` 的字节码，按内容判断是否复用，用户解压即热，首启不必现场编译。

### 参数

- `--no-launcher`：跳过编译环节。
- `--check`：逐行打印本地版本号、远端 tag、本地 zip（大小与 sha256 前缀）、在线版本页、发布包 gh-proxy 与 ghproxy.net 的镜像，远端资产大小与本地包一致才算上传闭环，推 tag 前报"缺失，先 push tag"、发布前报"不可达"属正常。

## 子仓构建

- 作者该怎样组织包根见 [插件作者](development-plugin.md#插件目录与基类) 与 [适配器作者](development-adapter.md#包根形状)，本节只写构建后 wheel 必须包含什么。
- 子仓挂载见 [挂载子仓](development.md#挂载子仓)，版本号与附件要求见 [子仓供件](release-workflow.md#子仓供件)。

```powershell
# 平台适配器
uv build finshin/adapter/<平台码> --wheel

# 接口包
uv build finshin/sdk --wheel

# 插件
uv build finshin/plugin/demo --wheel
```

- 适配器产物名形如 `finshin_adapter_tg-<版本>-py3-none-any.whl`，适配器 wheel 不进发布包。接口包与随包插件的打包要求见 [原理](#原理)。
- 子仓用 `package-dir` 把导入包名映射到 `src`。普通子包自动进 wheel，不在 `packages` 里单列。插件与适配器的点号版本目录需要另按包数据收录，例如在 `[tool.setuptools.package-data]` 下写 `"finshin_adapter_tg.migration" = ["0.4.0/*.py"]`。
- 宿主发布包按 `src` 整树拷贝，`src/migration/` 与执行器一并带上，不单独打 wheel。
- 插件产物名形如 `finshin_plugin_demo-<版本>-py3-none-any.whl`，模板随包进 `assets/`，测试目录不进 wheel。
- 插件 wheel 必须含 `<包名>/entry.py` 与 `<包名>/declaration.py`，包名由项目名连字符换下划线推出，缺任一不发。内置件由发布构建逐只开包核入口与声明，有迁移目录时另核登记表与每个登记版本门面。
- 有 `src/migration/` 的插件和适配器，wheel 还须含 `<包名>/migration/__init__.py` 与每个登记版本目录的 `__init__.py`。

## 在线目录

```powershell
python packaging/gen_catalog.py <输出路径>
```
- 账号取自 `GITHUB_REPOSITORY`，发布与刷新时机见 [子仓供件](release-workflow.md#子仓供件)。
- 在线目录是单个 `finshin.toml` 文件。接口包写 `[sdk]`，适配器按平台码写 `[[adapter]]`，外部插件按短名写 `[[plugin]]`。
- 每项列出分发名、最新版本、完整下载地址与 SHA-256 指纹。版本清单按新版在前排列，每版各带地址与指纹。没有版本清单时只认当前一版。
- 只收正式发布的版本，排除草稿与预发布版。旧版版本号取自 wheel 文件名，缺少指纹的旧版不列入清单。
- 接口包要求写在各版的 `sdk_requires`。适配器可以不写，插件必须在目录与 wheel 元数据两处都写。安装时，目录声明的区间必须与 wheel 一致。
- 外部插件短名必须与分发名尾段一致，不得占用随包插件名。重复短名只收第一条有效记录。

## 构建缓存

- **启动器指纹**包含启动器入口、共享规格、网络通道、解包模块、`launch` 目录下的 Python 源码、`assets\app.ico` 和 PyInstaller 隐藏导入参数。已有启动器且指纹未变时跳过编译。
- **原料缓存**放 `dist\_cache`，清缓存就删该目录，缓存名带版本号，升级 `_EMBED_VERSION` 或 `_UV_VERSION` 后失效。

## 本地测试

拿构建出的 zip 走一遍用户路径：

1. 把 zip 复制到别处解压，不在 `dist\` 里测试。
2. 双击 `FinshinImpact.exe`，等待环境安装完成。
3. 验证首装：
   - 按 [环境搭建](development.md#环境搭建) 创建实例，完成向导后验证收发消息。
   - 再开一次，确认走的是跳过安装那条路径，判据见 [依赖清单](#依赖清单)，并确认 `payload\` 的清理结果，见 [按名字找的文件](#按名字找的文件)。
4. 升级路径按 [旧版迁移](../README.md#旧版迁移) 验证。
5. 测完删掉测试目录。

## 报毒

构建使用 `--onedir`，不启用 UPX，不写注册表，zip 可传 VirusTotal 检查，出现具体家族名时先停发。

## 排查

| 现象 | 处置 |
| :--- | :--- |
| 进度窗红色报错 | 无需处理，程序自动换源重试，出现"上方报错无需处理，程序正在自动切换镜像源"即正常 |
| 环境安装失败 | 三源全部失败才会弹。看进度窗尾部输出，恢复网络重双击即可续装 |
| 升级失败 | 进度窗打印失败原因并按当前版本启动。镜像全部失败才会触发，稍后重试即可 |
| 内嵌运行环境包损坏 | zip 被截断，重下重传 |
| 双击无反应 | SmartScreen 拦截：右键属性解除锁定，或"更多信息 → 仍要运行" |
| 升级后版本没变 | 查 Release 资产是否传对 tag，再 `--check` 版本页读数 |
