状态：待施工

# S09　接口包 finshin_sdk

## 一、范围与基数

本块只扫 `finshin/sdk/src` 下全部 `.py`，不含测试。

| 目录 | 文件数 | 行数 |
|---|---|---|
| `finshin/sdk/src/`（根） | 17 | 930 |
| `finshin/sdk/src/contracts/` | 12 | 932 |
| `finshin/sdk/src/domain/`（不含 config） | 10 | 408 |
| `finshin/sdk/src/domain/config/` | 2 | 50 |
| `finshin/sdk/src/dto/` | 7 | 303 |
| `finshin/sdk/src/exceptions/` | 2 | 147 |
| 合计 | 50 | 2,770 |

排除：`finshin/sdk/tests/`（用例按判法不算消费方，也不读）、`finshin/sdk/build/lib/`（打包产物副本）、`__pycache__`、`dist/`。50 只 `.py` 全部整读；门面 `__init__.py` 全读。最大文件 `finshin/sdk/src/contracts/_plugin.py` 182 行，全部 50 只都在 250 行以下，无 251–300 行的「接近拆分线」条目。

`finshin/sdk/src/` 内部分层按 `.importlinter:100-123` 的 `sdk-layers` 二十层静态核对：逐只检查内部 import，无逆向引用、无环。门面 `finshin/sdk/src/__init__.py` 不在二十层内（附表一 C6 已报，不重复）。

## 二、违例清单

