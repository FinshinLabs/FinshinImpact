状态：待施工

# S11　devtools

## 一、范围与基数

- 目录：`devtools/` 生产码，含顶层三脚本 `check_coding_style.py`、`gates.py`、`gate_proc.py`，分包 `devtools/_style_checks/`（门面 `__init__.py` 与 14 节检查件、5 只共用件）。
- 基数：32 个 .py，共 4,558 行（不含 `devtools/tests/`）。逐文件计数：`_common.py` 280、`_s7_text.py` 258、`_s5f_facade_exports.py` 251、`gates.py` 236、`_s5_naming.py` 231、`_s8b_callback_param.py` 228、`_s8_messages.py` 199、`_s5b_naming_style.py` 199、`_s5f_consumers.py` 200、`_s4_comment.py` 184、`_s5e_enum.py` 180、`_s6b_protocol_strings.py` 166、`_s2_split.py` 164、`_s3_docstring.py` 153、`_s6_magic.py` 149、`_s1_skeleton.py` 143、`_s9_typing.py` 123、`_package_alias.py` 108、`gate_proc.py` 104、`_s5c_constants.py` 102、`_s7b_changelog.py` 97、`_waivers.py` 91、`_shared.py` 89、`_s11_docs.py` 89、`_s10_import_direction.py` 82、`_s5d_access.py` 66、`_registry.py` 60、`_s6c_link_home.py` 58、`_s12_buttons.py` 45、`_doc_carriers.py` 42、`__init__.py` 13。
- 排除：`devtools/tests/`（仅作对照读文件名与若干断言，不计入行数、不作违例依据）、`__pycache__`。
- 未读文件：本块 32 个生产 .py 全部读毕，无未读。
- 读法：`check_coding_style.py`、`gates.py`、`gate_proc.py`、`_style_checks/__init__.py` 全读；超 160 行的分节件按前言读全导入行、全部 `def`/`class` 签名与函数体。

## 二、违例清单

