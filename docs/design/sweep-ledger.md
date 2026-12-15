# dev11 发布前普查台账

创建：2026-12-01｜更新：2026-12-15

dev11 发布前再做一次全量普查与翻新（2026-12-15 用户定：改在 dev11 发布前执行），覆盖所有对外文案、注释、docstring，并把旧代码按现行接口、工具、规范与思想翻新一遍。约束逐笔累积，想起来了就加一笔，普查窗统一执行；执行完的条目直接删除，整本工作结束后归档出分支。

- 本档只记约束与范围，不当场动码，普查执行由调度窗排班分批跑。
- 条目三样：约束、范围、来路日期；执行完的条目直接删除，读数记入普查报告。
- 条文里的源码坐标按记录时点写，执行前须按现码重核；已删除的 `src/data/_migrations` 等只作当时证据。

## 约束

### 12-1

- [ ] docstring 与注释禁防误用警示句（教调用方别做什么的句子）。
  - 起因：`src/utils/config_state.py:53` 只读 property `config` 的详情句「不做副本，就地改写会回渗」判删。
  - 实测注：property 只挡整体赋值，挡不住往返回的表里就地改，改了照回渗。执行时以这条实测为准。
  - 同形普查（12-1 已扫）：生产码无第二条同形状警示句；`get_all` 的「交出配置副本，调用方就地改写不回渗到内存」属契约句，副本语义从名字推不出，普查时再裁一次。
- [ ] 只读口要真只读（推荐改法已定，普查窗统一执行）。
  - 起因：`config_state.py` 只读 property `config` 交内存原表，property 只挡整体赋值，挡不住往表里就地改，实测改了照回渗。
  - 推荐改法：`config` 返回 `MappingProxyType(self._config)`，返回类型收 `Mapping[str, TabData]`，协议面同步收窄，一行级改动，消费方 `get` 零改。
  - 残余要知：代理只锁顶层表，段内值表仍可就地改；要全锁得逐层代理或收窄成按段取值方法，普查时按真实消费面定档。
  - 备选：按段取值方法（窄口、不暴露表）；整份副本（热路径每读一字段拷一份整表，已否决）。
- [ ] pyproject 描述元数据无扫描判据（待拍）。
  - 范围：三仓 pyproject.toml 的 description 等对外字段，现无任何文案判据罩。
  - 出路二选一：给扫描器加判据（按规矩先答防哪种错），或普查时人工读一遍。

### 12-2

- [ ] 入仓文档拿根门面 `finshin_sdk` 泛指取用点的句子，逐句改成点名子包。
  - 起因：`docs/coding-style-details.md:32`「代发平台要实现的两份抽象接口只从 `finshin_sdk` 取」——`BaseAdapter` 与 `InteractionPort` 只在 `finshin_sdk.contracts`，12-2 现读根门面 `finshin/sdk/src/__init__.py` 的代发清单里没有这两个名字。
  - 范围：三仓入仓 md 与两份 README；已拍口径是「契约只从 `finshin_sdk.contracts` 取，SDK 顶层与 `domain` 不代发同名协议」。
  - 来路：12-2 sdk 小账窗三路审查的文档路。

### 12-4

- [ ] 代码面加查三项：命名是否合规矩、重复轮子与孤儿轮子、旧写法没换过来。
  - 范围：三仓生产码与测试；命名对本项目既定命名表，重复判「同一实现两处手写」，孤儿判「无任何消费者」，旧写法含旧名、旧路径、旧接口与兼容垫片。
  - 口径：宁可多报待人工细扫，不许漏；报出的每条带文件与行、原文、证据、建议。
- [ ] 文档单独过一遍。
  - 范围：三仓入仓文档、两份 README、CHANGELOG 未发布段。
  - 查四项：措辞好不好、内容与现码对不对得上、分类对不对、有没有重复写。
  - 后续：压 commit 时对着最终 diff 修 CHANGELOG，修完才算这黑白账平。
