状态：待施工

# 09 SDK 接口包（`finshin/sdk/src`）普查报告

只读调查窗。按 `00-统计方案.md` 的计数单位、类别代号与 D0-D4 判定执行；行号现读，路径相对仓根。

## 一、范围与基数

- 实扫：`finshin/sdk/src` 下全部 `.py` 共 **50** 个文件、**2754** 行（与基线 50 文件 / 约 2.8k 对齐）。
- 目录构成：顶层 17 个模块（`__init__.py`、`_access`、`_assembly`、`_atomic_write`、`_catalog`、`_commands`、`_describe`、`_digest`、`_error_guard`、`_link`、`_log`、`_network`、`_owner`、`_paths`、`_speaker`、`_steps`、`_task_queue`）+ `contracts` 15 + `domain` 12 + `domain/config` 3 + `dto` 7 + `exceptions` 2。
- 定义账：**218** 条计入（`class` 87、`def` 52 其中 `async def` 6、模块级可复用绑定 79）。另有 1 条纯转发别名 `_PluginHandler = ActionRun`（`contracts/_plugin.py:55`）按口径不计。
- 调用账：**78** 个使用点（名称级跨文件 50、抛出点 19、协议/契约成员 9）；按名被调对象 31 个，另有 4 个协议/契约宿主，合计 35。
- 重复候选：**16** 条（可合并 D0-D2 共 3、D3 边界副本 10、D4 同字面不同义 3）。
- 孤儿候选：**8** 个。
- 未覆盖项见 §6.5。
- 排除：`finshin/sdk/tests`、`finshin/sdk/build`（含 `build/lib/finshin_sdk` 副本）、`__pycache__`、`.venv/Lib/site-packages/finshin_sdk`（安装副本）。生成本报告不改生产码。

口径说明：

- 「跨文件引用」列按「任何跨文件引用（含类型注解、含经门面导入）」计，用于判断对象是否只在本文件内自用；与调用账「不计注解」口径不同，两列不可互相换算。
- 公开度：在 `finshin/sdk/src/__init__.py` 或五个子包门面（`contracts`、`domain`、`domain/config`、`dto`、`exceptions`）重新导出的，以及定义在门面或 `domain/ids.py` 的，记「公开」；其余记「私有」。

## 二、定义账

> 类别：EX/LOG/MSG/BTN/TOOL/TYPE/CFG/PATH/TASK/UI/PLUGIN/MIGRATE/OTHER；每个定义只归一个主类。方法不进账（§4.1 M-1 单列跨类同体方法）。本块无 BTN、UI、MIGRATE 对象。枚举成员数写备注。