编号前缀 `S09-`。类别只取 轮子／边界／孤儿／多路／形状。置信：硬＝现码直接证明；待核＝需判断或需跨包读。

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S09-01 | 边界 | `finshin/sdk/src/__init__.py:40`、`finshin/sdk/src/_error_guard.py:29` | `guard` 上了门面，SDK 内与全仓生产代码都无调用，唯一引用是 `finshin/sdk/tests/test_capability_shapes.py` | 按代码准则 2 三问全否；卡 12 公开面表 `guard` 行判「三问全否」，应私有或删；但 `docs/development-plugin.md:80` 又把「异常兜底」写成插件从 SDK 取的公开件（见第四节第 3 条），且 P3 仍列待拍、卡内口径不一见第三节 M8 | 硬 |
| S09-02 | 边界 | `finshin/sdk/src/__init__.py:16`、`finshin/sdk/src/_access.py:31`、`finshin/sdk/src/_commands.py:57` | `is_admin` 在门面公开，包外生产代码零调用，唯一生产调用是 SDK 内 `role_of` | 已定口径 `docs/design/current-conclusions-2026-12-07.md:19`「`is_admin` 转内部」；按代码准则 2 三问全否，应退出公开面；但 `docs/development-plugin.md:72` 把它写成插件可用的名单函数（见第四节第 3 条） | 硬 |
| S09-03 | 边界 | `finshin/sdk/src/__init__.py:18`、`finshin/sdk/src/_access.py:24`、`finshin/sdk/src/_commands.py:55` | `owner_id` 在门面公开，包外生产代码零调用，唯一生产调用是 SDK 内 `role_of`；而 `docs/development-plugin.md:15` 又把它写成给处理函数用的公开件 | 已定口径 `:19`「`owner_id` 转内部」；准则 2 三问全否（文档承诺那一路见第四节第 3 条），应退出公开面 | 硬 |
| S09-04 | 边界 | `finshin/sdk/src/__init__.py:23`、`finshin/sdk/src/_atomic_write.py:18,21` | `write_bytes_atomic` 在门面公开，包外零调用，唯一调用是 SDK 内 `write_text_atomic` | 卡 12 公开面表判「三问全否」；准则 2，应从门面撤下、留包内私有件；但 `docs/development-plugin.md:80` 把「原子写」写成插件从 SDK 取的公开件（见第四节第 3 条） | 硬 |
| S09-05 | 边界 | `finshin/sdk/src/__init__.py:39`、`finshin/sdk/src/_digest.py:14,24` | `text_digest` 在门面公开，包外零调用，唯一调用是 SDK 内 `lines_digest` | 卡 12 公开面表判「三问全否」；准则 2，应从门面撤下、留包内私有件；但 `docs/development-plugin.md:80` 把「指纹」写成插件从 SDK 取的公开件（见第四节第 3 条） | 硬 |
| S09-06 | 孤儿 | `finshin/sdk/src/contracts/_task.py:25`、`src/services/tasks/_queue.py:19,28-30,63-64` | `TaskItem.sequence` 只有写方 `_queue.py:30`，为它服务的到达序簿记也只服务它，生产代码无读方（读方只在 `devtools/tests/`） | 准则 3 判例、准则 5；已定口径 `:58`「四个重复／死字段全删或并」，连同 `_arrived` 簿记一起删 | 硬 |
| S09-07 | 孤儿 | `finshin/sdk/src/contracts/_manifest.py:20`、`src/system/plugin_manifest.py:134,232` | `PluginManifestDTO.version` 两处构造都写，全仓生产代码无一处读 | 准则 5 判例；已定口径 `:58`，字段与两处构造参数一起删 | 硬 |
| S09-08 | 多路 | `finshin/sdk/src/contracts/_manifest.py:16,21`、`src/system/plugin_manifest.py:130,135,228,233`、`src/bot/_managers/_service.py:144`、`src/utils/plugin/_register.py:103` | `module` 与 `entry` 两处构造都填同一个 `package`，同一「导入路径」有两个字段两条读路（日志一处、子串判定一处） | 准则 4；卡 12 违例预判；两份构造只留 `entry`，两处读方改读同一字段 | 硬 |
| S09-09 | 轮子 | `finshin/sdk/src/contracts/_network.py:10-11`、`src/utils/network/_client.py:22-23` | 请求/连接超时 `90.0`／`10.0` 在 SDK 与宿主客户端各写一份同值常量 | 准则 1：删掉任一处的字面量另一处都能照原样工作，应收成一处单一来源 | 硬 |
| S09-10 | 多路 | `finshin/sdk/src/__init__.py:96`、`src/system/plugin_manifest.py:19`、`src/system/distributions.py:11` | `SDK_DISTRIBUTION` 在宿主侧有两条取用出口：`plugin_manifest.py` 直取门面，其余六个消费方走 `distributions.py` 转发 | 准则 10 判例，也是卡 12 公开面表该行的「宿主侧两条出口」；只留一条 | 硬 |
| S09-11 | 形状 | `finshin/sdk/src/contracts/_plugin.py:112` | `BasePlugin` 是普通类，不是 ABC，`bind_config`／`contract` 只是默认实现 | 已定口径 `docs/design/current-conclusions-2026-12-07.md:139`「`BasePlugin` 改 ABC」未施工 | 硬 |
| S09-12 | 形状 | `finshin/sdk/src/contracts/_assembly.py:44` | `AdapterParts.assemble` 签名为裸参 `(str, str|None, PlatformCode)` | 已定口径 `:139` 与 `:70` 已拍「`assemble(view, platform, media_dir)`」未施工 | 硬 |
| S09-13 | 形状 | `finshin/sdk/src/contracts/_assembly.py:16-30` | `CredentialSpec` 仍是单 `item: ConfigRef` ＋ `instance_code(str, code)` | 已定口径 `:70` 已拍「`section`＋`fields: tuple[CredentialField, ...]`、`instance_code` 收键值表」未施工 | 硬 |
| S09-14 | 形状 | `finshin/sdk/src/_steps.py:16,26,37-38,42,46,50` | `StepFlow` 的卡表是模块级全局 `_CARDS`，流程名仍作为构造参数参与键 | 已定口径 `:57` 已拍「卡表从模块全局挪成实例属性、删 `name`」未施工；另合准则 7 | 硬 |
| S09-15 | 形状 | `finshin/sdk/src/__init__.py:15,27-28,36-37,42,48,52,60-62,78-79`、`src/bot/_plugin_hosts.py:16-21` | 八只 `bind_*` 与 `HostPaths`／`host_paths`／`plugin_catalog`／`describe_error` 仍按旧形状公开并分别绑定 | 已定口径 `:28`、`:139` 已拍「撤八只 `bind_*` 收成单入口、撤 `host_paths`／`HostPaths`、`plugin_catalog`／`describe_error` 收回宿主」未施工；与附表二 D6 冲突见第三节 M7 | 硬 |
| S09-16 | 形状 | `finshin/sdk/src/__init__.py:14,17,19`、`finshin/bundled/grant/src/_commands.py:16,18,20,56,59,103` | `add_admin`／`remove_admin`／`list_admins` 仍在门面公开，且有 grant 生产消费方 | 已定口径 `:19` 已拍「不留在 SDK 公开面」未施工；与附表二 D7、卡 12 公开面表冲突见第三节 M7 | 硬 |
| S09-17 | 边界 | `finshin/sdk/src/contracts/_network.py:14`、`finshin/sdk/src/_network.py:10,13,19` | `NetworkClient` 协议包外生产代码零显式引用，只作 SDK 内部变量与函数签名标注；已定口径 `:139` 已拍撤换成 `BaseClient(ABC)` | 准则 2；已定口径 `:28`「`NetworkClient`→`BaseClient`」未施工，且现码 `BaseClient` 是普通类（附表二 D8） | 硬 |
| S09-18 | 孤儿 | `finshin/sdk/src/contracts/_plan.py:96`、`src/utils/check/_verify.py:185` | `ProbeOutcome.accepted_row` 只有 `_verify.py` 一处写方，全仓无读方 | 准则 3、准则 5；卡 12 未列，按判据删字段与构造参数 | 硬 |
| S09-19 | 孤儿 | `finshin/sdk/src/contracts/_config.py:57` | `FieldSpec.tags` 全仓无写方也无读方，docstring 自述「由交出者自定，宿主不解读」 | 准则 5；对外承诺之外无任何消费，删 | 硬 |
| S09-20 | 孤儿 | `finshin/sdk/src/contracts/_plugin.py:36`、`src/bot/_managers/_service.py:109` | `MomentEvent.moment` 只在宿主构造时写，仓内插件只读 `event.capability`（`finshin/bundled/ai/src/services/_receipt.py:72`），无一处生产读 `event.moment`；订阅已按 `EventSubscription.moment` 分派，事件内再带一次 | 准则 3、准则 5；但它是交给第三方插件时机回调的公开契约字段，外部是否读（同一回调挂两个时机时靠它区分）仓内证不了，同属第四节第 4 条 | 待核 |
| S09-21 | 轮子 | `finshin/sdk/src/contracts/_access.py:11`、`src/core/_repository.py:69`、`src/bot/_access_host.py:27` | 同一「授权仓储」有三形状：SDK Protocol、核心 ABC、宿主鸭式包装类；三处方法集相同 | 准则 1、准则 10；附表三 P4 待拍，属于「需判断收成哪种」 | 待核 |
| S09-22 | 孤儿 | `finshin/sdk/src/dto/_content.py:38`、`finshin/adapter/tg/src/_event.py:135` | `MediaEntryDTO.message_id` 只在上游构造时写，仓内读方为零（`_media.py:35,53`、`_task.py:166` 读的是 `MessageRefDTO.message_id`） | 准则 5；但该 DTO 面向第三方插件，外部读方仓内看不到，见第四节第 4 条 | 待核 |
| S09-23 | 孤儿 | `finshin/sdk/src/dto/_interaction.py:63`、`finshin/adapter/tg/src/_event.py:180` | `InboundEventDTO.created_at` 只由适配器写，仓内无读方（会话侧 `created_at` 是 `MessageDTO` 自己的另一字段） | 准则 5；同属对外 DTO 字段，外部读方不可从仓内证，见第四节第 4 条 | 待核 |
| S09-24 | 孤儿 | `finshin/sdk/src/dto/_identity.py:44`、`finshin/sdk/src/domain/ids.py:11` | `MessageRefDTO.dotted` 与 `MessageKey` 只有测试读（`finshin/adapter/tg/tests/test_normalize.py:134`、`finshin/sdk/tests/test_sdk_shapes.py:286`），生产代码零读 | 准则 3；但属对外 DTO 便利属性，第三方是否用不可证，见第四节第 4 条 | 待核 |
| S09-25 | 孤儿 | `finshin/sdk/src/exceptions/_contracts.py:26`、`finshin/sdk/src/exceptions/__init__.py:18` | `PluginError` 在 SDK 异常族与门面公开，全仓生产代码零引用，唯一引用是 SDK 用例 | 准则 3；`sweep-ledger.md` 已记「疑似同形待归堆」，未判「保留不并」；是否留作第三方插件异常基类见第四节第 4 条 | 待核 |