- [ ] lessons 整一遍削薄（design 去旧去重随维护规则收口，不列入普查）。
  - 范围：`docs/lessons/` 同主题合并、过期去重。
  - 条件：只做只读清单，删并前须用户逐条点头。
- [ ] 配置审计：pytest.ini、pyrightconfig.json、pyproject 里 ruff 与打包配置、`.importlinter`、`.gitignore` 等逐份核对不对。
  - 范围：根与子仓各份配置；查目录与包名是否对上、扫描范围是否漏新目录、豁免是否还罩得住、根与子仓分工是否重叠。
- [ ] 重复轮子按分类记账再合并：每处工具调用记一笔，每个定义记一笔，按异常、工具、按钮、文案、日志等类别归堆；同一类里出现两只同形或近义定义时回查是否真能合并。
  - 起因：12-4 用户指出 `src/system/plugin_declaration.py:35` 的 `PluginDeclarationError` 另起 `ValueError` 链，绕过本机异常族；当轮收回 `BotError` 族。`system` 层不许引 `exceptions`，两档异常仍就地定义，不作为 `PluginsError` 子类；要归进 `PluginsError` 须先定「读取」家，属 T1。同类不漏，普查按此分类扫三仓生产码。
  - 已扫异常类定义：三仓生产码里直接继承 `Exception`、`ValueError` 等标准基类的自定义异常只剩接口包 `BotError`；其余均落本机异常族。
  - 疑似同形待归堆（先记不合并）：
    - 接口包 `PluginError` 与本体 `PluginsError` 同为 `BotError` 下的插件级基类，单复数近名；现 `PluginError` 只被接口包用例当运行期异常基类，本体无生产消费。
    - 本体 `PluginMissingError` 与 `PluginsMissingError` 近名，前者指单只插件模块缺失，后者指一只插件都没装上；先核是否属于同一类，再定去留。
- [ ] 新攒观察项并入普查：`features/` 无下划线前缀对「包内实现目录 `_` 前缀」、`_catalog_task.py` 与 `_versions_task.py` 模块说明相同、`_service.py:156/163` 同文件重复句；另有扫描器待核项归属 T1／T3／T4，不进普查。（适配器侧 `features/` 已由 12-10 解决，插件侧待插件形状定稿再核。）

### 12-12

- [ ] commit 文案清理：全史逐笔改成「正文带 `-` 要点、不用全角分号」。
  - 现读（2026-12-12，四仓全史）：本体 800 笔中 6 笔含分号、13 笔正文无 `-` 要点；SDK 61 笔中 0／5；AI 17 笔中 3／4；TG 38 笔中 2／5（同一笔可两类都占）。
  - 范围：四仓全史；清理须重写历史，并入历史整理项一起做，未重写前新笔按 `docs/release-workflow.md` 写。
  - 起因：2026-12-12 用户现读提交记录指出正文缺 `-`、带分号。

### 12-10

- [ ] 宿主私有目录内部文件名去下划线。
  - 范围：`src/`、`devtools/` 下 14 个直接含件的私有目录（`devtools/_style_checks`、`src/bot/_adapter_host`、`src/bot/_managers`、`src/data/_migrations`、`src/data/_sqlite`、`src/ui/_bridge`、`src/ui/_dialogs`、`src/ui/_dialogs/_file`、`src/ui/_dialogs/_settings`、`src/ui/_guide`、`src/ui/_lifecycle`、`src/ui/_primitives`、`src/ui/_windows`、`src/ui/_windows/_controllers`），直接放在这些目录里的非 `__init__` 下划线文件共 119 个；嵌套子目录里的下划线文件按同一判据跟改。
  - 口径：目录本身已经表示私有，内部文件再带 `_` 没有第二层含义；新适配器 `_internal/` 与插件抽屉按「内部普通名」写，不在本条范围。
  - 执行：给扫描器补「私有目录内 `.py` 与子目录名不得以 `_` 开头」判据，再按目录分批改 import 与测试；单独排班，不与插件/适配器形状迁移同窗。
  - 来路：2026-12-10 适配器形状定稿时确认，与 12-4 的 `features/` 观察项分开。
