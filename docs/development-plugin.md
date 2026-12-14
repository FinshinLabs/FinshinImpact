# 开发手册（插件作者）

面向随包插件与外部插件的作者，环境搭建、子仓与更新见 [开发手册](development.md)，适配器写法见 [开发手册（适配器作者）](development-adapter.md)。

## 新增插件（代码声明流程）

### 插件目录与基类

- 建插件仓 `finshin/bundled/<短名>/` 或 `finshin/plugin/<短名>/`，仓根 `src/` 是包根，`src/__init__.py` 只放 docstring，不导入、不导出。
- `src/entry.py` 写一只 `BasePlugin` 子类，模块末尾交 `Plugin`。`src/declaration.py` 交 `DECLARATION`。
- 包根固定 `__init__.py`、`entry.py`、`declaration.py`。`_routes.py` 有路由才建，`_config.py` 有配置才建，`_plan.py`、`_probe.py` 有连接计划或实际探测才建，`migration/` 要加迁移才建。
- `_routes.py` 只放路由谓词与 `MessageRoute` 配对表，处理函数进 `_internal/<业务>/handlers.py`。用户可见文案放同组 `texts.py`，单模块业务把处理与文案都放 `_internal/<业务>.py`。
- `_internal/` 可选，按业务分，一只模块或一个包对应一个业务，不把多个业务混进同一只。跨业务公共件只在两个以上业务组需要时建 `_internal/shared/`，`shared` 不引业务组。`_internal` 与每个子包都要有只放 docstring 的 `__init__.py`。
- 包根不设按技术层拆的目录与模块，业务实现统一放 `_internal/`。
- 有静态资源时放 `src/assets/`，扁平放数据，不放 `.py` 与 `__init__.py`。文件型配置的 `template` 按相对包根的路径引用。
- 日志不建包级文件。模块顶建 `_logger = BaseLogger("<来源名>")`，两只以上每只都带来源后缀。
- 随包插件与外部插件共用一套骨架。仓根放 `pyproject.toml`、README 等元数据，代码与声明都进 `src/`。`pyproject.toml` 写一行 `package-dir` 把包名映射到 `src`，包名由 `[project].name` 连字符换下划线推出。
- 插件与适配器契约从 `finshin_sdk.contracts` 取，配置类型从 `finshin_sdk.domain.config` 取，标识类型从 `finshin_sdk.domain.ids` 取。
- 入口类写一只 `contract()`，交一份 `PluginContract`：来源声明必交，路由、常驻循环、可排队动作与时机订阅都可以不交，不交即没有那一类能力，交出的清单按交出顺序生效。
- `bind_config(view)` 在实例创建后与来源保存成功后接收当前视图。视图按 `ConfigRef` 读值，并交出 `source`、`owner_id`、`data_dir` 与文件型正文读写方法，`data_dir` 是本来源的运行数据目录。视图的 `owner_id` 属性给面板用，`finshin_sdk.owner_id()` 给处理函数用，读的是同一份主人档。
- `routes` 交按顺序判定的路由，谓词只吃归一后的处理上下文，`loops` 交无参常驻协程，`actions` 交可排队动作。
- 动作名写成 `插件名.动作`，前段不等于自己的插件名整只拒装，循环随 Bot 服务起停，出错当场记日志并结束该协程，不自动重启。
- 路由与常驻循环的异常由装载侧统一兜：逻辑错记日志后吞掉（谓词回 `False` 不接管、处理函数不回话、循环结束），连接与网络错记日志后上抛。插件自带的网络异常要翻成 `finshin_sdk.exceptions` 的 `ConnectivityError` 或 `NetworkError` 才享受上抛语义。
- `BasePlugin`、`PluginContract`、`MessageRoute`、`QueuedAction`、`EventSubscription` 与 `HandlerContext` 从 `finshin_sdk.contracts` 取，命令匹配 `CommandMatch`、档位判定 `role_of`、权限守卫 `require_role` 与分步输入 `StepFlow`、`handle_command` 从 `finshin_sdk` 取，不在插件里另写公共件。

### 时机订阅

- `PluginContract.subscriptions` 交 `EventSubscription(时机, 覆盖项, 协程)`，同一时机按交出顺序跑。
- 时机只有 `Moment.ENGINE_STARTING`、`Moment.ENGINE_STOPPING` 与 `Moment.CONFIG_APPLIED`：启动时机在轮询开跑前召，停机时机在引擎退出点、停常驻循环与关平台连接前召，两者覆盖项都交空元组、不看变化。应用时机在配置应用后召，覆盖项写要响应本次改动的配置项，必须逐项在本插件来源声明里，宿主只在本次改动命中覆盖项时召它。
- 协程收 `MomentEvent`，要说话从它的 `capability.say` 拿，异常由装载侧记插件名与时机名后上抛，应用时机失败即按「配置应用失败」提示，引擎接着跑。