| 编号 | 类别 | 坐标 | 现状（现码事实，一句） | 应改成什么（对哪条卡或判据，不写方案） | 置信 |
|---|---|---|---|---|---|
| S11-01 | 轮子 | `devtools/_style_checks/_s1_skeleton.py:90-92` 与 `devtools/_style_checks/_s3_docstring.py:125-127` | 模块 docstring 的「详情行未以 `-` 起头」被两处各扫一遍，`_s1` 报 `hard=False`、`_s3` 报 `hard=True`，同一行同一文案各出一条（实证：合成模块 docstring 第二个详情行得两条，一条 `?` 一条 `H`） | 准则 1：一条规则只能一处实现；`_s3` 的 `docstring_holders` 已含模块节点 `tree`，`_s1` 的详情行循环属可删的重复件，且两处硬性档冲突会让同一写法时软时硬 | 硬 |
| S11-02 | 轮子 | `_s5_naming.py:163`、`_s5b_naming_style.py:187`、`_s5c_constants.py:44`、`_s6b_protocol_strings.py:126` | 「`Name.id` else `getattr(x,"attr","")`」取符号末段名的小算法在四处逐字重写，`_s7_text.py:85` 另有同义变体 | 准则 1：同一取法应收成 `_shared` 里一个助手，删三处、留一处 | 待核 |
| S11-03 | 多路 | `devtools/check_coding_style.py:40` 与 `:44-45` | 导入图范围有两条来路：`:40` 按命令行目标装载，`:44-45` 恒把整棵 `src` 并进；默认目标即 `["src"]`（`:144`），于是扫 `src` 时 `packaging/` 的消费方不进图，`src/system/digest.py:26 bytes_digest` 与 `src/system/migrations/__init__.py:7 run_all` 被误报「无消费者」（实证：仅扫 `src` 报 3 条待核，含此两条；全目标集扫描则消失） | 准则 9（卡 11 违例预判）：导入图范围不应由「目标清单」与「写死 src」两条路共同决定，须同源于一份清单，否则默认扫描的消费面永远缺 `packaging` 与子仓 | 硬 |
| S11-04 | 多路 | `devtools/_style_checks/_doc_carriers.py:16` 与 `devtools/gates.py:64` | 「哪些子仓」有两份互不同步的清单：`_SUBREPO_ROOTS = ("finshin/sdk","finshin/adapter/tg")` 手写两只，而 `gates._discover_subrepos` 现挂 6 只（实测多出 `finshin/bundled/ai`、`grant`、`help`、`finshin/plugin/demo`）；`_doc_carriers` 注释自承「新增子仓须同步此表」，但已漂移 | 准则 4、准则 6：子仓发现有唯一发布源（`_discover_subrepos`），md 载体表不应另手写一份；现缺的 4 仓 README/CHANGELOG 恒不被扫，实证其 CHANGELOG 行末缺句号（`finshin/bundled/ai/CHANGELOG.md:13`、`finshin/plugin/demo/CHANGELOG.md:15-16`）无任何读数 | 硬 |
| S11-05 | 多路 | `devtools/gates.py:29` 与 `:106` | 本体目标有两路来源：源码三棵树写死 `_MAIN_TARGETS = ("src","packaging","devtools")`，用例树写死 `"devtools/tests"`，而子仓源码/用例走 `_discover_subrepos` 动态发现；同一「本体有哪些树」概念被手写两份 | 准则 6（卡 11 违例预判）：本体树集与子仓库集宜同源自一份声明，否则本体新增树（如 `packaging/tests`）要改两处 | 待核 |
| S11-06 | 孤儿 | `devtools/_style_checks/_common.py:197`、`:279` | `ImportGraph.importers_of` 建时置空、`_consume` 每边写一次，全仓生产与用例零读方（`grep` 仅两处写） | 准则 3、准则 5：只写不读的字段连同为其服务的簿记一并删 | 硬 |
| S11-07 | 形状 | `devtools/_style_checks/_s5_naming.py:160-168` | `_is_plugin_entry` 只认「名字等于符号名的 `ClassDef` 且基类含 `BasePlugin`」，而四只插件入口是模块级别名（`finshin/bundled/ai/src/plugin.py:106 Plugin = AIPlugin`、`grant:39`、`help:43`、`demo:160`），别名走不上该分支，全目标集扫描实证这四只 `Plugin` 各报一条「无任何消费者」 | 准则 9（卡 11 违例预判、准则 9 判例）：自动检查误报四只真实插件入口写法，须能识别「别名的右值指向 `BasePlugin` 子类」或登记豁免 | 硬 |
| S11-08 | 多路 | `devtools/style_waivers.toml:74-78` 与 `devtools/_style_checks/_s5_naming.py:107-121` | 同一机制（加载器按名字动态取符号，导入图看不见消费方）两套处理：`DECLARATION` 签进豁免、`Plugin` 留在待核池报软性（`_check_symbol_prefix` 的无消费者分支）；两者同为动态名却待遇相反 | 准则 4（卡 11 违例预判）：同一误报成因应统一处置——要么都进判据、要么都签豁免，不许一半放行一半报 | 待核 |
| S11-09 | 形状 | `devtools/_style_checks/_s7_text.py:63` | 「插件内裸写对话话术」的入口判据只认 `file.module.startswith("finshin_bundled_")`，外装插件树 `finshin_plugin_demo`（`finshin/plugin/demo/src/plugin.py`）不进该分支，同一「插件话术应收敛」的语义对 bundled 与 demo 两条路径不等价 | 准则 4、准则 9：插件话术判据应认插件树而非仅 `finshin_bundled_` 前缀，否则外装插件恒漏扫 | 待核 |

## 三、卡与现码不符