小计：硬 19 条，待核 6 条，共 25 条。

## 三、卡与现码不符

| 编号 | 卡说 | 现码是 | 坐标 |
|---|---|---|---|
| M1 | 卡 12 公开面表把 `KIND_LABELS`／`bot_quote_block`／`clean_name`／`link_mark`／`media_mark`／`quote_block`／`speaker_mark` 七只的共同消费方写成 `src/utils/middleware.py:11-13` 与 `finshin/bundled/ai/src/_utils.py:11-17`，读起来像七只两边都在用 | 实际分组消费：`KIND_LABELS`、`clean_name` 只在 `src/utils/middleware.py:11,13`（用点 `:32,86`）；`link_mark` 只在 `finshin/bundled/ai/src/_utils.py:13`（用点 `:212`），`middleware.py` 根本没导入 `link_mark`；其余五只两边都用。卡把七只按「两边共用」整组写，消费者坐标与各只真实归属不符 | `docs/design/package-cards-2026-12-08.md:541`；`src/utils/middleware.py:10-16`；`finshin/bundled/ai/src/_utils.py:11-16` |
| M2 | 卡 12 违例预判写 `module`「只服务 `src/utils/plugin/_register.py:103` 的一次子串判定」 | `manifest.module` 还有第二个生产读方 `src/bot/_managers/_service.py:144`（插件装载报告日志的导入路径） | `docs/design/package-cards-2026-12-08.md:556`；`src/bot/_managers/_service.py:144` |
| M3 | 卡 12 违例预判写 `NetworkClient`「只作 `finshin/sdk/src/_network.py:19` 的返回标注」 | SDK 内还有 `_network.py:10`（模块级变量标注）与 `:13`（`bind_network` 参数标注）；包外显式读方仍为零，但卡把 SDK 内读点数漏成一处 | `docs/design/package-cards-2026-12-08.md:559`；`finshin/sdk/src/_network.py:10,13,19` |
| M4 | 卡 12 违例预判把 `finshin/sdk/src/_digest.py:14-16` 与 `src/system/digest.py:31-33` 判作准则 1 轮子 | 按准则 1「删一处另一处能否照原样工作」判，删不掉：SDK `lines_digest` 有 `finshin/bundled/help/src/_services.py:10,120`，宿主 `text_digest` 有 `src/bot/_managers/_initialization.py:17,107,134` 且宿主另有文件／字节两种口径 SDK 没有；`docs/design/cleanup-ledger-2026-12-05.md:93` 已明列「摘要…保留双份」。卡误用准则 1，本条不应作轮子候选 | `docs/design/package-cards-2026-12-08.md:561`；`docs/design/cleanup-ledger-2026-12-05.md:93`；`finshin/bundled/help/src/_services.py:120`；`src/bot/_managers/_initialization.py:107` |
| M5 | 卡 12 违例预判把 `finshin/sdk/src/_error_guard.py:1-73` 与 `src/utils/error_guard.py:1-74` 判作准则 1 轮子 | 同类两份已在 `docs/design/cleanup-ledger-2026-12-05.md:93` 的「保留不并」清单里（异常兜底族），按前言第二节不得再报轮子；真正的违例只有门面那只零消费的 `guard` 出口（S09-01），卡把「实现副本」和「门面导出」两件事混成一条 | `docs/design/package-cards-2026-12-08.md:560`；`docs/design/cleanup-ledger-2026-12-05.md:93`；`finshin/sdk/src/__init__.py:40` |
| M6 | 卡 12 准则 5 判例写 `version` 两处构造在 `src/system/plugin_manifest.py:134` 与 `:239` | 第二处构造是 `:232`（`:239` 属下一个函数），两处写点实为 `134`、`232` | `docs/design/package-cards-2026-12-08.md:55`；`src/system/plugin_manifest.py:232` |
| M7 | 卡 12 公开面表判 `add_admin`／`remove_admin`／`list_admins` 与八只 `bind_*`、`host_paths`／`HostPaths`、`plugin_catalog`、`describe_error` 均为「公开」 | 已定口径 `docs/design/current-conclusions-2026-12-07.md:19` 写「`add_admin`／`remove_admin`／`list_admins` 不留在 SDK 公开面」、`:28`／`:139` 写「八只 `bind_*` 撤、`host_paths`／`HostPaths` 撤、`plugin_catalog`／`describe_error` 收回宿主」，与卡 12 的「公开」判定直接相冲；卡未标这几条是已拍未施工还是已翻案 | `docs/design/package-cards-2026-12-08.md:528-539`；`docs/design/current-conclusions-2026-12-07.md:19,28,139` |
| M8 | 卡 12 公开面表把 `guard`、`is_admin`、`owner_id` 判「三问全否」，同卡「该做什么」又写 SDK 要「提供八只宿主注入件的调用面」，附表三 P3 又把 `guard` 去留列为待拍 | 同一张卡内三处口径不一：公开面表判死、该做什么留面、待拍表押后。现码照公开面表实现（门面导出），所以无法从卡本身判出该不该在 `__init__.py` 保留 | `docs/design/package-cards-2026-12-08.md:513,547-548,673`；`finshin/sdk/src/__init__.py:16,18,40` |