| 类别 | 对象 | 文件:行 | 类型 | 公开度 | 跨文件引用 | 备注 |
| --- | --- | --- | --- | --- | --- | --- |
| PATH | `PROJECT_MANIFEST_FILE` | finshin/sdk/src/__init__.py:83 | const | 公开 | 跨文件 | 项目声明文件名 pyproject.toml |
| TYPE | `ADAPTER_KIND` | finshin/sdk/src/__init__.py:85 | const | 公开 | 跨文件 | 适配器种类 token adapter |
| TYPE | `PLUGIN_KIND` | finshin/sdk/src/__init__.py:86 | const | 公开 | 跨文件 | 插件种类 token plugin |
| PATH | `PROJECT_NAME_PATTERN` | finshin/sdk/src/__init__.py:89 | const | 公开 | 跨文件 | project.name 名形状正则 |
| PATH | `SDK_DISTRIBUTION` | finshin/sdk/src/__init__.py:94 | const | 公开 | 跨文件 | 发行件名 finshin-sdk |
| OTHER | `SDK_VERSION` | finshin/sdk/src/__init__.py:97 | const | 公开 | 跨文件 | 发行件版本号，装载期取 importlib.metadata |
| EX | `_UNBOUND` | finshin/sdk/src/_access.py:11 | const | 私有 | 同文件 | 注入件未绑定的 RuntimeError 文案，8 个模块各一份、文本各异 |
| OTHER | `_owner_of` | finshin/sdk/src/_access.py:13 | const | 私有 | 同文件 | 授权注入槽（单例） |
| OTHER | `_grants` | finshin/sdk/src/_access.py:14 | const | 私有 | 同文件 | 授权仓储注入槽（单例） |
| OTHER | `bind_access` | finshin/sdk/src/_access.py:17 | def | 公开 | 跨文件 | 宿主注入授权实现的绑定口 |
| OTHER | `owner_id` | finshin/sdk/src/_access.py:24 | def | 公开 | 跨文件 | 取实例主人 id；由 _commands 消费 |
| OTHER | `is_admin` | finshin/sdk/src/_access.py:31 | async def | 公开 | 跨文件 | 管理员判定；由 _commands 消费 |
| OTHER | `add_admin` | finshin/sdk/src/_access.py:38 | async def | 公开 | 跨文件 | 授权用户，返回是否新增 |
| OTHER | `remove_admin` | finshin/sdk/src/_access.py:48 | async def | 公开 | 跨文件 | 撤销授权，返回撤销前是否存在 |
| OTHER | `list_admins` | finshin/sdk/src/_access.py:58 | async def | 公开 | 跨文件 | 列出未到期授权 |
| PLUGIN | `PlatformAssembly` | finshin/sdk/src/_assembly.py:13 | class | 公开 | 跨文件 | 装配结果 DTO：adapter/report/background_loops/queued_actions |
| TOOL | `write_text_atomic` | finshin/sdk/src/_atomic_write.py:13 | def | 公开 | 跨文件 | 与本体 src/system/atomic_write.py 同体（D3） |
| TOOL | `write_bytes_atomic` | finshin/sdk/src/_atomic_write.py:21 | def | 公开 | 跨文件 | 与本体 src/system/atomic_write.py 同体（D3） |
| TOOL | `_discard` | finshin/sdk/src/_atomic_write.py:47 | def | 私有 | 同文件 | 失败临时件清理；与本体同体（D3） |
| EX | `_UNBOUND` | finshin/sdk/src/_catalog.py:10 | const | 私有 | 同文件 | 注入件未绑定的 RuntimeError 文案，8 个模块各一份、文本各异 |
| PLUGIN | `_fetch` | finshin/sdk/src/_catalog.py:12 | const | 私有 | 同文件 | 启用清单注入槽 |
| PLUGIN | `bind_plugin_catalog` | finshin/sdk/src/_catalog.py:15 | def | 公开 | 跨文件 | 启用清单绑定口 |
| PLUGIN | `plugin_catalog` | finshin/sdk/src/_catalog.py:23 | def | 公开 | 跨文件 | 取启用清单 |
| TYPE | `_P` | finshin/sdk/src/_commands.py:18 | const | 私有 | 同文件 | _commands 用的 ParamSpec |
| PLUGIN | `_has_help_flag` | finshin/sdk/src/_commands.py:21 | def | 私有 | 同文件 | 私有助手：判命令带 -h |
| PLUGIN | `CommandMatch` | finshin/sdk/src/_commands.py:26 | class | 公开 | 跨文件 | 命令头匹配器；command_name 属性名与 PluginMark 键耦合 |
| PLUGIN | `role_of` | finshin/sdk/src/_commands.py:49 | async def | 公开 | 跨文件 | 权限档判定（主人/管理员/用户） |
| PLUGIN | `require_role` | finshin/sdk/src/_commands.py:62 | def | 公开 | 跨文件 | 权限守卫装饰器，把档位挂到 wrapper |
| EX | `_UNBOUND` | finshin/sdk/src/_describe.py:8 | const | 私有 | 同文件 | 注入件未绑定的 RuntimeError 文案，8 个模块各一份、文本各异 |
| EX | `_describe` | finshin/sdk/src/_describe.py:10 | const | 私有 | 同文件 | 报错文案函数注入槽 |
| EX | `bind_describe` | finshin/sdk/src/_describe.py:13 | def | 公开 | 跨文件 | 报错文案绑定口 |
| EX | `describe_error` | finshin/sdk/src/_describe.py:19 | def | 公开 | 跨文件 | 取异常那句给人看的话 |
| TOOL | `_LINES_JOIN` | finshin/sdk/src/_digest.py:11 | const | 私有 | 同文件 | 行连接符；改它等于换一份账 |
| TOOL | `text_digest` | finshin/sdk/src/_digest.py:14 | def | 公开 | 跨文件 | 与本体 src/system/digest.py 同用途（D3） |
| TOOL | `lines_digest` | finshin/sdk/src/_digest.py:19 | def | 公开 | 跨文件 | 与本体 src/system/digest.py 同用途（D3） |
| TYPE | `_P` | finshin/sdk/src/_error_guard.py:14 | const | 私有 | 同文件 | TypeVar/ParamSpec |
| TYPE | `_T` | finshin/sdk/src/_error_guard.py:15 | const | 私有 | 同文件 | TypeVar/ParamSpec |
| TYPE | `_Report` | finshin/sdk/src/_error_guard.py:18 | const | 私有 | 同文件 | 反馈去向类型别名 |
| TYPE | `_Stage` | finshin/sdk/src/_error_guard.py:21 | const | 私有 | 同文件 | 步骤名类型别名 |
| TOOL | `_text_of` | finshin/sdk/src/_error_guard.py:24 | def | 私有 | 同文件 | 本体 src/utils/error_guard.py 留同体副本（D3） |
| TOOL | `guard` | finshin/sdk/src/_error_guard.py:29 | def | 公开 | 跨文件 | 异常兜底装饰器；本体留同体副本（D3） |
| TYPE | `_FailureSink` | finshin/sdk/src/_link.py:9 | const | 私有 | 同文件 | 断链失败回调节类型别名 |
| TYPE | `_RecoverySink` | finshin/sdk/src/_link.py:10 | const | 私有 | 同文件 | 恢复回调节类型别名 |
| EX | `_UNBOUND` | finshin/sdk/src/_link.py:12 | const | 私有 | 同文件 | 注入件未绑定的 RuntimeError 文案，8 个模块各一份、文本各异 |
| OTHER | `_on_failure` | finshin/sdk/src/_link.py:14 | const | 私有 | 同文件 | 断链失败回调注入槽 |
| OTHER | `_on_recovery` | finshin/sdk/src/_link.py:15 | const | 私有 | 同文件 | 恢复回调注入槽 |
| OTHER | `bind_link_report` | finshin/sdk/src/_link.py:18 | def | 公开 | 跨文件 | 断链上报绑定口 |
| OTHER | `link_down` | finshin/sdk/src/_link.py:25 | def | 公开 | 跨文件 | 报一次网络层失败 |
| OTHER | `link_up` | finshin/sdk/src/_link.py:32 | def | 公开 | 跨文件 | 报一次成功 |
| LOG | `LogLevel` | finshin/sdk/src/_log.py:10 | class | 公开 | 跨文件 | 枚举 3 成员 DEBUG/INFO/ERROR |
| LOG | `_LogSink` | finshin/sdk/src/_log.py:19 | const | 私有 | 同文件 | 日志实现类型别名 |
| EX | `_UNBOUND` | finshin/sdk/src/_log.py:21 | const | 私有 | 同文件 | 注入件未绑定的 RuntimeError 文案，8 个模块各一份、文本各异 |
| LOG | `_sink` | finshin/sdk/src/_log.py:23 | const | 私有 | 同文件 | 日志注入槽 |
| LOG | `bind_logger` | finshin/sdk/src/_log.py:26 | def | 公开 | 跨文件 | 日志实现绑定口 |
| LOG | `log` | finshin/sdk/src/_log.py:32 | def | 公开 | 跨文件 | 写一行日志，来源名分派 |
| EX | `_UNBOUND` | finshin/sdk/src/_network.py:8 | const | 私有 | 同文件 | 注入件未绑定的 RuntimeError 文案，8 个模块各一份、文本各异 |
| TOOL | `_client` | finshin/sdk/src/_network.py:10 | const | 私有 | 同文件 | 网络客户端注入槽 |
| TOOL | `bind_network` | finshin/sdk/src/_network.py:13 | def | 公开 | 跨文件 | 网络客户端绑定口 |
| TOOL | `network_client` | finshin/sdk/src/_network.py:19 | def | 公开 | 跨文件 | 取网络客户端；宿主 BaseClient 按形状实现 |
| MSG | `OWNER_PLACEHOLDER` | finshin/sdk/src/_owner.py:6 | const | 公开 | 跨文件 | 人设模板占位符 {OWNER_ID}；与 persona.md 同字面 |
| TOOL | `inject_owner` | finshin/sdk/src/_owner.py:9 | def | 公开 | 跨文件 | 把主人 id 填进占位符 |
| EX | `_UNBOUND` | finshin/sdk/src/_paths.py:9 | const | 私有 | 同文件 | 注入件未绑定的 RuntimeError 文案，8 个模块各一份、文本各异 |
| PATH | `HostPaths` | finshin/sdk/src/_paths.py:13 | class | 公开 | 跨文件 | 成品路径 DTO：help_image/help_digest/font_file |
| PATH | `_bound` | finshin/sdk/src/_paths.py:21 | const | 私有 | 同文件 | 路径注入槽 |
| PATH | `bind_paths` | finshin/sdk/src/_paths.py:24 | def | 公开 | 跨文件 | 路径绑定口 |
| PATH | `host_paths` | finshin/sdk/src/_paths.py:30 | def | 公开 | 跨文件 | 取成品路径 |
| MSG | `_ASSISTANT_SLOT` | finshin/sdk/src/_speaker.py:16 | const | 私有 | 同文件 | 标注位 assistant；与 ChatRole.ASSISTANT 同字面 |
| MSG | `_QUOTE_SLOT` | finshin/sdk/src/_speaker.py:17 | const | 私有 | 同文件 | 引用槽词 |
| MSG | `_LINK_SLOT` | finshin/sdk/src/_speaker.py:18 | const | 私有 | 同文件 | 链接槽词 |
| MSG | `_MARK` | finshin/sdk/src/_speaker.py:21 | const | 私有 | 同文件 | 标注帧 [{slot}]；与 persona.md 逐字耦合 |
| MSG | `_QUOTE` | finshin/sdk/src/_speaker.py:22 | const | 私有 | 同文件 | 引用帧模板；与 persona.md 逐字耦合 |
| MSG | `KIND_LABELS` | finshin/sdk/src/_speaker.py:25 | const | 公开 | 跨文件 | 媒体种类词表 5 项：图片/文档/音频/动图/视频 |
| MSG | `_KIND_DEFAULT` | finshin/sdk/src/_speaker.py:32 | const | 私有 | 同文件 | 词表外种类的兜底词「媒体」 |
| TOOL | `_NAME_SEPARATORS` | finshin/sdk/src/_speaker.py:35 | const | 私有 | 同文件 | 名称合法间隔符表 |
| TOOL | `_SPACE_RUN` | finshin/sdk/src/_speaker.py:36 | const | 私有 | 同文件 | 连续空白正则 |
| TOOL | `_UNICODE_FORM` | finshin/sdk/src/_speaker.py:39 | const | 私有 | 同文件 | 全角归一形式 NFKC |
| MSG | `_MARK_WORDS` | finshin/sdk/src/_speaker.py:42 | const | 私有 | 同文件 | 遮名标记词表 9 项（槽词＋种类词） |
| TOOL | `_MASK` | finshin/sdk/src/_speaker.py:51 | const | 私有 | 同文件 | 遮位字符 * |
| TOOL | `_MASK_RUN` | finshin/sdk/src/_speaker.py:52 | const | 私有 | 同文件 | 连续遮位正则 |
| TOOL | `clean_name` | finshin/sdk/src/_speaker.py:55 | def | 公开 | 跨文件 | 清洗显示名（空白折叠、字符白名单、标记词遮星） |
| TOOL | `_folded_form` | finshin/sdk/src/_speaker.py:67 | def | 私有 | 同文件 | 折叠形与原文下标 |
| TOOL | `_mask_marks` | finshin/sdk/src/_speaker.py:84 | def | 私有 | 同文件 | 标记词遮星 |
| TOOL | `_mark_spans` | finshin/sdk/src/_speaker.py:101 | def | 私有 | 同文件 | 标记词起止下标 |
| TOOL | `_speaker_slot` | finshin/sdk/src/_speaker.py:113 | def | 私有 | 同文件 | 标注方括号内容（名|id） |
| TOOL | `speaker_mark` | finshin/sdk/src/_speaker.py:119 | def | 公开 | 跨文件 | 拼发言人标注 |
| TOOL | `quote_block` | finshin/sdk/src/_speaker.py:127 | def | 公开 | 跨文件 | 拼引用块 |
| TOOL | `bot_quote_block` | finshin/sdk/src/_speaker.py:137 | def | 公开 | 跨文件 | 拼机器人自身引用块 |
| TOOL | `media_mark` | finshin/sdk/src/_speaker.py:144 | def | 公开 | 跨文件 | 拼媒体种类占位 |
| TOOL | `link_mark` | finshin/sdk/src/_speaker.py:152 | def | 公开 | 跨文件 | 拼链接占位 |
| TYPE | `CardT` | finshin/sdk/src/_steps.py:13 | const | 私有 | 同文件 | StepFlow 泛型参数 TypeVar |
| TASK | `_CARDS` | finshin/sdk/src/_steps.py:16 | const | 私有 | 同文件 | 分步卡片进程内存储（单例表） |
| TASK | `StepFlow` | finshin/sdk/src/_steps.py:19 | class | 公开 | 跨文件 | 分步输入流程（hold/card/discard/awaits/route） |
| TASK | `handle_command` | finshin/sdk/src/_steps.py:83 | async def | 公开 | 跨文件 | 按声明绑输入并推进流程；声明无此命令抛 ValueError |
| EX | `_UNBOUND` | finshin/sdk/src/_task_queue.py:8 | const | 私有 | 同文件 | 注入件未绑定的 RuntimeError 文案，8 个模块各一份、文本各异 |
| TASK | `_queue` | finshin/sdk/src/_task_queue.py:10 | const | 私有 | 同文件 | 任务队列注入槽 |
| TASK | `bind_task_queue` | finshin/sdk/src/_task_queue.py:13 | def | 公开 | 跨文件 | 任务队列绑定口 |
| TASK | `task_queue` | finshin/sdk/src/_task_queue.py:19 | def | 公开 | 跨文件 | 取任务队列；宿主 _HostTaskQueue 按形状实现 |
| TYPE | `GrantRepository` | finshin/sdk/src/contracts/_access.py:11 | class | 公开 | 跨文件 | 授权仓储协议 4 成员；宿主 core/_repository.py 另立同名 ABC（D3） |
| TYPE | `RouteSink` | finshin/sdk/src/contracts/_adapter.py:15 | class | 公开 | 跨文件 | 路由挂载口协议（include_router） |
| TYPE | `RouterBuilder` | finshin/sdk/src/contracts/_adapter.py:22 | const | 公开 | 跨文件 | 路由编译函数别名 |
| TYPE | `InteractionPort` | finshin/sdk/src/contracts/_adapter.py:25 | class | 公开 | 跨文件 | 交互端口 ABC（send_message/probe_existence） |
| TYPE | `BaseAdapter` | finshin/sdk/src/contracts/_adapter.py:49 | class | 公开 | 跨文件 | 平台适配器 ABC（8 个抽象成员，取读写口子） |
| CFG | `CredentialSpec` | finshin/sdk/src/contracts/_assembly.py:16 | class | 公开 | 跨文件 | 凭证声明：label/desc/invalid/item/instance_code |
| PLUGIN | `AdapterParts` | finshin/sdk/src/contracts/_assembly.py:34 | class | 公开 | 跨文件 | 适配器入口四件：source/assemble/engine_preload/credential |
| PLUGIN | `CapabilityCall` | finshin/sdk/src/contracts/_capability.py:13 | class | 公开 | 跨文件 | 召唤能力：say 回调 |
| TYPE | `_T` | finshin/sdk/src/contracts/_config.py:12 | const | 私有 | 同文件 | SourceConfig.get 的 TypeVar |
| CFG | `covers_hit` | finshin/sdk/src/contracts/_config.py:15 | def | 公开 | 跨文件 | 覆盖项与改动项交集判定 |
| CFG | `FieldCondition` | finshin/sdk/src/contracts/_config.py:23 | class | 公开 | 跨文件 | 字段显隐条件 key/values |
| CFG | `FieldSpec` | finshin/sdk/src/contracts/_config.py:35 | class | 公开 | 跨文件 | 配置项结构（14 字段，含 options/bounds/visible_when/template） |
| CFG | `SectionSpec` | finshin/sdk/src/contracts/_config.py:62 | class | 公开 | 跨文件 | 配置段结构 section/title/fields |
| CFG | `SourceConfig` | finshin/sdk/src/contracts/_config.py:73 | class | 公开 | 跨文件 | 按项读取来源配置协议（8 成员） |
| CFG | `ProbeSpec` | finshin/sdk/src/contracts/_config.py:120 | class | 公开 | 跨文件 | 一轮探测计划 run/covers |
| CFG | `SourceDeclaration` | finshin/sdk/src/contracts/_config.py:132 | class | 公开 | 跨文件 | 来源声明；__post_init__ 校验 probe covers |
| TYPE | `HandlerContext` | finshin/sdk/src/contracts/_context.py:11 | class | 公开 | 跨文件 | 处理上下文；send/respond 两成员 |
| TOOL | `_to_payload` | finshin/sdk/src/contracts/_context.py:42 | def | 私有 | 同文件 | 文字归一为外发负载（私有助手） |
| PLUGIN | `PluginManifestDTO` | finshin/sdk/src/contracts/_manifest.py:12 | class | 公开 | 跨文件 | 插件清单 DTO：name/module/deps/declaration |
| CFG | `_DEFAULT_TIMEOUT` | finshin/sdk/src/contracts/_network.py:10 | const | 私有 | 同文件 | 请求默认超时 90.0；与宿主 _client 同值（D3 值副本） |
| CFG | `_CONNECT_TIMEOUT` | finshin/sdk/src/contracts/_network.py:11 | const | 私有 | 同文件 | 建连超时 10.0；与宿主同值（D3 值副本） |
| TYPE | `NetworkClient` | finshin/sdk/src/contracts/_network.py:14 | class | 公开 | 跨文件 | 网络协议 3 成员；宿主 BaseClient 按形状实现，无按名消费者 |
| CFG | `ConfigValues` | finshin/sdk/src/contracts/_plan.py:13 | const | 公开 | 跨文件 | 段名→键名→值 的映射别名 |
| CFG | `FieldErrors` | finshin/sdk/src/contracts/_plan.py:14 | const | 公开 | 跨文件 | 字段身份→文案 的映射别名 |
| TYPE | `ProbeContext` | finshin/sdk/src/contracts/_plan.py:18 | class | 公开 | 跨文件 | 一次探测输入 data/source/credential/system_proxy |
| TYPE | `RowStatus` | finshin/sdk/src/contracts/_plan.py:33 | class | 公开 | 跨文件 | 枚举 4 成员：pending/ok/fail/skip |
| TYPE | `ProbeResult` | finshin/sdk/src/contracts/_plan.py:46 | class | 公开 | 跨文件 | 单通道结果 accepted/detail/field_errors/effective |
| TYPE | `ProbeChannel` | finshin/sdk/src/contracts/_plan.py:62 | class | 公开 | 跨文件 | 候选通道 row_id/label/budget/run |
| TYPE | `ProbeRow` | finshin/sdk/src/contracts/_plan.py:78 | class | 公开 | 跨文件 | 进度表一行 row_id/title/status/detail |
| TYPE | `ProbeOutcome` | finshin/sdk/src/contracts/_plan.py:88 | class | 公开 | 跨文件 | 一轮汇总 accepted/accepted_row/results |
| CFG | `PlanVerdict` | finshin/sdk/src/contracts/_plan.py:101 | class | 公开 | 跨文件 | 收尾裁决 field_errors/fatal/failure_detail/notice/warning |
| CFG | `ConnectionPlan` | finshin/sdk/src/contracts/_plan.py:119 | class | 公开 | 跨文件 | 连通检查计划 rows/channels/reuse_key/finish |
| TYPE | `BackgroundLoop` | finshin/sdk/src/contracts/_plugin.py:17 | const | 公开 | 跨文件 | 后台循环类型别名 |
| TYPE | `RouteMatcher` | finshin/sdk/src/contracts/_plugin.py:18 | const | 公开 | 跨文件 | 路由谓词类型别名 |
| PLUGIN | `Moment` | finshin/sdk/src/contracts/_plugin.py:21 | class | 公开 | 跨文件 | 枚举 2 成员：ENGINE_STARTING/CONFIG_APPLIED |
| PLUGIN | `MomentEvent` | finshin/sdk/src/contracts/_plugin.py:33 | class | 公开 | 跨文件 | 时机召唤 DTO moment/capability |
| TYPE | `MomentRun` | finshin/sdk/src/contracts/_plugin.py:40 | const | 公开 | 跨文件 | 时机回调别名 |
| TYPE | `ActionRun` | finshin/sdk/src/contracts/_plugin.py:41 | const | 公开 | 跨文件 | 动作回调别名 |
| PLUGIN | `QueuedAction` | finshin/sdk/src/contracts/_plugin.py:45 | class | 公开 | 跨文件 | 动作声明 kind/run |
| PLUGIN | `MessageRoute` | finshin/sdk/src/contracts/_plugin.py:59 | class | 公开 | 跨文件 | 路由声明 predicate/handler |
| PLUGIN | `EventSubscription` | finshin/sdk/src/contracts/_plugin.py:70 | class | 公开 | 跨文件 | 时机订阅；__post_init__ 校验 covers 与时机 3 条 |
| PLUGIN | `PluginContract` | finshin/sdk/src/contracts/_plugin.py:92 | class | 公开 | 跨文件 | 插件契约；__post_init__ 校验订阅 covers |
| PLUGIN | `BasePlugin` | finshin/sdk/src/contracts/_plugin.py:112 | class | 公开 | 跨文件 | 插件入口基类（bind_config/contract） |
| PLUGIN | `FlagHelp` | finshin/sdk/src/contracts/_plugin.py:130 | class | 公开 | 跨文件 | 开关声明 name/desc/default |
| PLUGIN | `CommandHelp` | finshin/sdk/src/contracts/_plugin.py:145 | class | 公开 | 跨文件 | 命令声明 cmd/desc/flags/args/role |
| PLUGIN | `SectionHelp` | finshin/sdk/src/contracts/_plugin.py:163 | class | 公开 | 跨文件 | 帮助段 section/note/commands |
| PLUGIN | `PluginDeclaration` | finshin/sdk/src/contracts/_plugin.py:175 | class | 公开 | 跨文件 | 插件声明 title/summary/assets/help |
| TASK | `TaskItem` | finshin/sdk/src/contracts/_task.py:15 | class | 公开 | 跨文件 | 排队项 container_key/principal_key/kind/ctx/sequence |
| TASK | `TaskQueue` | finshin/sdk/src/contracts/_task.py:28 | class | 公开 | 跨文件 | 队列协议 5 成员；宿主 _HostTaskQueue 按形状实现，无按名消费者 |
| PATH | `ADAPTER_ENTRY_GROUP` | finshin/sdk/src/domain/_adapter.py:7 | const | 公开 | 跨文件 | 入口点组名 finshin.adapters |
| PATH | `ADAPTER_ENTRY_ATTR` | finshin/sdk/src/domain/_adapter.py:10 | const | 公开 | 跨文件 | 入口点属性名 parts；与 entry.py:parts 函数耦合 |
| TYPE | `_FLAG_NAME_RE` | finshin/sdk/src/domain/_command.py:14 | const | 私有 | 同文件 | 开关名形状正则 |
| TYPE | `FlagValue` | finshin/sdk/src/domain/_command.py:17 | const | 公开 | 跨文件 | 开关值三型别名 int/float/str |
| TYPE | `CommandFlag` | finshin/sdk/src/domain/_command.py:20 | class | 公开 | 跨文件 | 枚举 1 成员：HELP = -h |
| TYPE | `StepInput` | finshin/sdk/src/domain/_command.py:30 | class | 公开 | 跨文件 | 枚举 1 成员：STOP = -1 |
| TYPE | `BoundCommand` | finshin/sdk/src/domain/_command.py:40 | class | 公开 | 跨文件 | 绑定结果 flags/args |
| TYPE | `BindFailure` | finshin/sdk/src/domain/_command.py:54 | class | 公开 | 跨文件 | 绑定失败现场 flag/got |
| TOOL | `is_flag_name` | finshin/sdk/src/domain/_command.py:65 | def | 公开 | 跨文件 | 开关名形状判定 |
| TOOL | `_cast` | finshin/sdk/src/domain/_command.py:73 | def | 私有 | 同文件 | 按默认值类型收开关值 |
| TOOL | `bind_command` | finshin/sdk/src/domain/_command.py:87 | def | 公开 | 跨文件 | 按声明绑定命令片段 |
| TOOL | `make_container` | finshin/sdk/src/domain/_container.py:10 | def | 公开 | 跨文件 | 会话容器归一（g/u 前缀） |
| TYPE | `ContentKind` | finshin/sdk/src/domain/_content.py:9 | class | 公开 | 跨文件 | 枚举 7 成员：text/photo/document/audio/animation/video/unknown |
| TYPE | `ChatScope` | finshin/sdk/src/domain/_platform.py:12 | class | 公开 | 跨文件 | 枚举 3 成员：private/group/unknown |
| TOOL | `make_profile_key` | finshin/sdk/src/domain/_platform.py:23 | def | 公开 | 跨文件 | 拼实例身份码 platform.account |
| TOOL | `platform_of_key` | finshin/sdk/src/domain/_platform.py:31 | def | 公开 | 跨文件 | 从身份码解析平台码 |
| PLUGIN | `PluginPriority` | finshin/sdk/src/domain/_plugin.py:11 | class | 公开 | 跨文件 | 枚举 3 成员：FIRST/NORMAL/LAST（0/10/50） |
| PLUGIN | `PluginClaim` | finshin/sdk/src/domain/_plugin.py:23 | class | 公开 | 跨文件 | 命令名抢占记录 name/commands |
| PLUGIN | `CommandTaken` | finshin/sdk/src/domain/_plugin.py:34 | class | 公开 | 跨文件 | 被抢命令与归属 cmd/claimant |
| PATH | `PLUGIN_DECLARATION_FILE` | finshin/sdk/src/domain/_plugin.py:44 | const | 公开 | 跨文件 | 声明文件名 declaration.py |
| PLUGIN | `PluginMark` | finshin/sdk/src/domain/_plugin.py:47 | class | 公开 | 跨文件 | 枚举 2 成员：COMMAND_NAME/COMMAND_ROLE，键即被挂属性名 |
| TYPE | `ChatRole` | finshin/sdk/src/domain/_role.py:9 | class | 公开 | 跨文件 | 枚举 3 成员：system/user/assistant |
| TYPE | `CommandRole` | finshin/sdk/src/domain/_role.py:17 | class | 公开 | 跨文件 | 枚举 3 成员：OWNER/ADMIN/MEMBER（0/10/50） |
| TYPE | `_ChatTurn` | finshin/sdk/src/domain/_task.py:10 | const | 私有 | 同文件 | 单轮对话角色+文本别名 |
| TYPE | `TaskPayload` | finshin/sdk/src/domain/_task.py:11 | const | 公开 | 跨文件 | 对话轮次元组别名 |
| TASK | `is_own_action` | finshin/sdk/src/domain/_task.py:14 | def | 公开 | 跨文件 | 动作名归属判定 |
| TYPE | `TaskStatus` | finshin/sdk/src/domain/_task.py:24 | class | 公开 | 跨文件 | 枚举 4 成员：pending/running/succeeded/failed |
| CFG | `ConfigValue` | finshin/sdk/src/domain/config/_models.py:12 | const | 公开 | 跨文件 | 配置值四型别名 str/float/list[str]/None |
| CFG | `ConfigPathKey` | finshin/sdk/src/domain/config/_models.py:14 | const | 公开 | 同文件 | 配置项身份串 NewType；只在同文件 `dotted()` 构造与返回 |
| CFG | `ConfigPath` | finshin/sdk/src/domain/config/_models.py:18 | class | 公开 | 跨文件 | 配置项完整身份 source/section/key + dotted |
| CFG | `ConfigRef` | finshin/sdk/src/domain/config/_models.py:35 | class | 公开 | 跨文件 | 探测覆盖项 section/key |
| TYPE | `SessionKey` | finshin/sdk/src/domain/ids.py:10 | const | 公开 | 跨文件 | NewType(str) 联合键：会话 |
| TYPE | `MessageKey` | finshin/sdk/src/domain/ids.py:11 | const | 公开 | 跨文件 | NewType(str) 联合键：消息 |
| TYPE | `PrincipalKey` | finshin/sdk/src/domain/ids.py:12 | const | 公开 | 跨文件 | NewType(str) 联合键：主体 |
| TYPE | `TaskKey` | finshin/sdk/src/domain/ids.py:13 | const | 公开 | 跨文件 | NewType(str) 联合键：任务 |
| TYPE | `ChatId` | finshin/sdk/src/domain/ids.py:16 | const | 公开 | 跨文件 | NewType(str) 平台原始标识：聊天号 |
| TYPE | `UserId` | finshin/sdk/src/domain/ids.py:17 | const | 公开 | 跨文件 | NewType(str) 平台原始标识：用户号 |
| TYPE | `MessageId` | finshin/sdk/src/domain/ids.py:18 | const | 公开 | 跨文件 | NewType(str) 平台原始标识：消息号 |
| TYPE | `ContainerCode` | finshin/sdk/src/domain/ids.py:21 | const | 公开 | 跨文件 | NewType(str) 派生单段码：容器 |
| TYPE | `PlatformCode` | finshin/sdk/src/domain/ids.py:22 | const | 公开 | 跨文件 | NewType(str) 派生单段码：平台 |
| TYPE | `SourceCode` | finshin/sdk/src/domain/ids.py:23 | const | 公开 | 跨文件 | NewType(str) 派生单段码：来源 |
| TYPE | `ProfileKey` | finshin/sdk/src/domain/ids.py:24 | const | 公开 | 跨文件 | NewType(str) 派生单段码：实例身份 |
| PLUGIN | `AdapterManifestDTO` | finshin/sdk/src/dto/_adapter.py:13 | class | 公开 | 跨文件 | 外部适配器自描述清单 platform/deps/sdk_requires/entry |
| TYPE | `ContentDTO` | finshin/sdk/src/dto/_content.py:13 | class | 公开 | 跨文件 | frozen dataclass 快照：消息内容 |
| TYPE | `MediaEntryDTO` | finshin/sdk/src/dto/_content.py:25 | class | 公开 | 跨文件 | frozen dataclass 快照：媒体索引条目 |
| TYPE | `PrincipalDTO` | finshin/sdk/src/dto/_identity.py:19 | class | 公开 | 跨文件 | frozen dataclass 快照：会话主体 + dotted |
| TYPE | `MessageRefDTO` | finshin/sdk/src/dto/_identity.py:33 | class | 公开 | 跨文件 | frozen dataclass 快照：消息定位三元组 + dotted |
| TYPE | `OutboundPayloadDTO` | finshin/sdk/src/dto/_interaction.py:15 | class | 公开 | 跨文件 | frozen dataclass 快照：外发负载 |
| TYPE | `CommandDTO` | finshin/sdk/src/dto/_interaction.py:28 | class | 公开 | 跨文件 | frozen dataclass 快照：命令片段 |
| TYPE | `InboundEventDTO` | finshin/sdk/src/dto/_interaction.py:45 | class | 公开 | 跨文件 | frozen dataclass 快照：入站事件（16 字段） |
| TYPE | `MessageDTO` | finshin/sdk/src/dto/_session.py:13 | class | 公开 | 跨文件 | frozen dataclass 快照：单条会话消息 |
| TYPE | `SessionDTO` | finshin/sdk/src/dto/_session.py:24 | class | 公开 | 跨文件 | frozen dataclass 快照：会话快照 + dotted |
| TYPE | `SessionPatchDTO` | finshin/sdk/src/dto/_session.py:41 | class | 公开 | 跨文件 | frozen dataclass 快照：会话增量 |
| TYPE | `TaskDTO` | finshin/sdk/src/dto/_task.py:14 | class | 公开 | 跨文件 | frozen dataclass 快照：任务只读视图 + dotted |
| TYPE | `TaskRequestDTO` | finshin/sdk/src/dto/_task.py:31 | class | 公开 | 跨文件 | frozen dataclass 快照：任务创建请求 + dotted |
| TYPE | `TaskPatchDTO` | finshin/sdk/src/dto/_task.py:47 | class | 公开 | 跨文件 | frozen dataclass 快照：任务增量 |
| EX | `BotError` | finshin/sdk/src/exceptions/_contracts.py:17 | class | 公开 | 跨文件 | 异常族根；fatal 类变量控制兜底路由 |
| EX | `PluginError` | finshin/sdk/src/exceptions/_contracts.py:26 | class | 公开 | 跨文件 | 空族根；SDK 内无子类、无按名生产消费者（孤儿，见 §5） |
| EX | `ConnectivityError` | finshin/sdk/src/exceptions/_contracts.py:30 | class | 公开 | 跨文件 | 连接性异常基类；tg 在其下挂 10 个子类 |
| EX | `ServerUnreachableError` | finshin/sdk/src/exceptions/_contracts.py:34 | class | 公开 | 跨文件 | 走通代理仍连不上平台 |
| EX | `ProbeTimeoutError` | finshin/sdk/src/exceptions/_contracts.py:38 | class | 公开 | 跨文件 | 探测超预算 |
| EX | `ProbeCrashedError` | finshin/sdk/src/exceptions/_contracts.py:42 | class | 公开 | 跨文件 | 探测抛表外错 |
| EX | `NetworkError` | finshin/sdk/src/exceptions/_contracts.py:46 | class | 公开 | 跨文件 | 网络异常基类 |
| EX | `RequestTimeoutError` | finshin/sdk/src/exceptions/_contracts.py:50 | class | 公开 | 跨文件 | 请求超时 |
| EX | `ConnectionFailedError` | finshin/sdk/src/exceptions/_contracts.py:54 | class | 公开 | 跨文件 | 连接失败 |
| EX | `HTTPStatusError` | finshin/sdk/src/exceptions/_contracts.py:58 | class | 公开 | 跨文件 | __init__ 带 status_code/msg/cause |
| EX | `HTTPBodyError` | finshin/sdk/src/exceptions/_contracts.py:71 | class | 公开 | 跨文件 | __init__ 带 body |
| EX | `DomainError` | finshin/sdk/src/exceptions/_contracts.py:82 | class | 公开 | 跨文件 | 领域异常基类 |
| EX | `MessageVanishedError` | finshin/sdk/src/exceptions/_contracts.py:86 | class | 公开 | 跨文件 | __init__ 收 MessageRefDTO，带 platform/message_id |
| EX | `ConfigError` | finshin/sdk/src/exceptions/_contracts.py:98 | class | 公开 | 跨文件 | 配置异常基类 |
| EX | `ConfigPathMissingError` | finshin/sdk/src/exceptions/_contracts.py:102 | class | 公开 | 跨文件 | __init__ 带 key_path/missing_key |
| EX | `ConfigAttrError` | finshin/sdk/src/exceptions/_contracts.py:111 | class | 公开 | 跨文件 | __init__ 带 key_path/expected_type/actual_type/actual_value |