- 卡 11「拿什么」写「`devtools/pyproject.toml` 声明 …… 与五只子仓」；现码 `[project].dependencies` 与 `[tool.uv.sources]` 各列 6 只路径子仓（`finshin-adapter-tg`、`finshin-bundled-ai`、`finshin-bundled-grant`、`finshin-bundled-help`、`finshin-plugin-demo`、`finshin-sdk`，`devtools/pyproject.toml:7-12`、`:22-27`）。卡说五只，现码六只。
- 卡 11「公开面」写「`devtools._style_checks` 门面代发六只（`devtools/_style_checks/__init__.py:6-13`）」；现门面 `:6-13` 八行代发 8 个名字（`SECTIONS`、`Finding`、`ImportGraph`、`load_files`、`run_checks`、`Waiver`、`apply_waivers`、`load_waivers`）。卡说六只，现码八只。
- 其余卡 11 坐标复核一致：`gates.py:33` `_STEPS`、`:64` `_discover_subrepos`、`:83` `_package_dirs`、`:98` `_source_targets`、`:103` `_pytest_targets`、`:200` `_emit`、`:209` `main`、`:235-236` 入口；`check_coding_style.py:36` `_run`、`:81` `_dead_finding`、`:126` `main`；`_registry.py:33-46` `_FILE_CHECKS`、`:49` `run_checks`；`_waivers.py:28-40` `covers`、`:57` `load_waivers`；`style_waivers.toml` 14 条豁免块、src 范围罩 16 条、闸门全范围罩 21 条（实跑核对属实）。

## 四、判法缺口

- G1：`devtools` 无 `devtools/__init__.py`（只有 `devtools/_style_checks/__init__.py`），模块名按顶层段解析为 `check_coding_style`、`gates`、`gate_proc`、`_style_checks.*`。`_s10_import_direction.py:34` 以 `module.split(".")[0]` 作顶层包判「同包是否应相对」，工具内 `from _style_checks import ...`（`devtools/check_coding_style.py:22`、`gates.py:22` `import gate_proc`）因顶层段不等而恒不报——「同树内一律相对导入」这条对无包根的工具树判据没盖住，实跑 `--section 导入` 对 devtools 0 条。附实例：`check_coding_style.py:22`、`gates.py:22`。

（本轮判法缺口 1 条。）

## 五、未读与没判

- `devtools/tests/` 65 只用例与 6 只夹具模块未逐读、不计；仅用于核对 `Plugin` 别名与 `installed_plugins` 的用例引用、`test_style_checker_meta.py` 的节名断言。
- 没判项：
  1. `_doc_carriers` 漏掉的 4 只 bundled/plugin 子仓 README/CHANGELOG 是否「依法应扫」——`finshin/` 整树被 `.gitignore`（`.gitignore:24`），这些 md 属子仓发布物而非本体入库文档，是否纳入只管不定的口径待拍。
  2. `_s6c_link_home.py:58` `_is_home` 用 `part in rel` 子串匹配，「`tests`」「`pack_spec.py`」等片段会把路径中任意位置含该子串的文件判为地址家，是否过宽未判。
  3. 软性「符号/门面再导出无消费者」全部可被豁免（`_waivers.py:34-40` 只罩非硬性），待核池只靠「只许减不许增」基线收口，无硬上限；本轮未判这是否构成防呆缺口。

### 附表　扫描器 14 节读/未读对照表