另：卡 12「拿什么」写 `finshin/sdk/src/__init__.py:13-80` 代发八只 `bind_*`，实核为 `bind_access:15`、`bind_plugin_catalog:27`、`bind_describe:36`、`bind_link_report:42`、`bind_logger:48`、`bind_network:52`、`bind_paths:61`、`bind_task_queue:78` 八只，条数一致，不另列。

## 四、判法缺口

1. **准则 8 不管 SDK 内枚举兜底**。`finshin/sdk/src/domain/_container.py:21-22` 的 `make_container` 对 `ChatScope` 用 `case _:` 回空容器码，防的是外部适配器传入未知作用域；准则 8 只写「防外来输入」，没写 SDK 侧对封闭枚举要不要留兜底、留了算不算过度防呆。实例：`finshin/sdk/src/domain/_container.py:21-22`、`finshin/adapter/tg/src/_event.py:156`。
2. **准则 8 不管 SDK 公共件收外来值的 `isinstance`**。`finshin/sdk/src/contracts/_context.py:44` 的 `_to_payload` 对 `str | OutboundPayloadDTO` 做 `isinstance` 分派，值来自插件（外部件）而非包内自造；准则 8 的「外部件」是否把插件调用算在内没写死。实例：`finshin/sdk/src/contracts/_context.py:44`。
3. **第三方文档承诺与已定口径相冲时无仲裁规则**。`docs/development-plugin.md:15`（`finshin_sdk.owner_id()` 给处理函数用）、`:72`（名单四函数走 SDK）、`:77`（八只 `bind_*`）、`:80`（原子写／指纹从 SDK 取）都是发布文档里的公开承诺，而 `docs/design/current-conclusions-2026-12-07.md:19,28` 与卡 12 判它们转内部或撤面；前言只说「与已定口径冲突算违例」，没说发布文档承诺算不算准则 2 的「按承诺依赖」。实例坐标同上四处文档与 `finshin/sdk/src/__init__.py:15-19,23,39,42,48,52,61,78`。
4. **准则 3／5 无「对外 DTO 字段的消费方在仓外」判法**。卡 12 与公开面表默认「用例不算消费方、仓内无读即死」，但 `PluginManifestDTO.version`、`MediaEntryDTO.message_id`、`InboundEventDTO.created_at`、`MessageRefDTO.dotted`、`MomentEvent.moment`、`PluginError` 这六只按形状是交给第三方插件／适配器的，仓内读方为零不等于第三方不用；判法没给「承诺面向仓外」时的举证或例外。实例：`finshin/sdk/src/contracts/_manifest.py:20`、`finshin/sdk/src/dto/_content.py:38`、`finshin/sdk/src/dto/_interaction.py:63`、`finshin/sdk/src/dto/_identity.py:44`、`finshin/sdk/src/contracts/_plugin.py:36`、`finshin/sdk/src/exceptions/_contracts.py:26`。
5. **准则 5 的库表列活性只认 `ORDER BY`／索引**。`finshin/bundled/ai/src/core/_session.py:122` 用 `MAX(created_at)` 做按龄删除的条件，`created_at` 是活列但既没 `ORDER BY` 也没索引列；同理聚合读（`MAX`／`MIN`／`COUNT`）算不算读方没写。实例：`finshin/bundled/ai/src/core/_session.py:122`、`finshin/sdk/src/dto/_session.py:18`。