定义账合计 218 条。补充：`domain/config/__init__.py`、`contracts/__init__.py`、`domain/__init__.py`、`dto/__init__.py`、`exceptions/__init__.py`、`finshin/sdk/src/__init__.py` 六个门面只做转发，无独立定义（门面内 `PROJECT_*` 等 6 条已在账内）。

## 三、调用账

本段只记 SDK 内部「本文件使用另一份 SDK 文件定义的对象」；宿主与适配器对 SDK 的消费点由各自块记账，本报告只在 §2「跨文件引用」与 §5 判孤儿时用到外部消费事实。标准库、第三方、`import` 行、类型注解、同文件私有助手均不计。

### 3.1 名称级使用点（50）

| 类别 | 被用对象 | 使用点 | 形态 | 备注 |
| --- | --- | --- | --- | --- |
| TYPE | `CommandFlag` | finshin/sdk/src/_commands.py:23 | 引用 | HELP 成员；定义 `_command.py:20` |
| OTHER | `owner_id` | finshin/sdk/src/_commands.py:55 | 调用 | 定义 `_access.py:24` |
| TYPE | `CommandRole` | finshin/sdk/src/_commands.py:56 | 引用 | OWNER；定义 `_role.py:17` |
| OTHER | `is_admin` | finshin/sdk/src/_commands.py:57 | 调用 | 定义 `_access.py:31` |
| TYPE | `CommandRole` | finshin/sdk/src/_commands.py:58 | 引用 | ADMIN |
| TYPE | `CommandRole` | finshin/sdk/src/_commands.py:59 | 引用 | MEMBER |
| TYPE | `HandlerContext` | finshin/sdk/src/_commands.py:76 | 引用 | cast 目标；定义 `contracts/_context.py:11` |
| LOG | `log` | finshin/sdk/src/_commands.py:78 | 调用 | 日志调用；定义 `_log.py:32` |
| LOG | `LogLevel` | finshin/sdk/src/_commands.py:80 | 引用 | INFO 成员；定义 `_log.py:10` |
| PLUGIN | `PluginMark` | finshin/sdk/src/_commands.py:87 | 引用 | COMMAND_ROLE；定义 `domain/_plugin.py:47` |
| EX | `BotError` | finshin/sdk/src/_error_guard.py:44 | 引用 | 捕获元组第一项；定义 `exceptions/_contracts.py:17` |
| EX | `BotError` | finshin/sdk/src/_error_guard.py:44 | 引用 | 捕获元组第二项（catch_all 分支），同一行两处 |
| TYPE | `ContentKind` | finshin/sdk/src/_speaker.py:26 | 引用 | PHOTO 作 KIND_LABELS 键 |
| TYPE | `ContentKind` | finshin/sdk/src/_speaker.py:27 | 引用 | DOCUMENT 作键 |
| TYPE | `ContentKind` | finshin/sdk/src/_speaker.py:28 | 引用 | AUDIO 作键 |
| TYPE | `ContentKind` | finshin/sdk/src/_speaker.py:29 | 引用 | ANIMATION 作键 |
| TYPE | `ContentKind` | finshin/sdk/src/_speaker.py:30 | 引用 | VIDEO 作键 |
| TYPE | `StepInput` | finshin/sdk/src/_steps.py:72 | 引用 | STOP 中止串；定义 `_command.py:30` |
| TYPE | `BoundCommand` | finshin/sdk/src/_steps.py:79 | 实例化 | 定义 `_command.py:40` |
| TOOL | `bind_command` | finshin/sdk/src/_steps.py:111 | 调用 | 定义 `_command.py:87` |
| TYPE | `BindFailure` | finshin/sdk/src/_steps.py:116 | 引用 | isinstance 判定；定义 `_command.py:54` |
| PLUGIN | `MessageRoute` | finshin/sdk/src/contracts/_adapter.py:22 | 引用 | RouterBuilder 别名组成；定义 `contracts/_plugin.py:59` |
| CFG | `ConfigRef` | finshin/sdk/src/contracts/_config.py:148 | 实例化 | 定义 `domain/config/_models.py:35` |
| TYPE | `ChatScope` | finshin/sdk/src/contracts/_context.py:38 | 引用 | GROUP；定义 `domain/_platform.py:12` |
| TYPE | `OutboundPayloadDTO` | finshin/sdk/src/contracts/_context.py:44 | 引用 | isinstance 判定；定义 `dto/_interaction.py:15` |
| TYPE | `ContentKind` | finshin/sdk/src/contracts/_context.py:46 | 引用 | TEXT |
| TYPE | `OutboundPayloadDTO` | finshin/sdk/src/contracts/_context.py:46 | 实例化 | 文字归一 |
| CFG | `ConfigValue` | finshin/sdk/src/contracts/_plan.py:13 | 引用 | ConfigValues 别名组成；定义 `domain/config/_models.py:12` |
| CFG | `ConfigPath` | finshin/sdk/src/contracts/_plan.py:14 | 引用 | FieldErrors 别名组成；定义 `domain/config/_models.py:18` |
| CFG | `ConfigRef` | finshin/sdk/src/contracts/_plugin.py:83 | 引用 | isinstance 校验 covers |
| CFG | `ConfigRef` | finshin/sdk/src/contracts/_plugin.py:103 | 实例化 | 声明的字段集合 |
| CFG | `SourceDeclaration` | finshin/sdk/src/contracts/_plugin.py:126 | 实例化 | BasePlugin.contract 默认契约；定义 `contracts/_config.py:132` |
| TYPE | `CommandRole` | finshin/sdk/src/contracts/_plugin.py:159 | 引用 | MEMBER 作默认值 |
| TYPE | `ChatScope` | finshin/sdk/src/domain/_container.py:17 | 引用 | GROUP 匹配臂 |
| TYPE | `ContainerCode` | finshin/sdk/src/domain/_container.py:18 | 实例化 | g 前缀；定义 `domain/ids.py:21` |
| TYPE | `ChatScope` | finshin/sdk/src/domain/_container.py:19 | 引用 | PRIVATE 匹配臂 |
| TYPE | `ContainerCode` | finshin/sdk/src/domain/_container.py:20 | 实例化 | u 前缀 |
| TYPE | `ContainerCode` | finshin/sdk/src/domain/_container.py:22 | 实例化 | 兜底空串 |
| TYPE | `ProfileKey` | finshin/sdk/src/domain/_platform.py:28 | 实例化 | 定义 `domain/ids.py:24` |
| TYPE | `PlatformCode` | finshin/sdk/src/domain/_platform.py:40 | 实例化 | 解析前缀；定义 `domain/ids.py:22` |
| TYPE | `ChatRole` | finshin/sdk/src/domain/_task.py:10 | 引用 | 别名组成；定义 `domain/_role.py:9` |
| TYPE | `MessageId` | finshin/sdk/src/dto/_content.py:38 | 实例化 | 默认空 id；定义 `domain/ids.py:18` |
| TYPE | `PrincipalKey` | finshin/sdk/src/dto/_identity.py:29 | 实例化 | dotted；定义 `domain/ids.py:12` |
| TYPE | `MessageKey` | finshin/sdk/src/dto/_identity.py:46 | 实例化 | dotted；定义 `domain/ids.py:11` |
| TYPE | `UserId` | finshin/sdk/src/dto/_interaction.py:58 | 实例化 | 默认空 id；定义 `domain/ids.py:17` |
| TYPE | `ContentKind` | finshin/sdk/src/dto/_interaction.py:61 | 引用 | TEXT 作 reply_kind 默认值 |
| TYPE | `UserId` | finshin/sdk/src/dto/_session.py:19 | 实例化 | 默认空 id |
| TYPE | `SessionKey` | finshin/sdk/src/dto/_session.py:37 | 实例化 | dotted；定义 `domain/ids.py:10` |
| TYPE | `TaskKey` | finshin/sdk/src/dto/_task.py:27 | 实例化 | dotted；定义 `domain/ids.py:13` |
| TYPE | `TaskKey` | finshin/sdk/src/dto/_task.py:43 | 实例化 | dotted（与 27 行同体，见 §4.4 M-1） |

