# 现行结论

> 只收现行有效结论与口径。过程、执行记录、日期流水、旧读数、旧档指针与归档链接不进本档。
> 未拍进 `pending`，约束与判据进 `ledger`，施工与进度进 `workplan`／`status`；新旧冲突时就地改写，不留双轨。

## 1. 编号与七档口径

- 统一编号只给未关闭项占 `F` 号；已做／已废不占号，`F` 号不追求连续；台账关闭态的映射行直接从活账删除，不在本分支保留关闭档（查旧号历史走 git 历史或仓外归档）。
- 旧前缀编号只允许出现在台账的「旧号→F 号」映射表；正文不写旧号。
- 七份活档分工：`README` 索引与维护方法，`status` 现状，`handover` 交接，`pending` 待拍，`workplan` 施工，`ledger` 约束与未关闭映射，`conclusions` 本档。
- 活档条目状态只有四类：待拍、已定待施工、台账·判据、未核实（证据不足另标「未核实」）；已做／已废条目不入活档。
- 维护规矩写在 [`README.md`](README.md) §6：活档只留现行与未完成，关闭即删，归档出分支，收口按 §6.4 体检；刷账只由主会话做，多窗不同时写本目录。

## 2. 归档与本地仓

- 历史旧档归档在本机仓外，不进本分支，不写本机路径；仍有价值的参考已收进 `reports/` 与 `reference/`，旧档链接已删。
- 只改活动引用；不做旧名 junction，不逐份修历史档自指。
- `style-audit-progress.md` 原地不动：外部审计脚本硬编码读取该路径。
- `docs/design` 本地继续被主仓默认分支忽略；本地独立 git 仓用于本地提交，对外以工作树快照进主仓分支，不带本目录 `.git`、`local/` 与 `handover.md`；发布规矩见 [`README.md`](README.md) §8。
- `AGENTS.md` 只留本地，不进主仓版本库。

## 3. 本机私有工作方式

- 本机私有工作方式不入公开档，也不进本地仓与发布分支；公开档只记与工具无关的项目口径。

## 4. 仓库形状与检查

- 五仓：接口包、TG 适配器、随包 ai／grant／help、demo 插件；入口统一 `entry.py`，常量在 SDK，宿主、打包、扫描器同引一处。
- 适配器根只留统一职责件，支撑件与平台独有机制进 `_internal/`，`features/` 撤销；不设 `declaration.py`；`assets/` 可选。
- 插件根保留 `entry.py`、`declaration.py`、`_routes.py`、`assets/`；处理函数进 `_internal/<业务>/handlers.py`，文案进同组 `texts.py`；业务组可为包或模块；跨业务公共层叫 `_internal/shared/`；回执用单文件 `_internal/receipt.py`。
- `assets/` 只收「模块名 资源名」两段式可安装资源；模板等随代码目录的文件走 `FieldSpec.template`，不进 `assets`。
- 扫描器有「仓形状」第十五节；函数体 80 行硬拆保留，250 行只作阅读广度，不是判据；入口 300 行硬线已撤，扫描器无此判据（`_wire_signals` 现体约 63 行）；耦合度与分模块／分包起名随 dev11 发布前普查（`F-230`）。
- 本体分层契约以 `.importlinter` 为准；SDK 最底层、零第三方依赖；契约与文档的层数差异仍待核。
- 五项闸门统一从主仓入口跑；`pytest.ini` 收 `devtools/tests finshin`；pyright 不再排除 `finshin/plugin`；迁移 AST 由宿主用例按 `**/src/migration` 通扫。
- 主仓迁移树为 `src/migration/`，执行器与渲染器在 `src/system/_migration_runner/`；旧 `src/_migration/`、`src/data/_migrations/` 均不再作为落点。
- packaging 保留三个 `main` 入口（构建、启动器、在线目录）；发布包为 zip + 冻结启动器；SDK 版本按 0.4.0 收口。

## 5. SDK 公开面与冻结形状