| # | 分节 | 是否已读 | 现码实现函数 | 声明了是否实现 |
|---|---|---|---|---|
| 1 | 文件骨架 | 已读 | `_s1_skeleton.check`（首行注释禁、模块 docstring 形状、区块标题/装饰线、主入口置底） | **部分未实现**：`style-checker.md:34` 称「查模块顺序」，现码只查首行、docstring 形状、区块标题、主入口位置，未查「docstring→导入→常量→业务→主入口」的模块排列顺序 |
| 2 | 拆分粒度 | 已读 | `_s2_split.check`（文件 300、同族顶层 >6、单类方法 >12、函数体 60/80） | 实现完整 |
| 3 | Docstring | 已读 | `_s3_docstring.check`（标题标点/冒号/分号/句号、空行、详情 `-` 起头、折行） | 实现完整（缺 docstring 显式让给 ruff D，已在 docstring 注明） |
| 4 | 注释 | 已读 | `_s4_comment.check`（定义前置注释、空行规则、悬空注释、分号/折行） | 实现完整 |
| 5 | 命名与门面导出 | 已读 | `_s5_naming.check`（聚合 `check_facade_exports`、`_check_symbol_prefix`、`_check_private_reexport`、`check_constants`、`check_style`）+ `_s5d_access.check` | 实现完整（`_s5b`/`_s5c`/`_s5f*` 经 `_s5_naming` 间接接入） |
| 6 | 魔法数字与字符串 | 已读 | `_s6_magic.check`（数字豁免）+ `_s6b_protocol_strings.check_strings` + `_s6c_link_home.check_links` | **部分未实现**：`_s6_magic.py:7` docstring 声明「函数体内裸定义的模块级名提示下沉」，`check` 只调 `_check_numbers`／`protocol`／`link`，无「函数体内定义模块级名」的判据 |
| 7 | 枚举 | 已读 | `_s5e_enum.check`（基类值型、IntEnum 严格递增/重号、auto() 比较） | 实现完整 |
| 8 | 日志与文案 | 已读 | `_s7_text.check`（禁长级别、禁 `%s` 占位、GUI 话术、插件话术、theme 令牌）+ `_s7b_changelog.check_changelog`（按 CHANGELOG 载体） | **部分未实现**：`style-checker.md:47` 称「查文案域、日志消息与异常取文案入口」，现码无「异常映射表/`describe_error` 入口」判据 |
| 9 | 文案类 | 已读 | `_s8_messages.check`（每域一类、文件命名、域前缀、使用位置注释、跨域同义、空转哨兵） | 实现完整 |
| 10 | 回调形参 | 已读 | `_s8b_callback_param.check`（事件注入名/位置、`platform_raw=object`、`ctx`、中间件 `__call__`、`*` 隔断） | 实现完整 |
| 11 | 类型注解 | 已读 | `_s9_typing.check`（缺形参/返回注解、`__init__ -> None`、裸 `type: ignore`、super 转发豁免） | 实现完整 |
| 12 | 导入 | 已读 | `_s10_import_direction.check`（同包绝对、跨层级父包取符） | 实现完整（但见 G1 对无包根树失效） |
| 13 | 文档写法 | 已读 | `_s11_docs.check`（md 分号、相对链接存在性） | 实现完整 |
| 14 | 按钮样式 | 已读 | `_s12_buttons.check`（qss 目录里越界 `QPushButton`） | **部分未实现**：`style-checker.md:50` 称「查按钮构造入口与样式来源」，现码只查样式来源（qss 越界），未查「按钮构造入口」与「按钮键只在一处定义」 |

小结：14 节全部接入执行（`_registry.run_checks`），其中 **4 节存在「只声明、部分未实现」的子规则**：文件骨架（模块顺序）、魔法数字与字符串（函数体内模块级名下沉）、日志与文案（异常取文案入口）、按钮样式（构造入口与按钮键单源）。

## 六、自证

- 扫了 `devtools/` 三顶层脚本 + `_style_checks/` 全 29 件，共 32 个生产 .py、4,558 行，逐文件全读。
- 实测取证（只读，均未改码）：`check_coding_style.py` 扫 `devtools` 0 条；扫 `src` 报 9 条待核（含 `bytes_digest`／`run_all` 误报）；扫全闸门目标集报 18 条待核、豁免 21 条；`gates._discover_subrepos` 现挂 6 子仓；`_doc_carriers._SUBREPO_ROOTS` 仅 2；`ImportGraph` memo 映射实证 14 条豁免条条有命中、无失效。
- devtools 自身合规反扫：无文件超 300 行（最大 `_common.py` 280）；无函数体超 60 行；注释密度最高 `_doc_carriers.py` 0.07、多数 ≤0.05，无「注释过多」；命名扫描 0 条；`ruff format --check` 与 `ruff check` 对 devtools 全绿。自合规无破损。
- 违例 9 条：硬 5（S11-01、03、04、06、07），待核 4（S11-02、05、08、09）。卡与现码不符 2 条。判法缺口 1 条。没判 3 条。14 节中 4 节只声明部分未实现。
- 零代码改动：本窗未编辑任何代码、配置、`.importlinter`、`pyproject.toml`；仅新增本报告一件。