### 3.2 抛出点（19）

| 类别 | 抛出对象 | 使用点 | 形态 | 备注 |
| --- | --- | --- | --- | --- |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_access.py:27 | 抛出 | 授权件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_access.py:34 | 抛出 | 授权件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_access.py:44 | 抛出 | 授权件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_access.py:54 | 抛出 | 授权件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_access.py:61 | 抛出 | 授权件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_catalog.py:30 | 抛出 | 清单件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_describe.py:22 | 抛出 | 报错文案未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_link.py:28 | 抛出 | 断链上报件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_link.py:35 | 抛出 | 断链上报件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_log.py:41 | 抛出 | 日志件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_network.py:22 | 抛出 | 网络件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_paths.py:33 | 抛出 | 路径件未绑定 |
| EX | `RuntimeError` + `_UNBOUND` | finshin/sdk/src/_task_queue.py:22 | 抛出 | 任务队列件未绑定 |
| EX | `ValueError` | finshin/sdk/src/_steps.py:109 | 抛出 | 文案 `声明里没有命令 {cmd}`（f-string 拼入命令名） |
| EX | `ValueError` | finshin/sdk/src/contracts/_config.py:154 | 抛出 | `探针 covers 必须逐项出现在来源声明的字段里` |
| EX | `ValueError` | finshin/sdk/src/contracts/_plugin.py:84 | 抛出 | `订阅 covers 必须逐项为 ConfigRef` |
| EX | `ValueError` | finshin/sdk/src/contracts/_plugin.py:86 | 抛出 | `启动时机订阅的 covers 必须为空元组` |
| EX | `ValueError` | finshin/sdk/src/contracts/_plugin.py:88 | 抛出 | `应用时机订阅的 covers 必须为非空元组` |
| EX | `ValueError` | finshin/sdk/src/contracts/_plugin.py:109 | 抛出 | `订阅 covers 必须逐项出现在来源声明的字段里` |