- SDK 门面纯代发；`re`、`_version` 与七个常量搬 `_constants.py`。
- `SDK_DISTRIBUTION` 冻结稿定为 SDK 单源，宿主转发删除、六服务直取，`gen_release` 独立拷贝由单测钉同串。
- 注入件走绑定级单入口：宿主侧 `HostServices` 数据载体 + 一次 `bind_host_services(...)`（两个装配时点各一次）；公开函数签名不变，载体不进 SDK 门面。`BundledTools` 只向随包插件发 `catalog`／`describe`／`grant` 三只私有件；`GrantAdmin` 为私有写入口。
- `GrantRepository` 三形状并成 SDK 单 Protocol；`NetworkClient` 由 Protocol 改 ABC，宿主 `BaseClient` 继承它。
- `assemble(view, platform, media_dir)`，`view` 为 `SourceConfig`，不新增视图类型；`CredentialSpec` 改 `section` + `fields`，`instance_code` 收键值表；生效代理从视图派生，探测结论不进 `assemble`。
- `Moment` 增 `ENGINE_STOPPING`；AI 插件同一 handler 挂启动与停机，按 `event.moment` 分支，字段有真实读者。引擎退出与进程级 `shutdown_all` 各走各的，不串一条链。
- `guard` 原判撤面但重列待拍，未拍前不动。SDK 原子写只留 `write_text_atomic` 公开，`write_bytes_atomic` 收包内；宿主保留自己的字节实现。SDK 指纹整份撤，help 自备 `hashlib`；`text_digest`／`lines_digest` 不再作为公开面。
- 帧原语与 `KIND_LABELS` 留公开；`clean_name` 撤面收内部，宿主日志侧副本如何取仍待拍。
- 权限判定 `owner_id`／`is_admin`／`bind_access` 留 `_access.py`；`add_admin`／`remove_admin`／`list_admins` 从门面撤下，grant 私有导入，授权写操作归 grant。
- 命令权限：`/grant`／`/ungrant` 只 OWNER，`/history`／`/clear` 要 ADMIN；`/grant` 只认模板来的数字 id，mention／@ 解析不做；不带 id 时按 `principal.key` 挂分步待输入，只认正整数，`-1` 取消。分步遇重名、撤销不存在 id、写库失败都不终止，只有名单真变动或取消才结束；直带 id 失败也保留待输入，无超时，模块级 dict 重启自然清空。授权键只用本平台用户 id、不分容器；判档走 `role_of`，命令用 `require_role`。
- 插件档位进契约：`PluginDeclaration.priority` 用 `PluginPriority` 的 `FIRST`／`NORMAL`／`LAST`，只有 `finshin-bundled-*` 可写非 `NORMAL`；宿主按声明排序，不用写死表。
- 四死字段全删：`PluginManifestDTO.module`／`distribution`／`version`、`TaskItem.sequence`；`module` 两读方改读 `entry`，`installed_plugins` 排序改 `item.name`，SQL 列 `task.sequence` 不动。
- 下载件声明（2026-12-14 拍定）：`ToolSpec` 只留 `name`／`path`／`member`；`name` 兼落位文件名（Windows 补 `.exe`），`path` 是 GitHub 仓内相对路径、末段后缀定解包方式，`member` 仅压缩包用。基址与镜像从根 pyproject 取，v1 只支持 GitHub；删作者写的 `sha256`，完整性按轮子同法——取 GitHub 自报的资产 digest 核，取不到再自算记本机索引，不写串。

## 6. 适配器、命令与媒体形状