## 五、未读与没判

- `finshin/sdk/build/lib/finshin_sdk/` 未读（打包产物副本，按前言排除；若与 `src/` 有漂移不在本窗判）。
- `finshin/sdk/src/_steps.py:65` 的 `platform_raw: object` 参数在函数体里完全未用；它是否只为满足宿主 `finshin/adapter/tg/src/_router_bridge.py:43` 的「处理函数收原始消息＋上下文」调用约定保留，没判（改名还是删参需看宿主调用形状）。
- `.importlinter` 的 `lint-imports` 未实跑，只做了静态 import 核对；`sdk-layers` 的 kept／broken 机器读数仍是附表四 U11 的未判项。
- `devtools/` 的十四分节扫描器是否对 SDK 面另有误报，不在本块范围，未判（沿用 U9）。
- `PluginError`、`MessageRefDTO.dotted` 等对外件在真实第三方插件里的使用情况，仓内无法取证，只能按形状推断（已列为待核，不写成硬结论）。

## 六、自证

- 扫了 `finshin/sdk/src` 根、`contracts/`、`domain/`、`domain/config/`、`dto/`、`exceptions/` 六处，50 只 `.py`、2,770 行，逐只整读，门面全读。
- 违例 25 条：硬 19、待核 6。
- 卡与现码不符 8 条（M1–M8）。
- 判法缺口 5 条。
- 没判 5 条。
- 公开面：50 只顶层导出逐只过表（见下附录），其中包外生产零消费的 5 只：`is_admin`、`owner_id`、`write_bytes_atomic`、`text_digest`、`guard`。
- 无新增边界违例：`.importlinter` 的 `sdk-layers` 二十层逐只静态核对未见逆向引用或环；门面不受该契约管（C6，已在附表一处，未重复）。
- 零代码改动：本窗只读，未改任何代码、配置、`.importlinter`、`pyproject.toml`、定稿卡、其他块文件、未提交的 `README.md`／`docs/coding-style-details.md`、未跟踪的 `fontsample/`、记忆目录与索引；只新建本报告一份。

