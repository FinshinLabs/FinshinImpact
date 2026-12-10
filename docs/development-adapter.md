# 开发手册（适配器作者）

面向新增或维护平台适配器的作者，环境搭建、子仓与更新见 [开发手册](development.md)，插件写法见 [开发手册（插件作者）](development-plugin.md)。

## 新增平台适配器

### 命名与发现

- 平台码取自项目身份：目录路读 `pyproject.toml` 的 `[project].name` 尾段（`finshin-adapter-<平台码>`），已装路认入口点组的键，两路同值，装载、依赖保留与引擎预热都据此，新增平台不改本体。
- 目录名用平台码：`finshin/adapter/<平台码>/`，与 `[project].name` 尾段同值，分发名 `finshin-adapter-tg`，导入名把连字符换成下划线，两处都由子仓 `pyproject.toml` 派生。
- 仓名以 `Finshin` 起头接词根，适配器族是 `FinshinAdapter` 加平台码大写，平台标识与入口点段的键必须同值，判定只看声明值与字段形态。

### 在线目录

- 每行交平台码、分发名、版本、下载直链与指纹，适配器另带接口包要求，直链是独立整串。
- 行内那版是最新版，另嵌版本清单，每条交版本、下载直链与指纹，适配器另带接口包要求，最新版在前。
- 清单只收正式 release，一页取不完就翻页，全部列出，不设版本上限。
- 旧版的版本号取 wheel 文件名，没报指纹的旧版不进清单。
- 目录缺版本清单那段时按只有一版处理，老目录不必重发。
- 发布与刷新见 [子仓供件](release-workflow.md#子仓供件)，单独生成见 [在线目录](packaging.md#在线目录)。

### 仓与声明

- 每只适配器一只独立仓，clone 进 `finshin/adapter/<平台码>/`，主仓不记登记，声明在仓根 `pyproject.toml`，代码在 `src`，由 `package-dir` 映射。
- 入口由 `[project.entry-points."finshin.adapters"]` 交出，键写平台标识，值写 `入口模块:parts`，冒号后名字由本体规定。
- 装载侧认目录声明与已装适配器元数据两路，同平台两路都在时认目录，声明缺件、字段非法或入口不点名本平台即不进表。
- 引擎库与接口包要求写在 `[project].dependencies`，平台码只写在 `[project].name`，在线目录从项目名解析平台码，平台自带库不在本体重复钉。

### 包根形状

- `src/` 包根只放门面、入口与统一职责实现。`__init__.py` 只写 docstring，入口固定 `entry.py`，入口只交 `parts()`。
- 根上除 `__init__.py`、`entry.py` 外的实现件文件名带 `_`。这些文件仍只由入口与兄弟模块使用，不对外承诺。
- 统一职责件固定八个：`_adapter.py`、`_event.py`、`_normalize.py`、`_interaction.py`、`_router_bridge.py`、`_config.py`、`_plan.py`、`_probe.py`。每只适配器都要交，即使某项只有本平台需要。
- 支撑件放 `_internal/`，内部普通命名、不设门面：`fields.py`、`errors.py`、`messages.py`、`media.py`，需要时加 `session.py`。相册缓冲这类只有部分平台才有的件按平台建，例如 TG 的 `album.py`、`media_fetch.py` 与 `media_marks.py`。缺某项能力就不建对应文件，不放空件。
- 日志不建包级文件。各模块在模块顶建 `_logger = BaseLogger("<来源名>")`，一个模块只用一只就叫 `_logger`，两只以上每只都带来源后缀，如 `_logger_media`、`_logger_client`。`BaseLogger` 是 SDK 的唯一日志调用面，模块直接实例化，不派生适配器自己的 logger。它复用宿主 `get_logger` 的只初始化一次路径，不搬 handler。
- 平台独有机制放 `_internal/<能力>.py` 或 `_internal/<能力>/`。相册缓冲归这里，`_normalize.py` 只引用。
- `_internal` 与其下每个子包都要有只写 docstring 的 `__init__.py`，并同步写进 `[tool.setuptools].packages`，否则不会进 wheel。
- 适配器没有 `declaration.py`。来源、配置段与凭证由 `parts()` 的 `AdapterParts.source` 与 `credential` 交。
- 静态资源真有消费者才建 `src/assets/`，扁平放数据。当前各适配器没有。
- 连通文案可与本体同值镜像，适配器只读自己的 `_internal/messages.py`，同侧不得再开第二条取用路径。
- 平台异常翻译留 `_internal/errors.py`。给人看的异常句能走 SDK 统一件就不在适配器另写一份。

### 安装、更新与卸载

- 面板可联网装、更新与卸，失败按发行件点名，只装比本机新的版，也能从版本清单挑一版回退。
- 核过指纹的件记在本机，目录取不到时仍算可装，盘上那份不在目录、本机也没记指纹时不给装，版本串读不懂按不动处理。
- 卸一只只动那只包与只有它声明过的库，还有实例先用先拦，已装接口包进保留清单，源码仓挂着不给卸。

### 接口包要求

- 接口包要求形如 `finshin-sdk>=0.3.0,<0.4.0`，上下限都算数，没写即不设限。
- 本机不在区间内即拒在装载入口之前，面板装件前按同一要求拦，挡装的按钮置灰，"其他版本"窗写"不可安装"并置灰。

### 分层与运行时

- 分层与导入方向见 [分层职责](coding-style.md#分层职责)，安装见 [环境搭建](development.md#环境搭建)，挂载见 [挂载子仓](development.md#挂载子仓)，wheel 构建见 [子仓构建](packaging.md#子仓构建)。
- 入口模块交出一份 `AdapterParts`：来源声明（标题、配置段表与探测计划）、运行时装配、引擎预热与凭证声明。运行时实例交出交互端口、插件路由挂载口与路由清单编译器，消息与日志中间件由装载侧交来，插件按启用序列注册。