- 命令前缀、命令名、片段顺序、开关名与值解析整组在 SDK；适配器不剥 `@`，`/help@本机` 按命令名判写法错；不考多 bot 环境。
- `-1` 只在分步输入认；开关名只认「一个短横 + 一个英文字母」，区分大小写。
- 不订阅编辑消息与回调；不认图片说明里的命令与点名；服务消息与未入词表内容入口丢弃；`video_note` 归 `VIDEO`；内容保留七类。
- 相册同批按 `(chat_id, media_group_id)` 并组，组内按 `message_id` 排序，一组一条事件；不加定时器。相册不记不传组号，不建消息 id 映射，也不落本地摘要行。
- 图文统一成三件：正文块、媒体块、摘要；摘要按种类计数，附文单独计字数；`ContentDTO.text` 与 `media` 保留作来源。
- 容器码契约留 SDK，拼拆实现全归适配器；来源身份只认 `pyproject.toml` 的 `project.name`，宿主解析种类与短名，`finshin-adapter-tg` → `adapter.tg`，`finshin-plugin-ai` → `plugin.ai`；平台码与入口点键对齐短名。
- 外部格式词表留 SDK：`PROJECT_MANIFEST_FILE`、`PLUGIN_DECLARATION_FILE`、`ADAPTER_ENTRY_GROUP`、`ADAPTER_ENTRY_ATTR`；读取、解析、校验归本体。
- 外发只留 `send(content, *, quote=False)` 与 `respond(content)`；删 `reply`／`answer`；出站提及下线，引用锚统一走 `reply_ref`。
- 音频出口 TG 先 `send_voice`，失败降 `send_audio`，再失败降 `send_document`；降级只在发送端，不改事件类型，网络错误不降档。
- 点名只认平台结构化 at／mention，不用用户名扫正文；QQ 待接线补测。
- 会话作用域只留私聊与群，频道不接；`ChatScope.UNKNOWN` 不保留（现码尚未落）。
- 探测预算字段只作界面与日志展示，超时行为归适配器；TG 保留硬超时。
- 配置保存即应用：插件来源重造快照并 `bind_config(view)`，发 `CONFIG_APPLIED`；适配器来源写盘记待重启，关闭面板时重启一次再发。启动只查待应用戳，有戳才补跑。`CONFIG_VERIFIED`、`IDENTITY_CHANGED` 撤。`SourceDeclaration.probes` 为元组，保存时只跑 `covers` 命中的 plan。
- 适配器分三层：共享定型层在 SDK（事件外壳、消息定位、外发负载、交互端口、适配器抽象、注入件门面）；平台实现层在各平台 `src/` 根（命令解析、种类归一、点名、被引、外发降级、凭证、探测、路由）；平台专属机制进包内 `_internal/`，不另开 `features/`。`fetch_media` 属共享层端口，`reply_media` 属共享层事件字段。
- 排队：每人每命令排队，不同人可并行；AI 例外按容器串，账本仍按人。串行锁归宿主，串行键 `f"{principal_key}.{kind}"`；等待静默不回执，容量闸不做。`TaskQueue`／`TaskItem` 各留一个名字，不引入 `BaseQueue`／`BaseTask`。身份从 `[project].name` 解析短名，`kind` 为「短名.动作」，不做枚举。
- 断电：开机把 `task` 的 `pending`／`running` 全刷 `failed`，未开跑同样刷，只记账不回执；各插件查本短名 `failed` 行自行回执；`fail_dead` 撤，`pending_items(短名)` 只取本趟未交代项。长任务断电不续跑。
- 字体留本体、随 zip 走；`assets/font.ttf` 留、`seguiemj.ttf` 删；帮助图与仪表盘同读一只字体，help 按自身 `SourceConfig.data_dir` 自拼路径。

## 7. 数据、消息与缓存

- 消息表九项：平台、容器、消息号、发送人 id、发送时昵称、时间、文字正文、媒体清单（种类／大小／附文，按事件顺序）、被引五项（发送人 id／名／正文／种类／是否 bot）；删冗余「作用域」；接口名 `MessageStore`，取一条用 `fetch_message(ref)`。
- 消息行保留 7 天／每容器 10,000 行；媒体缓存总量 512 MiB，超限从最旧删；孤儿与残留临时件满 1 小时删；每小时扫一次，启动不先扫；两条清理不合并。
- 入站零下载，要用才取；`fetch_media(ref)` 回该条消息全部媒体、按事件清单顺序，调用方按位置挑；缓存名用 sha256 前 16 位十六进制。
- 适配器只私存「消息号＋顺序 → 平台句柄」；公开字段归宿主消息表。TG `file_id` 作适配器私有列随表落库，不留进程内存缓冲；原进程级 `PhotoIdCache` 撤。
- 取图发现本地文件没了，当场让适配器重下；每小时清扫删无消息行指向的缓存文件；缓存按内容命名，删前看全部引用行。
- 旧会话不搬：`media_asset` 与三张旧会话表直接删，旧 AI 上下文不导入；宿主不再读写插件库。
- 随包插件允许自带私有库自建表，外部插件仍禁；不走宿主 `ensure_data`；迁移按版本目录、`DATABASE_MIGRATIONS` 只删，建表归子仓；迁移前整库备份留 3 份。
- 插件唯一可写 `data/<短名>/`；禁 import 宿主 `data` 与 `PySide6`；插件不写 DDL、不写迁移，新增数据能力由宿主加表＋迁移＋SDK 协议承载（bundled 私有库例外）。
- `content_marks(event)` 共享函数：有文字先标种类、同种只标一次、无文字算纯媒体；`media_marks` 正文带数 `[图片 1张]`，被引仍光秃。`ContentKind` 不加 `MIXED`。
- `slot` 已撤回，公开面不设此字段；适配器私存「消息号＋顺序→平台句柄」。
- DB 迁移不设 `schema_version`；`DbChange(target)` 只删；宿主 20 条删除动作按表／索引／列／旧表顺序执行；缺失目标不备份、不删，直接按最新建表语句补表。