### 插件声明

- 包根内放 `declaration.py`，交一个 `PluginDeclaration`：

```python
from finshin_sdk.contracts import CommandHelp, PluginDeclaration, SectionHelp

DECLARATION = PluginDeclaration(
    title="示例",
    summary="一句话说明",
    assets=(),
    help=(
        SectionHelp(
            section="示例",
            commands=(CommandHelp(cmd="demo", desc="示例命令"),),
        ),
    ),
)
```

- 文件顶层只许 `finshin_sdk` 导入、赋值与 `def`，默认值与装饰器同组检查，违规报「文件:行号」，读取时不执行插件包 `__init__.py`。
- 缺文件、`DECLARATION` 形状不合法或接口包区间不满足，整只插件不收。
- 宿主实例化入口类后，把扫描好的 `PluginDeclaration` 赋给插件实例的 `declaration`。插件不 import 同包的 `declaration.py`，命令绑定用 `self.declaration`，帮助图由宿主按同一份声明生成。
- 恒启用与加载档位由本体随包表决定，表里没有的按常规档，外部插件一律常规档，注册序列与帮助图自动消费声明。
- 本插件独有顶层库写在仓根 `pyproject.toml` 的 `[project].dependencies` 里，按非破坏区间写下界与上界，如 `httpx>=0.28.1,<0.29`、`packaging>=26.3,<27`，上界按该库的版本节奏抬一版。
- `assets` 只收「模块名 资源名」两段式可安装资源，如 `("playwright chromium",)`，由启动结算逐条安装。
- 没有模块安装器的独立工具走 `PluginDeclaration.tools`，见 [下载件](#下载件)。
- 模板等随包静态文件放 `src/assets/`，不走 `PluginDeclaration.assets`。`FieldSpec.template` 按相对包根的路径引用。
- 插件 `[project].name` 按族写 `finshin-plugin-<短名>` 或 `finshin-bundled-<短名>`，短名即目录名。`dependencies` 必须写明 `finshin-sdk` 区间，缺声明、没写区间或本机不在区间即不加载。
- 装机识别按发行件名，随包与外部插件同一套判定。
- 命令可见性由 `SectionHelp.commands` 决定，未写贡献的命令按未知命令拦截。

### 命令输入

- 路由用 `MessageRoute(CommandMatch(命令名), 处理函数)`，命令名与声明里的 `CommandHelp.cmd` 逐字相同。
- 可选输入写在 `CommandHelp.flags`，纯开关如 `FlagHelp(name="-i", desc="说明")`，`-h` 全命令默认可用。
- 带值开关写 `default`，例如 `FlagHelp(name="-t", desc="说明", default=0.0)`，命令没写即落默认值，只认整数、小数与非空文本，真假值、空文本或数组整只拒收，开关数量不设上限。
- 默认值类型即开关取值类型，整数拒小数，小数把 `5` 转成 `5.0`，文本原样交出，收不进即判多余输入，范围由命令自己判，判不过回一句要什么。
- 值取开关后紧接的一段，后跟别的开关即缺值，位置参数只认第一只开关前的片段，`args` 写命令后面要带的内容，写了即收开关之前的全部片段，没写一段都不收。
- 平台层只交出原顺序片段，多余输入在私聊与群里回用法，群里引用发起消息，频道静默，命令缺参的补救归命令侧。
- 分步用 `StepFlow(cancel_text=..., run=...)`，按主体身份存一张卡，同一人的新卡覆盖旧卡，卡只在进程内存里，不落盘也不设超时。中止串固定取 `finshin_sdk.domain` 的 `StepInput.STOP`，取消后的回执由插件通过 `cancel_text` 交。
- 命令入口用 `handle_command(ctx, declaration, 命令名, flow, card, ask_text=..., usage_text=..., run=...)`，按声明的 `CommandHelp` 绑定开关与位置参数。零个位置参数挂卡并提问，一个直接交给回调，多于一个或绑不进则回用法且不动已有的卡。回调收上下文、卡与 `BoundCommand`，交真销卡，交假留卡。声明里没有该命令抛 `ValueError`。
- 下一步输入可由文字或媒体触发，`flow` 只把去空白后的文字交给 `BoundCommand`，媒体内容由回调从上下文自读。路由谓词用 `flow.awaits`，该谓词同步，路由要可等待的谓词时按 grant 的写法包一层 `async`，处理函数交 `flow.route`。

### 权限与提示

- 权限档写 `CommandHelp.role`，取 `CommandRole.OWNER` / `CommandRole.ADMIN` / `CommandRole.MEMBER`，不写即 `CommandRole.MEMBER`。处理函数用 `@require_role(档位)` 挂守卫，守卫只传档位，拒绝文案由 SDK 统一提供，插件不定义。装配期比对声明档位与守卫档位，不符整份拒装。
- 名单判定走 `finshin_sdk` 的 `is_admin`。增删与列举收在随包 grant 插件，经宿主下发的随包注入件取用，不作为插件公开能力，外部插件拿不到。
- 对话门槛仍写进判定函数读 `role_of`，命令声明不认，帮助图按档位自动追加（仅主人）/（需授权），`SectionHelp.note` 只写字段表达不了的规矩。

### 宿主注入件

- 宿主注入件由一只整包 `HostServices` 交齐，经 `bind_host_services` 一次绑上，整包含日志、主人、授权、启用清单、网络、任务队列、消息库、报错文案、断链与字体路径。插件装载前先绑一次，平台装配时再绑一次。插件不调，没绑就调用抛错。断链那两路只供宿主自用，插件拿不到。
- 插件取用走 `finshin_sdk`：日志 `BaseLogger`、名单判定 `is_admin`、启用清单 `plugin_catalog()`、网络 `network_client()`、任务队列 `task_queue()`、消息库 `message_store()`、报错文案 `describe_error()`，全局字体路径取 `font_file()`。
- 任务排队项与队列协议从 `finshin_sdk.contracts` 取 `TaskItem` 与 `TaskQueue`。队列是宿主全局的，`pending_items(短名)` 与 `fail_dead(短名)` 只结算自己名下的账，插件不要拿它做自己的收尾。
- 发言帧、文本原子写、媒体缓存落盘与主人占位填充是不绑定的纯件，直接从 `finshin_sdk` 取。主人为空时 `inject_owner` 原样交回 `{OWNER_ID}` 占位符。
- 帮助图这类插件自己的成品文件按 `view.data_dir` 拼。字体是全局资源，不随实例复制。清单每次调用取一次宿主实现的结果，插件在导入期取的快照不随面板勾选刷新，要跟着变就订阅 `Moment.CONFIG_APPLIED` 重算。

### 私有库与迁移

- 插件要存长期数据时在 `view.data_dir` 下自建库与目录，宿主不建库、不读库、不代管结构，清理也归插件。
- 首版不建迁移，建表语句按最新形状写。之后哪版改表或改配置形状，就在插件包的 `src/migration/<版本>/` 加一个版本目录，目录名就是版本号、全用点号，如 0.1.1 写 `0.1.1`。
- `src/migration/__init__.py` 是登记表，列 `VERSIONS` 元组，顺序即执行顺序。有库迁移时另写 `DATABASE`，只交相对 `view.data_dir` 的库名，没有库迁移就不写。
- 每个版本目录一个 `__init__.py` 门面，交 `MIGRATIONS`（配置与文件计划）与 `DATABASE_MIGRATIONS`（只含删除声明的 `DbPlan`），缺省空元组。内部脚本按功能取名，插件不自带 runner。
- 点号目录不能按包名导入，宿主按文件路径接包（`spec_from_file_location` 带 `submodule_search_locations`），门面里的相对导入照常可用。
- 配置计划用 `ConfigChange` 与 `PathChange`，从 `finshin_sdk.migration` 取。`ConfigChange` 按 `before`／`after` 地址判改名、删除或补值，不新建来源块。改名只在已有来源块里换段名、键名或来源名，目标已有同名非空键时以目标为准，同名键为空时由旧值补，说明子表随段整块走、目标已有说明子表时以目标为准。`PathChange` 整件搬移或删除，路径只许实例内相对写法。`notes` 与 `id` 是保留名。
- 插件配置改交 `MIGRATIONS` 计划，由宿主改表、搬文件并负责备份与原子写回。同名不同内容的三键问人窗口与宿主实例共用同一份正文。
- 库结构只交删除声明：每条是 `DbChange(DbTarget(...))`，`kind` 只取 `table`、`column`、`index`，列目标另带表名。建表与补索引归插件自己的开库建表脚本，不写进迁移。
- 宿主在装配前按启用集跑配置迁移，导入插件入口前再按登记顺序跑库迁移。库文件不在即跳过，由插件首次开库时建最新形状。先探声明目标，一个都不在即不备份不动。有则整库备份到 `data_dir/backups/`，按版本顺序一版一个事务，失败回滚。不建版本账本。
- 配置有变动才写回，写回先留 `config/backups/config-<时间戳>.bak`，留最近三份。配置迁移失败即拦住该只的库迁移：随包插件当场中断启动，外部插件记账后在该只加载时抛出，并由装载侧移出启用集。
- 迁移源码只许引标准库、`finshin_sdk` 与同版本目录内一级相对导入，宿主导入、跨层相对导入与登记表相对导入在加载前被拒。
- 配置文件与私有库各记一笔每进程成败。库迁移失败只记录该只并跳过：外部插件移出启用集并判死该只任务，随包插件只记报告，同进程再加载直接拦住，重启进程后才会重试。
- 适配器也走同一套配置迁移，登记表写 `VERSIONS`，门面写 `MIGRATIONS`，由引导层在实例配置迁完后按当前平台跑一次，迁移失败即中断启动。

### 装库链路

- 插件库按 `[project].dependencies` 收集，资源取 `PluginDeclaration.assets`，下载件取 `PluginDeclaration.tools`，选定实例后启动前统一结算，pip 包、资源与下载件逐个实测，缺哪补哪。
- 装完才放行启动，失败的启用插件移出启用集并弹窗，随包插件不在启用集里，失败时同样弹窗，实例未保存插件选择时仅随包插件参与结算与运行。
- 插件设置面板按在线目录列出未装插件，点「安装」装与已装接口包相符的最高版，勾选保存后才启用。「其他版本」窗可逐版选装。

### 下载件

- 没有模块安装器的独立工具走 `PluginDeclaration.tools`，每件一条 `ToolSpec`，字段是工具名 `name`、GitHub 仓内相对路径 `path` 与包内路径 `member`。
- `path` 写成 `owner/repo/releases/download/tag/file`，不带主机名，v1 只支持 GitHub。下载地址由仓根 `pyproject.toml` 的 `github-base` 与配置镜像拼出。
- `path` 末段后缀为 `.zip`、`.tar.gz`、`.tgz` 或 `.tar` 即从压缩包里只取 `member` 那一份，其余成员不落盘。单文件时 `member` 留空。
- `name` 只许字母、数字、下划线、点与短横，且不能是 `.` 或 `..`。`path` 不合上述形状、含 `.` 或 `..` 段、压缩包缺 `member`、单文件写了 `member`、`member` 含反斜杠、绝对路径、盘符相对路径、上跳段或 NUL，都判声明非法，直接点名该件，不发起下载。
- 完整性按轮子同法。取件先查本机索引里的记录，没有记录才取 GitHub Release API 里该资产自报的 sha256 摘要，两者都没有就按下载内容自算并记入 `runtime/tools/downloaded.json`。单文件判已装时按索引记录核对，索引无记录也算已装。压缩包只认落位件在场，因为索引记的是包体摘要而非解出的那一份。
- 核过的件落位到随包的 `runtime/tools`，落位名就是 `name`，Windows 补 `.exe`，其余平台置为可执行。
- 判定已装时先认 `runtime/tools` 里有同名可执行件，不在场再沿系统搜索路径找同名可执行文件。
- 下载件取不回与资源装不上同办：失败项并入启动结算，命中的启用插件移出启用集并弹窗。

### 装卸纪律

- 禁用只改启用集，不删已装库，删库只由选窗"环境维护"里的手动依赖同步执行。

## 外部插件

1. 建目录 `finshin/plugin/<短名>/`，骨架同上，`[project].name` 写 `finshin-plugin-<短名>`，仓根 `src/` 即包根，`entry.py` 交类 `Plugin`，`declaration.py` 交 `DECLARATION`。
2. 装载前扫描源码，引了本体整只拒装并写明第一处位置，同名随包插件优先，被顶掉的在加载记录末尾显示"重名"按钮，点开写明插件名被谁占用。
3. 命令名被拿走的整只不装载，显示"冲突"按钮，点开逐条写明哪条命令被哪只插件占用，随包插件优先，两只外部插件同时勾选同命令则整组不装载。
4. 勾选与取消当场重算，不用重启或再保存，路由整套装载，摘不掉单独一条命令。