另有 3 处裸 `raise`（`_atomic_write.py:44` 复抛 OSError、`_error_guard.py:57`/`69` 复抛被捕获异常），不创建本仓对象，不计入抛出点。

### 3.3 协议/契约成员使用点（9）

| 类别 | 被用对象 | 使用点 | 形态 | 备注 |
| --- | --- | --- | --- | --- |
| TYPE | `GrantRepository.contains` | finshin/sdk/src/_access.py:35 | 协议成员调用 | 宿主实现 `_LazyGrantRepository` |
| TYPE | `GrantRepository.grant` | finshin/sdk/src/_access.py:45 | 协议成员调用 | 宿主实现 |
| TYPE | `GrantRepository.revoke` | finshin/sdk/src/_access.py:55 | 协议成员调用 | 宿主实现 |
| TYPE | `GrantRepository.list_active` | finshin/sdk/src/_access.py:62 | 协议成员调用 | 宿主实现 |
| TYPE | `InteractionPort.send_message` | finshin/sdk/src/contracts/_context.py:27 | 协议成员调用 | 适配器实现 |
| TYPE | `HandlerContext.respond` | finshin/sdk/src/_steps.py:74 | 契约成员调用 | 取消文案回话 |
| TYPE | `HandlerContext.respond` | finshin/sdk/src/_steps.py:117 | 契约成员调用 | 用法文案回话 |
| TYPE | `HandlerContext.respond` | finshin/sdk/src/_steps.py:121 | 契约成员调用 | 提问文案回话 |
| PLUGIN | `PluginDeclaration.help→commands→cmd/flags/args` | finshin/sdk/src/_steps.py:99 | 契约成员引用 | 按声明查命令帮助，一处链式取值 |