## 8. 迁移声明化

- 版本门面交单一 `MIGRATIONS` 序列，条目只认 `ConfigChange | PathChange`，一项一条，顺序即执行顺序；配置与文件各用各的类型，不并族。
- 配置族按 `before`／`after` 空侧推断改／删／增：改名、删除、补键；`value` 与两条件只服务增／补；条件只看存在性，空值算 `absent`；`notes` 与 `id` 为保留名；说明子表随段／来源整块走。
- 文件族 `PathChange`：前后都非空搬文件，同内容删旧，异内容弹 Windows 原生三键窗（覆盖先留 `.bak`、保留新删旧、取消停启）；前后一空推断删；增文件本轮不开；整份预检，任一冲突选停即整份不落盘。
- 库族 `DbChange(target)` 只删，`target` 带 table／column／index；宿主与插件库同形。
- 宿主提供统一 `apply_plan(instance, plan, report, resolve_conflict)`；子仓用例注入假 resolver 直接跑计划，不复制执行逻辑。
- 迁移类型与加载函数搬 `finshin_sdk.migration`；旧三型不留别名，`contracts` 不再导出。
- 条件字段名 `requires_present`／`requires_absent`；空值含缺失、`None`、纯空白、空列表、空表，`0`／`False` 算有值；同一键不可同时在两张条件表。
- AI 键改名只按真实段键：api 四项＋`plugin.AI.data.waiting`（dev8 实档在 `core.data`，宿主先搬）；`temperature` 只删旧 model 段；迁移报告用通用「补默认值」，不加文案字段；旧三型不留别名，迁移类型搬 `finshin_sdk.migration`。

### 8.1 内部步骤与入口线口径

- `installed_plugins` 是宿主清单读取的内部步骤：不进公开签名、不跨层交值，测试可直调私有；宿主与 demo 用例同批改 `_installed_plugins`。
- 入口 300 行硬线已撤：扫描器本无该判据，保留函数体 80 行硬拆与 250 行阅读广度口径。

## 9. 发布与流程

- 发布链去 `v`：`release_feed` 的 `v` 前缀容忍与清运行目录缓存已提前到 dev11 做（2026-12-16 用户定，原定正式号前）。
- 依赖节律：每季度一次全量升级、每月 `pip list --outdated`；每次发版前（dev 预发布／正式号切版前）再加一次全量升级窗，过五项闸门再走发布链。`uv.lock` 与升级窗同笔删 `.gitignore:28` 并入仓，只作开发环境基线。跨大版上界（httpx、pillow、aiohttp-socks）单独一轮破。内置 Python 3.11.9 是否抬版未定，单独拍（`F-220`）。
- commit 文案：正文带 `-` 要点、不用全角分号；新笔按 `docs/release-workflow.md` 写，旧史重写并入历史整理。
- CHANGELOG：用户无感清理默认不写；发布前对照最终 diff 修未发布段。
- 发布件不留批注。
- 发版、打 tag、建 release、建分支属共享动作，按用户当次授权执行。

## 10. 结论档只收现行口径

- 结论档只收现行口径；已做完的具体动作（逐笔执行记录、提交号、改动明细）不进正文，需要追溯时查 git 历史或仓外归档，不建关闭档、不写链接。

## 11. 全仓审查流水线（2026-12-13 用户定）