## 附录　SDK 公开面清单（50 只）

「生产消费方」只算仓内生产代码（`src/`、`finshin/` 子仓），用例与 devtools 不算；「仅 SDK 内」指只在 SDK 包内被调用。三问结论：①包外有无人按承诺依赖；②第三方作者是否会用；③改名是否让外部返工。

| 名字 | 门面坐标 | 生产消费方坐标 | 三问结论 |
|---|---|---|---|
| `add_admin` | `finshin/sdk/src/__init__.py:14` | `finshin/bundled/grant/src/_commands.py:16,56` | 三问有是（grant 依赖、文档 `docs/development-plugin.md:72` 承诺）→公开；但与已定口径 `:19` 冲突（S09-16） |
| `bind_access` | `:15` | `src/bot/_access_host.py:5,60` | 宿主注入件，三问①是 →公开（收起计划见 S09-15） |
| `is_admin` | `:16` | 仅 SDK 内 `finshin/sdk/src/_commands.py:57`；包外无 | 三问全否 →私有（S09-02） |
| `list_admins` | `:17` | `finshin/bundled/grant/src/_commands.py:18,103` | 三问有是 →公开；与已定口径 `:19` 冲突（S09-16） |
| `owner_id` | `:18` | 仅 SDK 内 `finshin/sdk/src/_commands.py:55`；包外无 | 按代码三问全否→私有；文档 `docs/development-plugin.md:15` 又有承诺，两口径相冲（S09-03） |
| `remove_admin` | `:19` | `finshin/bundled/grant/src/_commands.py:20,59` | 三问有是 →公开；与已定口径 `:19` 冲突（S09-16） |
| `PlatformAssembly` | `:21` | `src/bot/_adapter_host/_assembly.py:6`、`src/bot/_managers/_service.py:14` | 宿主装配件，三问①是 →公开 |
| `write_bytes_atomic` | `:23` | 仅 SDK 内 `finshin/sdk/src/_atomic_write.py:18`；包外无 | 三问全否 →私有（S09-04） |
| `write_text_atomic` | `:24` | `finshin/bundled/ai/src/core/_client.py:14,77` | 三问有是 →公开 |
| `bind_plugin_catalog` | `:27` | `src/bot/_catalog_host.py:3,9` | 宿主注入件 →公开（收起计划见 S09-15） |
| `plugin_catalog` | `:28` | `finshin/bundled/help/src/_services.py:10,66` | 三问有是 →公开（收起计划见 S09-15） |
| `CommandMatch` | `:31` | `finshin/bundled/ai/src/_commands.py:11`、`finshin/bundled/grant/src/_commands.py:13`、`finshin/plugin/demo/src/plugin.py:10` | 三问有是 →公开 |
| `require_role` | `:32` | `finshin/bundled/ai/src/_commands.py:11`、`finshin/bundled/grant/src/_commands.py:21` | 三问有是 →公开 |
| `role_of` | `:33` | `finshin/bundled/ai/src/_triggers.py:9` | 三问有是 →公开 |
| `bind_describe` | `:36` | `src/bot/_describe_host.py:4,9` | 宿主注入件 →公开（收起计划见 S09-15） |
| `describe_error` | `:37` | `finshin/bundled/ai/src/_probe.py:11,210` | 三问有是 →公开（收起计划见 S09-15） |
| `lines_digest` | `:39` | `finshin/bundled/help/src/_services.py:10,120` | 三问有是 →公开 |
| `text_digest` | `:39` | 仅 SDK 内 `finshin/sdk/src/_digest.py:24`；包外无 | 三问全否 →私有（S09-05） |
| `guard` | `:40` | 无（唯一引用在 `finshin/sdk/tests/test_capability_shapes.py`） | 三问全否 →私有或删（S09-01） |
| `bind_link_report` | `:42` | `src/utils/network/_link.py:10,139` | 宿主注入件 →公开 |
| `link_down` | `:43` | `finshin/adapter/tg/src/_session.py:16` | 三问有是 →公开 |
| `link_up` | `:44` | `finshin/adapter/tg/src/_session.py:16` | 三问有是 →公开 |
| `LogLevel` | `:47` | `src/utils/logger/__init__.py:10`、`finshin/adapter/tg/src/_log.py:6`、`finshin/bundled/ai/src/core/_client.py:14` | 三问有是 →公开 |
| `bind_logger` | `:48` | `src/utils/logger/__init__.py:10,51` | 宿主注入件 →公开 |
| `log` | `:49` | `finshin/adapter/tg/src/_log.py:6`、`finshin/bundled/ai/src/core/_client.py:14`、`finshin/bundled/help/src/_services.py:10`、`finshin/bundled/grant/src/_commands.py:19` | 三问有是 →公开 |
| `bind_network` | `:52` | `src/bot/_network_host.py:3,9` | 宿主注入件 →公开（收起计划见 S09-15） |
| `network_client` | `:53` | `finshin/bundled/ai/src/core/_client.py:14,200` | 三问有是 →公开（收起计划见 S09-15） |
| `OWNER_PLACEHOLDER` | `:56` | `finshin/bundled/ai/src/_config.py:7,152` | 三问有是 →公开 |
| `inject_owner` | `:57` | `src/ui/_dialogs/_file_row.py:10,91`、`finshin/bundled/ai/src/_config.py:7,334` | 三问有是 →公开 |
| `HostPaths` | `:60` | `src/bot/_paths_host.py:3,11` | 宿主注入件形状 →公开（收起计划见 S09-15） |
| `bind_paths` | `:61` | `src/bot/_paths_host.py:3,10` | 宿主注入件 →公开（收起计划见 S09-15） |
| `host_paths` | `:62` | `finshin/bundled/help/src/_services.py:10,141,218` | 三问有是 →公开（收起计划见 S09-15） |
| `KIND_LABELS` | `:65` | `src/utils/middleware.py:11,32` | 三问有是 →公开 |
| `bot_quote_block` | `:66` | `src/utils/middleware.py:12,73`、`finshin/bundled/ai/src/_utils.py:12,275` | 三问有是 →公开 |
| `clean_name` | `:67` | `src/utils/middleware.py:13,86` | 三问有是 →公开 |
| `link_mark` | `:68` | `finshin/bundled/ai/src/_utils.py:13,212`（唯一） | 三问有是（文档 `docs/development-plugin.md:80` 把发言帧族列公开）→公开 |
| `media_mark` | `:69` | `src/utils/middleware.py:14,59`、`finshin/bundled/ai/src/_utils.py:14,258,269` | 三问有是 →公开 |
| `quote_block` | `:70` | `src/utils/middleware.py:15,74`、`finshin/bundled/ai/src/_utils.py:15,276` | 三问有是 →公开 |
| `speaker_mark` | `:71` | `src/utils/middleware.py:16,155`、`finshin/bundled/ai/src/_utils.py:16,206,238` | 三问有是 →公开 |
| `StepFlow` | `:74` | `finshin/bundled/grant/src/plugin.py:3`、`finshin/bundled/grant/src/_commands.py:15` | 三问有是 →公开（形状待施工 S09-14） |
| `handle_command` | `:75` | `finshin/bundled/grant/src/_commands.py:17,130,144` | 三问有是 →公开 |
| `bind_task_queue` | `:78` | `src/bot/_task_queue_host.py:3,39` | 宿主注入件 →公开（收起计划见 S09-15） |
| `task_queue` | `:79` | `finshin/bundled/ai/src/services/_ai_chat.py:9`、`finshin/bundled/ai/src/services/_cleanup.py:13`、`finshin/bundled/ai/src/services/_receipt.py:10` | 三问有是 →公开 |
| `PROJECT_MANIFEST_FILE` | `:83` | `src/services/adapter_manifest.py:16`、`src/system/plugin_manifest.py:17`、`src/system/profile_env.py:13`、`src/system/tool_settings.py:10`、`src/services/env_setup/platform_rows.py:11` | 三问有是 →公开 |
| `ADAPTER_KIND` | `:85` | `src/services/adapter_manifest.py:15,136` | 三问有是 →公开 |
| `PLUGIN_KIND` | `:86` | `src/system/plugin_manifest.py:16,147,178,288` | 三问有是 →公开 |
| `BUNDLED_KIND` | `:87` | `src/system/plugin_manifest.py:15,136,178,234,293` | 三问有是 →公开 |
| `PROJECT_NAME_PATTERN` | `:90` | `src/services/adapter_manifest.py:17,135`、`src/system/plugin_manifest.py:18,146,244` | 三问有是 →公开 |
| `SDK_DISTRIBUTION` | `:96` | `src/system/plugin_manifest.py:19`、`src/system/distributions.py:11`（转发给六个 services 消费方） | 三问有是 →公开，但宿主两条出口（S09-10） |
| `SDK_VERSION` | `:99` | `src/bot/_adapter_host/_parts.py:15`、`src/system/plugin_manifest.py:20` | 三问有是 →公开 |