## 四、重复候选

16 条；D3 与 D4 单列，不计入可合并。另 1 条跨类同体方法记 §4.4（不入 16）。

### 4.1 可合并（D0-D2，3）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RC-01 | EX | `_UNBOUND` finshin/sdk/src/_access.py:11 | `_UNBOUND` finshin/sdk/src/_catalog.py:10、_describe.py:8、_link.py:12、_log.py:21、_network.py:8、_paths.py:9、_task_queue.py:8 | 8 份同一句式「〈件〉还没绑上实现」，只换件名；配 22 处 `raise RuntimeError(_UNBOUND)` 同用法 | D1 | SDK 内新增单点 `_injection.py`：一件一份槽文案或 `unbound(kind)` 模板 | 高 |
| RC-02 | OTHER | 授权注入三件套 `_owner_of`/`_grants`/`bind_access` finshin/sdk/src/_access.py:13-17 | 8 模块同构：`_fetch`/`bind_plugin_catalog`（_catalog.py:12-15）、`_sink`/`bind_logger`（_log.py:23-26）、`_client`/`bind_network`（_network.py:10-13）、`_queue`/`bind_task_queue`（_task_queue.py:10-13）、`_bound`/`bind_paths`（_paths.py:21-24）、`_describe`/`bind_describe`（_describe.py:10-13）、`_on_failure`/`_on_recovery`/`bind_link_report`（_link.py:14-18） | 每模块都是「模块级私有槽 = None → `bind_x(v)` 里 `global` 赋值 → 取值口判 None 抛 `_UNBOUND`」，参数与返回形状一致，仅槽类型与函数名不同 | D1 | SDK 内 `_slot.py`：`Slot[T]` 小类（`bind`/`get`），8 模块各持一枚实例，二者与 RC-01 一并改 | 中 |
| RC-03 | PLUGIN | `AdapterManifestDTO` finshin/sdk/src/dto/_adapter.py:13 | `PluginManifestDTO` finshin/sdk/src/contracts/_manifest.py:12 | 同为「外部件自描述清单」：都带 deps 元组，都指向一个代码声明对象（entry 模块名 / module + declaration）；消费方分属适配器装配（src/services/adapter_manifest.py）与插件装载（src/utils/plugin/_manifest.py） | D2 | 未定：合并需取舍字段域（适配器有 `platform`/`sdk_requires`，插件有 `declaration`），可留两份但统一字段语义 | 低 |