- **全量审查走分片**：真实审查面 792 个文本文件、93,591 行、约 100 万 token，单窗装不下，按模块切成片并行读；每片交结构化清单，交回主会话整合。
- **深模型只看候选表**：深模型只对已筛出的候选做架构级判断，不读全量源码；输入是候选表与架构约束，不是约 100 万 token 的源码。
- **推进时点**：全仓审查流水线（`F-228`）推到 dev11 发布前普查时再做，不在本轮排。四层方案（机器筛 → 分片人工读 → 整合 → 深模型只看候选表）作为已定口径留档，届时照此排。
- **分片口径已定**：沿用仓内既有档 6000 行一片，全量约 18～20 片；先剪枝 `runtime/`、`dist/`、各 `*_cache/` 再分片。

## 12. 随包插件版本与启动种子（2026-12-15 用户定）

- **一条启动链**：本体不写死随包插件版本。启动器从包根 `_finshin` 装种子 wheel；SDK 按 `pyproject.toml` 的 `sdk-version` 钉死并沿用现有指纹核验，进入 bootstrap 后不可改版本；随包插件的 seed wheel 只是首装、缺件或不兼容时的推荐版本，指纹核验沿用 SDK 同一套机制。
- **进去后同 adapter**：随包插件在在线目录与版本面板走同一条选版、装卸链路，只要与当前 SDK 区间不冲突就可以调整版本；启动器不得把已装且兼容的随包版本压回 seed。
- **硬判据**：依赖区间冲突优先于其他逻辑。安装/更新前必须核目录声明、wheel 元数据与当前 SDK 三者的 `finshin-sdk` 区间，缺声明、目录与实物不一致或当前 SDK 不满足即拒装；加载时同样拒载。随包短名仍只保留给 `finshin-bundled-*`，外部插件不得占用。
- **版本面板**：SDK 行只读、无安装按钮；随包插件有在线版本后与普通组件同样可查各版与选装。

## 13. 插件配置探测复用与运行期字段异常（2026-12-15）

- **AI 校验复用是公开契约**：SDK `ConnectionPlan.reuse_key` 写明「反映影响检查结论的输入，相同即可免测」；宿主 `_settings.py` 按 `ProbeRecord.reuse_key` 复用上次通过记录；AI 插件在 `build_api_plan` 把 `(base_url, api_key, model)` 交作 `reuse_key`。这不是 AI 插件私有写死，不需要另开公开面。
- **上游可用性变化不在当前 reuse_key 内**：同一 key 上游分组或模型可用性变化时，现有链仍复用上次生效记录，不自动重探；失效策略（TTL、失败后强制重验或配置项）待拍，见 `pending` 的 `F-237`。
- **运行期字段异常自动 setup 目前没有统一契约**：现有 `field_errors` 只走探测路径，宿主 `error_guard` 只接配置路径异常；插件运行期抛错不会自动定位字段并弹 setup。已定方向（2026-12-15 用户定）：插件决定用什么异常定位到哪个字段，SDK 定异常形状与报错，宿主收到后开 setup 并定位字段；施工排进 dev11 `workplan`。

## 14. 测试分组与 gates 菜单（2026-12-15）

- 测试分三组，单一清单 `devtools/test_groups.toml` 管分组与默认组：`core` 核心功能（长期稳定的对外行为与核心流程）、`shape` 形状回归（实现镜像、夹具堆叠、细分支与架构守卫）、`release` 本地发版（打包、装库、升级、GUI 与端到端重型用例）。
- 清单按 `order` 顺序首次认领文件，同一文件只归一组。新增的 `test_*.py` 没被 `core` 点名时自动归 `shape`；核心组只收能说清「这条红了说明什么」的长期契约与主流程，形状类放可选组，形状变了先改形状组而非拖慢默认闸门。
- `release` 组文件落在 `devtools/local_tests/`，该目录被版本库忽略，不进 `pytest.ini` 的 `testpaths`，并豁免 pyright、ruff 与规范扫描器；只由 `release` 组或直接点名路径跑，换机后按需重建。
- 默认 `python devtools/gates.py` 仍跑五步且 pytest 只跑 `core` 组；`--list` 动态列各组文件数与条数，`--menu` 数字选组，`--group` 指定组，可配 `--only pytest` 单跑；无交互参数保持默认标准闸门，自动化不受影响。