### 4.2 边界副本（D3，10）

两侧不能直接合并：SDK 独立分发、宿主层禁引，各自须能单独装载。只记数。

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RC-04 | TOOL | `write_text_atomic` finshin/sdk/src/_atomic_write.py:13 | `write_text_atomic` src/system/atomic_write.py:13 | 函数体 AST 逐节点相同 | D0（边界） | 接口包留副本，本体为源 | 高 |
| RC-05 | TOOL | `write_bytes_atomic` finshin/sdk/src/_atomic_write.py:21 | `write_bytes_atomic` src/system/atomic_write.py:21 | 函数体 AST 相同 | D0（边界） | 同上 | 高 |
| RC-06 | TOOL | `_discard` finshin/sdk/src/_atomic_write.py:47 | `_discard` src/system/atomic_write.py:47 | 函数体 AST 相同 | D0（边界） | 同上 | 高 |
| RC-07 | TOOL | `lines_digest` finshin/sdk/src/_digest.py:19 | `lines_digest` src/system/digest.py:36 | 函数体 AST 相同；`_LINES_JOIN = "\n"` 亦同值（sdk:11 / src:12） | D0（边界） | 同上 | 高 |
| RC-08 | TOOL | `text_digest` finshin/sdk/src/_digest.py:14 | `text_digest` src/system/digest.py:31 | 同输入同输出；SDK 直算 `sha256(text.encode)`，本体走 `bytes_digest` 一层包装 | D1（边界） | 同上 | 高 |
| RC-09 | TOOL | `_text_of` finshin/sdk/src/_error_guard.py:24 | `_text_of` src/utils/error_guard.py:24 | 函数体 AST 相同 | D0（边界） | 同上 | 高 |
| RC-10 | TOOL | `guard` finshin/sdk/src/_error_guard.py:29 | `guard` src/utils/error_guard.py:29 | 逻辑与参数完全一致，仅局部泛型名 `_P`/`_T`（sdk:14-15）对 `P`/`T`（src） | D1（边界） | 同上 | 高 |
| RC-11 | TYPE | `GrantRepository` finshin/sdk/src/contracts/_access.py:11 | `GrantRepository` src/core/_repository.py:69 | 同名 4 成员 `contains`/`grant`/`revoke`/`list_active`，签名与返回一致；SDK 用 `Protocol`，本体用 `ABC`，本体 `_grant.py:14` 继承宿主版本、SDK `_access.py` 只作注解 | D1（边界） | 接口包留协议；本体 ABC 为源 | 高 |
| RC-12 | CFG | `_DEFAULT_TIMEOUT = 90.0` finshin/sdk/src/contracts/_network.py:10 | `_DEFAULT_TIMEOUT = 90.0` src/utils/network/_client.py:22 | 同名同值，SDK 副本仅作契约默认值参考，无消费方 | D0（边界） | 接口包留值，本体为源 | 高 |
| RC-13 | CFG | `_CONNECT_TIMEOUT = 10.0` finshin/sdk/src/contracts/_network.py:11 | `_CONNECT_TIMEOUT = 10.0` src/utils/network/_client.py:23 | 同名同值 | D0（边界） | 同上 | 高 |

### 4.3 同字面不同义（D4，3）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RC-14 | TYPE | `CommandRole` OWNER=0/ADMIN=10/MEMBER=50 finshin/sdk/src/domain/_role.py:17 | `PluginPriority` FIRST=0/NORMAL=10/LAST=50 finshin/sdk/src/domain/_plugin.py:11 | 三档数字梯完全相同（0/10/50），语义一为权限、一为装载次序 | D4 | 各自保留；若将来统一「档位」词表另立新对象 | 高 |
| RC-15 | MSG | `ChatRole.ASSISTANT = "assistant"` finshin/sdk/src/domain/_role.py:9 | `_ASSISTANT_SLOT = "assistant"` finshin/sdk/src/_speaker.py:16 | 字面相同；前者是对话角色枚举成员，后者是标注帧里的槽词（拼进 `_MARK`） | D4 | 各自保留（跨层：领域词表 vs 提示帧） | 高 |
| RC-16 | TYPE | `ContentKind.UNKNOWN = "unknown"` finshin/sdk/src/domain/_content.py:9 | `ChatScope.UNKNOWN = "unknown"` finshin/sdk/src/domain/_platform.py:12 | 兜底成员字面相同，所属词表不同（内容种类 / 会话作用域） | D4 | 各自保留 | 高 |

### 4.4 跨类同体方法（1，不计入候选总数）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| M-1 | TYPE | `TaskDTO.dotted` finshin/sdk/src/dto/_task.py:25-27 | `TaskRequestDTO.dotted` finshin/sdk/src/dto/_task.py:41-43 | 两个类的 `dotted` 实现逐字相同（`TaskKey(f"{self.principal.dotted}.{self.kind}")`），入参字段名也相同 | D0 | `dto/_task.py` 模块级 `_task_key(principal, kind)`，两处方法转调 | 中 |

同目录另 4 个 `dotted`（`_identity.py:27/44`、`_session.py:35`、`_models.py:29`）拼接段数不同（3/3/2/3），属同族不同实现，未计入。

## 五、孤儿候选

判据：宿主生产码（`src`、`devtools` 顶层脚本）与适配器（`finshin/adapter/tg/src`）里无按名导入、无实例化、无子类化；SDK 之外只剩测试或注解。测试引用不构成生产消费。

| 对象 | 文件:行 | 为何判无生产消费者 | 例外可能 |
| --- | --- | --- | --- |
| `PluginError` | finshin/sdk/src/exceptions/_contracts.py:26 | 全仓生产码零引用：无子类、无 `raise`、无 `isinstance`；引用只在 `finshin/sdk/tests/test_capability_shapes.py:31`、`test_sdk_shapes.py:114` | 空族根，可能预留给外部插件族；若确有第三方插件继承即转「承诺型」 |
| `NetworkClient` | finshin/sdk/src/contracts/_network.py:14 | 宿主 `src/utils/network/_client.py` 的 `BaseClient` 按形状实现，全仓无 `NetworkClient` 导入/子类；SDK 内仅 `_network.py:10/13/19` 注解，测试在 `test_network_shapes.py:32-62` 子类化 | 协议承诺（duck typing）：`network_client()` 取值口靠形状消费，删协议只丢类型面 |
| `TaskQueue` | finshin/sdk/src/contracts/_task.py:28 | 宿主 `_HostTaskQueue` 按形状实现，无按名引用；SDK 内仅 `_task_queue.py:10/13/19` 注解，测试在 `test_sdk_shapes.py:817-823` 子类化 | 同上，协议承诺 |
| `RouteSink` | finshin/sdk/src/contracts/_adapter.py:15 | 只在注解出现：`finshin/sdk/src/contracts/_adapter.py:67`、`finshin/adapter/tg/src/_adapter.py:54`、`src/utils/plugin/_register.py:55`；无实例化、无子类 | 路由挂载口协议，`include_router` 契约以形状兑现 |
| `RouterBuilder` | finshin/sdk/src/contracts/_adapter.py:22 | 只在注解出现：`finshin/adapter/tg/src/_adapter.py:59`、`src/utils/plugin/_register.py:56` | 编译函数别名；实际按可调用形状消费 |
| `RouteMatcher` | finshin/sdk/src/contracts/_plugin.py:18 | 只在 `finshin/adapter/tg/src/_router_bridge.py:26` 注解与 `MessageRoute.predicate` 字段类型 | 谓词别名，回调按形状传入 |
| `ActionRun` | finshin/sdk/src/contracts/_plugin.py:41 | 只在 `src/services/tasks/_service.py:35` 注解；SDK 内仅 `QueuedAction.run` 字段类型 | 回调别名，非独立契约 |
| `BackgroundLoop` | finshin/sdk/src/contracts/_plugin.py:17 | 只在注解：`src/bot/_service.py:41`、`src/utils/plugin/_register.py:59/72/184`、`finshin/sdk/src/_assembly.py:22` | 后台循环协程别名，装配结果字段类型 |

## 六、本块计数

### 6.1 定义数按类别（218）

| 类别 | 数 | 说明 |
| --- | ---: | --- |
| TYPE | 65 | DTO 14、NewType 11、枚举 10、Protocol/ABC 8、别名与领域常量余量 |
| TOOL | 34 | `_speaker` 22、`_command` 4、`_atomic_write`/`_digest`/`_error_guard` 7、`_network`/`_platform`/`_container` 4（部分计入其它主类） |
| EX | 27 | 异常类 16、`_UNBOUND` 8、`_describe` 槽与绑定口 3 |
| PLUGIN | 27 | 契约类 15、装配件 4、`_commands` 6、`_catalog` 3、领域件 5（含主类归并后余量） |
| CFG | 18 | `contracts/_config.py` 7、`_plan.py` 5、`_network.py` 2、`domain/config` 4 |
| OTHER | 14 | `_access` 7、`_link` 5、`_owner` 2 |
| PATH | 10 | 入口点组名/属性名、声明文件名、项目声明文件、`HostPaths`、路径绑定口等 |
| MSG | 9 | `_speaker` 槽词与帧 6、`_owner` 占位符、`KIND_LABELS`、`_KIND_DEFAULT` |
| TASK | 9 | `_steps` 4、`_task_queue` 3、`contracts/_task` 2 |
| LOG | 5 | `LogLevel`、`_LogSink`、`_sink`、`bind_logger`、`log` |
| 合计 | 218 | class 87、def 52（async 6）、模块级可复用绑定 79 |

### 6.2 调用点数按类别（78）

| 段 | 类别分布 | 小计 |
| --- | --- | ---: |
| 名称级使用 | TYPE 35、CFG 6、OTHER 2、LOG 2、PLUGIN 2、EX 2、TOOL 1 | 50 |
| 抛出点 | EX 19（`_UNBOUND` 13、`ValueError` 6） | 19 |
| 协议/契约成员 | TYPE 8、PLUGIN 1 | 9 |
| 合计 | 被调对象 35（按名 31 + 协议/契约宿主 4） | 78 |

### 6.3 候选数

- 重复候选 16：可合并 3（D1 2、D2 1）、D3 10（D0 函体 6、D1 4）、D4 3。
- 跨类同体方法 1（M-1），按口径不计入 16。
- 孤儿候选 8，全部为「承诺型/注解型」例外（协议 3、回调或谓词别名 4、空族根 1）。

### 6.4 可疑但未判定

1. 校验文案近似：`finshin/sdk/src/contracts/_config.py:154`「探针 covers 必须逐项出现在来源声明的字段里」与 `contracts/_plugin.py:109`「订阅 covers 必须逐项出现在来源声明的字段里」仅前缀词不同，同包两文件，属 D1 候补（本窗未入 16，因两条校验宿主不同：`SourceDeclaration.__post_init__` 与 `PluginContract.__post_init__`）。
2. RC-01 与 RC-02 覆盖同一 8 模块（`_access`/`_catalog`/`_describe`/`_link`/`_log`/`_network`/`_paths`/`_task_queue`），两案须同批处理，否则出现「文案统一、结构未统一」的半改。
3. `_speaker.py:21-22` 的标注帧、引用帧与随包人设文件逐字耦合（`docs` 侧 `persona.md`），仓内无第二份码内副本，属文档-码耦合，不判重复。
4. 8 个注入模块的槽类型注解引用 `GrantRepository`、`NetworkClient`、`TaskQueue`、`HostPaths` 等，这些协议即 §5 里唯一的消费面；删协议会连带削弱注解，二者须一并评。
5. 6 个门面（`finshin/sdk/src/__init__.py`、`contracts`、`domain`、`domain/config`、`dto`、`exceptions`）只做转发，本窗未逐条核对 `__all__` 是否把 §5 的 8 个对象都再度导出。

### 6.5 未覆盖

`finshin/sdk/tests`（4 文件）、`finshin/sdk/build/lib/finshin_sdk`（副本）、`.venv/Lib/site-packages/finshin_sdk`（安装副本）、`finshin/sdk/pyproject.toml`（发行声明面）、`__pycache__`。测试函数与夹具按方案 §二不计。



