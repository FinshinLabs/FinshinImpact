状态：待施工

# 08 devtools 块调查

## 一、范围与基数

- 范围：`devtools/_style_checks/` 下 28 份 `.py`（含 `__init__.py`），加 `devtools/check_coding_style.py`、`devtools/gate_proc.py`、`devtools/gates.py`，共 31 份、4574 行。排除 `devtools/tests`、`__pycache__`、生成物。
- 定义账 332 条：class 7、def 223、模块级可复用绑定 102。方法（`FileData` 3 个 property、`ImportGraph` 8 个、`Waiver` 2 个、`FileReceipts` 3 个）按口径不进总账。
- 调用账 81 个跨文件使用点，被调块内对象 43 个；另有 2 个点引用块外 `finshin_sdk.PROJECT_MANIFEST_FILE`，不计入对象数。
- 计数口径（照 `00-统计方案.md`，并记本块的实际处理）：
  - 定义用 `ast` 枚举模块顶层 `class`/`def`/`async def` 与模块级 `Assign`/`AnnAssign` 单名绑定；导入、纯转发别名、`__all__`、`if __name__` 守卫、函数局部与循环变量不计。
  - 使用点只认「本文件用到了另一份块内文件的定义」。类型注解位（形参注解、返回注解、AnnAssign 注解、`TYPE_CHECKING` 段导入）整棵子树不计；import 行不计；同文件私有助手调用不计。同一对象同文件的多次调用逐次各记。
  - `devtools/_style_checks/__init__.py` 是 8 名门面，`devtools/check_coding_style.py` 经 `from _style_checks import ...` 取用；这 8 名的使用点按落到原定义文件计，不记到门面。门面本身不计定义。
  - 类别在本块的落地约定：分节入口与登记/路由表、包装脚本的装配与过滤入口、门禁步骤函数归 PLUGIN；单文件内部判据与 AST 助手归 OTHER；跨文件共享的判定与装载工具归 TOOL；阈值、正则、名单表、DTO、类型别名归 TYPE；路径、目录名、文件名、URL 协议头归 PATH；`gates._DOC_ENV` 归 CFG；`Finding` 构造助手与报告/回执输出归 MSG；子进程执行与流式消费归 TASK；`FileReceipts` 归 LOG。EX/BTN/UI/MIGRATE 在本块无定义（本块无 `raise`、无 logger，进度全部 `print`）。
  - 本块无 `async def`；无自定义异常类；`Finding` 的 `hard` 布尔替代了异常抛出。
- 未覆盖项（详见第六段末）：`devtools/tests/**` 全部引用按方案不计；`devtools/style_waivers.toml` 与 `devtools/pyproject.toml` 不在 `.py` 范围；扫描器运行时输出未验证；行号为本次现读的脏工作树快照。

## 二、定义账

逐文件列出。`行` 即该文件内行号；`使用面` 的 `跨 n` 是跨文件非注解使用点数，`同 m` 是仅本文件使用次数；`零` 为块内无引用。备注据函数名与已核读片段，未逐行核读者只记用途层级。

### `devtools/_style_checks/_common.py`（14）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `SECTIONS` | :23 | 元组表 | 公开 | 跨 4 | 14 项分节名表，兼作 `--section` 候选与排序键 |
| PATH | `_EXCLUDE_DIRS` | :42 | 冰封集合 | 私有 | 同 1 | 遍历跳过目录 9 项，含 `tests` |
| PATH | `_EXCLUDE_SUFFIXES` | :55 | 元组 | 私有 | 同 1 | 跳过后缀 `.egg-info` |
| PATH | `DEVTOOLS_PREFIX` | :58 | 常量 | 公开 | 跨 1 + 同 1 | 工具树前缀 `devtools/`，给引用转正豁免 |
| PATH | `CHANGELOG_NAME` | :61 | 常量 | 公开 | 跨 2 + 同 1 | 发布记录文件名 |
| TYPE | `_CJK_RE` | :63 | 正则 | 私有 | 同 1 | 中文区间判定 |
| TYPE | `Finding` | :67 | 类（frozen dataclass） | 公开 | 跨 24 | 违规条目 DTO：section/rel/line/message/hard |
| TYPE | `FileData` | :78 | 类（dataclass） | 公开 | 同 4（跨文件仅注解） | 文件上下文 DTO，带 is_init/package/stem 三 property |
| TOOL | `has_cjk` | :107 | 函数 | 公开 | 跨 7 | 中文判定，被 4 个分节共用 |
| TOOL | `load_files` | :112 | 函数 | 公开 | 跨 2 | 装载入口，遍历 + 解析 + 读 CHANGELOG |
| OTHER | `_iter_py` | :125 | 函数 | 私有 | 同 1 | 路径遍历与剔除 |
| OTHER | `_read_file` | :138 | 函数 | 私有 | 同 2 | 读文件并解析成 FileData |
| OTHER | `_extract_comments` | :162 | 函数 | 私有 | 同 1 | 整行注释抽取 |
| TOOL | `ImportGraph` | :182 | 类 | 公开 | 跨 1（另 4 处仅注解） | 导入图构建，供引用/门面判据共用 |

### `devtools/_style_checks/_doc_carriers.py`（5）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PATH | `_MD_FILE_ROOTS` | :12 | 元组 | 私有 | 同 1 | 单文件文档载体 |
| PATH | `_MD_DIR_ROOTS` | :13 | 元组 | 私有 | 同 1 | 目录载体 |
| PATH | `_SUBREPO_ROOTS` | :16 | 元组 | 私有 | 同 1 | 子仓根（sdk、adapter/tg） |
| PATH | `_MD_SKIP_DIRS` | :19 | 冰封集合 | 私有 | 同 1 | 目录载体跳过名单 |
| TOOL | `iter_md` | :22 | 函数 | 公开 | 跨 1 | 非 py 载体装载，被 `_common.load_files` 调用 |

### `devtools/_style_checks/_package_alias.py`（10）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PATH | `_PACKAGE_DIR_PATH` | :21 | 元组 | 私有 | 同 1 | 清单里包目录的三段键 |
| TYPE | `AliasCache` | :24 | 类型别名 | 公开 | 零（`_common` 注解 1 处） | `dict[Path, dict[Path, str]]` |
| TOOL | `module_name` | :27 | 函数 | 公开 | 跨 1 | 路径转点分模块名 |
| OTHER | `_aliased` | :44 | 函数 | 私有 | 同 1 | 别名命中判定 |
| OTHER | `_lookup_alias` | :56 | 函数 | 私有 | 同 1 | 单次查别名 |
| OTHER | `_upwards` | :65 | 函数 | 私有 | 同 1 | 向上逐级查表 |
| OTHER | `_table` | :75 | 函数 | 私有 | 同 1 | 取整张别名表 |
| OTHER | `_read_table` | :82 | 函数 | 私有 | 同 1 | 读清单（用块外 `PROJECT_MANIFEST_FILE`） |
| OTHER | `_load` | :93 | 函数 | 私有 | 同 1 | 缓存装载 |
| OTHER | `_dig` | :101 | 函数 | 私有 | 同 1 | 逐段下钻取值 |

### `devtools/_style_checks/_registry.py`（2）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PLUGIN | `_FILE_CHECKS` | :33 | 元组表 | 私有 | 同 1 | 12 项单文件分节登记表（另 4 分节由 `run_checks` 直接调） |
| PLUGIN | `run_checks` | :49 | 函数 | 公开 | 跨 1 | 运行全部 16 分节，按 SECTIONS 顺序归并 |

### `devtools/_style_checks/_waivers.py`（6）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_SPLIT_SECTION` | :16 | 常量 | 私有 | 同 1 | 豁免表分节名 `拆分粒度`，与 `SECTIONS` 成员同字面 |
| TYPE | `_FILE_SIZE_PREFIX` | :17 | 常量 | 私有 | 同 1 | 单文件体积违规的措辞前缀 `单文件` |
| TYPE | `Waiver` | :21 | 类（frozen dataclass） | 公开 | 同 4（跨文件仅注解） | 豁免条目，带 covers/matches_path 两方法 |
| OTHER | `_file_size_finding` | :48 | 函数 | 私有 | 同 1 | 由豁免条目复原成 Finding |
| TOOL | `load_waivers` | :58 | 函数 | 公开 | 跨 1 | 读 `devtools/style_waivers.toml` |
| TOOL | `apply_waivers` | :78 | 函数 | 公开 | 跨 1 | 按 path/section 抵消违规 |

### `devtools/_style_checks/_s10_import_direction.py`（5）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PLUGIN | `check` | :18 | 函数 | 公开 | 跨 1 | 「导入」分节入口 |
| OTHER | `_check_file` | :28 | 函数 | 私有 | 同 1 | 单文件导入形态分派 |
| OTHER | `_plain_violations` | :40 | 函数 | 私有 | 同 1 | `import a.b` 同包绝对判定 |
| OTHER | `_from_violation` | :56 | 函数 | 私有 | 同 1 | `from . import` 形态判定 |
| MSG | `_f` | :81 | 函数 | 私有 | 同 3 | 四参 Finding 构造（硬性） |

### `devtools/_style_checks/_s11_docs.py`（10）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_SEMIS` | :19 | 元组 | 私有 | 同 1 | 两种分号 `；`/`;` |
| TYPE | `_INLINE_CODE_RE` | :22 | 正则 | 私有 | 同 1 | 反引号行内代码段 |
| TYPE | `_FENCE_RE` | :25 | 正则 | 私有 | 同 1 | 围栏行开关 |
| TYPE | `_LINK_RE` | :28 | 正则 | 私有 | 同 1 | markdown 行内链接目标 |
| PATH | `_NON_FILE_PREFIXES` | :31 | 元组 | 私有 | 同 1 | 不查存在的目标前缀（外部地址、锚点） |
| PLUGIN | `check` | :34 | 函数 | 公开 | 跨 1 | 「文档写法」分节入口 |
| OTHER | `_body_lines` | :45 | 函数 | 私有 | 同 1 | 正文行切分 |
| OTHER | `_semicolon_findings` | :59 | 函数 | 私有 | 同 1 | 分号断句违规 |
| OTHER | `_link_findings` | :69 | 函数 | 私有 | 同 1 | 相对链接目标存在性 |
| MSG | `_f` | :88 | 函数 | 私有 | 同 2 | 三参 Finding 构造（硬性，节名硬编码） |

### `devtools/_style_checks/_s12_buttons.py`（7）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_SECTION` | :17 | 常量 | 私有 | 同 1 | 分节名 `按钮样式`，与 `SECTIONS` 末项同字面 |
| PATH | `_QSS_DIR` | :18 | 常量 | 私有 | 同 1 | 样式目录 |
| PATH | `_BUTTON_FILE` | :19 | 常量 | 私有 | 同 1 | 按钮样式唯一宿主文件 |
| TYPE | `_SELECTOR_RE` | :21 | 正则 | 私有 | 同 1 | `QPushButton` 选择器 |
| PLUGIN | `check` | :24 | 函数 | 公开 | 跨 1 | 「按钮样式」分节入口 |
| OTHER | `_is_window_qss` | :38 | 函数 | 私有 | 同 1 | 窗口级样式文件判定（豁免） |
| MSG | `_f` | :45 | 函数 | 私有 | 同 1 | 三参 Finding 构造，节名取 `_SECTION` |

### `devtools/_style_checks/_s1_skeleton.py`（14）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_SECTION_WORDS` | :21 | 元组表 | 私有 | 同 1 | 区块标题词 9 项 |
| TYPE | `_DECORATION_MIN` | :34 | 常量 | 私有 | 同 1 | 装饰横线最短符号数 |
| TYPE | `_DECORATION_RE` | :35 | 正则 | 私有 | 同 1 | 装饰横线/区块标题形态 |
| TYPE | `_TITLE_SLACK` | :38 | 常量 | 私有 | 同 1 | 标题词外允许的余量字数 |
| TYPE | `_SENTENCE_RE` | :39 | 正则 | 私有 | 同 1 | 成句判据，用来排除标题 |
| PLUGIN | `check` | :42 | 函数 | 公开 | 跨 1 | 「文件骨架」分节入口 |
| OTHER | `_check_first_line` | :58 | 函数 | 私有 | 同 1 | 首行规则 |
| OTHER | `_check_module_docstring` | :73 | 函数 | 私有 | 同 1 | 模块 docstring 段 |
| OTHER | `_module_docstring_node` | :93 | 函数 | 私有 | 同 1 | 取模块 docstring 字面量节点 |
| OTHER | `_check_section_titles` | :107 | 函数 | 私有 | 同 1 | 区块标题注释与装饰横线 |
| OTHER | `_is_section_title` | :122 | 函数 | 私有 | 同 1 | 去符号文本是否属区块标题 |
| OTHER | `_check_main_entry` | :132 | 函数 | 私有 | 同 1 | 主入口守卫段 |
| OTHER | `_is_name_main` | :156 | 函数 | 私有 | 同 1 | `if __name__ == "__main__"` 判定 |
| MSG | `_f` | :165 | 函数 | 私有 | 同 7 | 四参 Finding 构造（节名 `文件骨架`） |

### `devtools/_style_checks/_s2_split.py`（16）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_FILE_MAX_LINES` | :21 | 常量 | 私有 | 同 2 | 单文件行数上限 300 |
| TYPE | `_TOP_FUNC_MAX` | :22 | 常量 | 私有 | 同 2 | 顶层函数族上限 6 |
| TYPE | `_CLASS_METHOD_MAX` | :23 | 常量 | 私有 | 同 2 | 单类方法上限 12 |
| TYPE | `_BODY_REVIEW_LINES` | :24 | 常量 | 私有 | 同 2 | 函数体复核阈值 60 |
| TYPE | `_BODY_HARD_LINES` | :25 | 常量 | 私有 | 同 2 | 函数体硬阈值 80 |
| PLUGIN | `check` | :28 | 函数 | 公开 | 跨 1 | 「拆分粒度」分节入口 |
| OTHER | `_check_file` | :40 | 函数 | 私有 | 同 1 | 单文件三项粒度检查装配 |
| OTHER | `_top_func_family` | :67 | 函数 | 私有 | 同 1 | 顶层函数按词根归族 |
| OTHER | `_family_anchor` | :76 | 函数 | 私有 | 同 1 | 族代表锚点 |
| OTHER | `_word_root` | :87 | 函数 | 私有 | 同 2 | 取函数名词根 |
| OTHER | `_check_functions` | :94 | 函数 | 私有 | 同 1 | 函数族堆积判据 |
| OTHER | `_check_classes` | :120 | 函数 | 私有 | 同 1 | 类方法数与体量判据 |
| OTHER | `_all_funcs` | :143 | 函数 | 私有 | 同 1 | 全部函数定义收集 |
| OTHER | `_body_span` | :152 | 函数 | 私有 | 同 1 | 函数体行跨度 |
| OTHER | `_is_docstring` | :163 | 函数 | 私有 | 同 1 | 语句是否 docstring |
| MSG | `_f` | :172 | 函数 | 私有 | 同 5 | 四参 Finding 构造（节名 `拆分粒度`） |

### `devtools/_style_checks/_s3_docstring.py`（14）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_PAREN_RE` | :23 | 正则 | 私有 | 同 1 | 标题行括号解释 |
| TYPE | `_SEMICOLON_RE` | :24 | 正则 | 私有 | 同 1 | 两种分号，与 `devtools/_style_checks/_s4` 同值 |
| TYPE | `_SEMICOLON_LITERAL_RE` | :27 | 正则 | 私有 | 同 1 | 引号内的分号，判存活 |
| TYPE | `_EOL_PERIOD_RE` | :29 | 正则 | 私有 | 同 2 | 行尾句号 |
| TYPE | `_CN_BREAK_RE` | :30 | 正则 | 私有 | 同 2 | 中文逗号顿号分号收尾，与 `devtools/_style_checks/_s4` 同值 |
| PLUGIN | `check` | :33 | 函数 | 公开 | 跨 1 | 「Docstring」分节入口 |
| OTHER | `_check_defs` | :43 | 函数 | 私有 | 同 1 | 逐定义进 docstring 检查 |
| OTHER | `_doc_nodes` | :54 | 函数 | 私有 | 同 1 | docstring 节点收集 |
| OTHER | `_docstring_node` | :67 | 函数 | 私有 | 同 1 | 取定义节点首个 docstring 字面量 |
| OTHER | `_check_docstring_body` | :82 | 函数 | 私有 | 同 1 | docstring 正文规则 |
| OTHER | `_check_title` | :101 | 函数 | 私有 | 同 1 | 标题行规则（括号/冒号/分号/句号/折行） |
| OTHER | `_check_detail` | :130 | 函数 | 私有 | 同 1 | 细节条目行规则 |
| OTHER | `_live_semicolon` | :171 | 函数 | 私有 | 同 2 | 引号外分号存活判定 |
| MSG | `_f` | :176 | 函数 | 私有 | 同 11 | 四参 Finding 构造（节名 `Docstring`） |

### `devtools/_style_checks/_s4_comment.py`（14）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_BLOCK_END_RE` | :22 | 正则 | 私有 | 同 1 | 注释块收尾符号 |
| TYPE | `_SEMICOLON_RE` | :23 | 正则 | 私有 | 同 1 | 两种分号，与 `devtools/_style_checks/_s3` 同值 |
| TYPE | `_CN_BREAK_RE` | :24 | 正则 | 私有 | 同 1 | 中文收尾标点，与 `devtools/_style_checks/_s3` 同值 |
| TYPE | `_QUOTED_RE` | :25 | 正则 | 私有 | 同 1 | 引号内片段 |
| PLUGIN | `check` | :28 | 函数 | 公开 | 跨 1 | 「注释」分节入口，四段装配 |
| OTHER | `_def_lines` | :41 | 函数 | 私有 | 同 1 | 定义行收集 |
| OTHER | `_check_leading` | :52 | 函数 | 私有 | 同 1 | 定义上方行首注释 |
| OTHER | `_docstring_ranges` | :72 | 函数 | 私有 | 同 1 | 全部 docstring 结束行集合 |
| OTHER | `_check_spacing` | :95 | 函数 | 私有 | 同 1 | 注释与代码间距 |
| OTHER | `_leads_comment_block` | :129 | 函数 | 私有 | 同 1 | 是否领起注释块 |
| OTHER | `_check_dangling` | :144 | 函数 | 私有 | 同 1 | 悬空注释 |
| OTHER | `_next_code_line` | :166 | 函数 | 私有 | 同 2 | 下一条代码行 |
| OTHER | `_check_text` | :178 | 函数 | 私有 | 同 1 | 注释文本标点与措辞 |
| MSG | `_f` | :192 | 函数 | 私有 | 同 6 | 四参 Finding 构造（节名 `注释`） |

### `devtools/_style_checks/_s5_naming.py`（12）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PLUGIN | `check` | :26 | 函数 | 公开 | 跨 1 | 「命名与门面导出」分节入口，向下委托 4 段 |
| OTHER | `_getattr_names` | :42 | 函数 | 私有 | 同 1 | `getattr` 名字引用点 |
| OTHER | `_check_symbol_prefix` | :59 | 函数 | 私有 | 同 1 | 符号前缀判据 |
| OTHER | `_check_private_reexport` | :121 | 函数 | 私有 | 同 1 | 私有名再导出 |
| OTHER | `_imported_names` | :146 | 函数 | 私有 | 同 1 | 导入名收集 |
| OTHER | `_is_plugin_entry` | :156 | 函数 | 私有 | 同 1 | 插件入口判定 |
| OTHER | `_has_registration_decorator` | :167 | 函数 | 私有 | 同 1 | 注册装饰器判定 |
| OTHER | `_def_defs` | :181 | 函数 | 私有 | 同 1 | 定义语句收集 |
| OTHER | `_alias_defs` | :192 | 函数 | 私有 | 同 1 | 别名定义收集 |
| OTHER | `_main_entry_names` | :218 | 函数 | 私有 | 同 1 | 主入口相关取值名 |
| OTHER | `_is_name_main` | :230 | 函数 | 私有 | 同 1 | `if __name__ == "__main__"` 判定 |
| MSG | `_f` | :239 | 函数 | 私有 | 同 3 | 四参 Finding 构造（节名 `命名与门面导出`） |

### `devtools/_style_checks/_s5b_naming_style.py`（16）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_SCATTER_MIN` | :21 | 常量 | 私有 | 同 2 | 裸赋值堆积下限 3 |
| TYPE | `_CONSTANT_NAME` | :22 | 正则 | 私有 | 同 2 | 常量命名形态 |
| PLUGIN | `check_style` | :25 | 函数 | 公开 | 跨 1 | 单文件命名风格入口，被 `devtools/_style_checks/_s5.check` 调用 |
| OTHER | `_check_scatter` | :38 | 函数 | 私有 | 同 1 | 裸常量堆积判据 |
| OTHER | `_is_plain_assign` | :54 | 函数 | 私有 | 同 1 | 裸赋值判定 |
| OTHER | `_run_commented` | :67 | 函数 | 私有 | 同 2 | 连续段内/上方有无整行注释 |
| MSG | `_scatter_finding` | :75 | 函数 | 私有 | 同 2 | 堆积段首条违规描述 |
| OTHER | `_assign_name` | :88 | 函数 | 私有 | 同 1 | 赋值目标名 |
| OTHER | `_check_class_domain_prefix` | :99 | 函数 | 私有 | 同 1 | 类名领域前缀 |
| OTHER | `_camel_to_upper` | :127 | 函数 | 私有 | 同 1 | 驼峰转大写常量名 |
| OTHER | `_check_dto_suffix` | :132 | 函数 | 私有 | 同 1 | DTO 后缀判据 |
| OTHER | `_check_protocol_members` | :153 | 函数 | 私有 | 同 1 | Protocol 成员命名 |
| OTHER | `_is_private_member` | :174 | 函数 | 私有 | 同 1 | 私有成员判定 |
| OTHER | `_is_protocol` | :181 | 函数 | 私有 | 同 1 | Protocol 基类判定 |
| OTHER | `_member_names` | :190 | 函数 | 私有 | 同 1 | 成员名收集 |
| MSG | `_f` | :199 | 函数 | 私有 | 同 4 | 四参 Finding 构造（同一节名） |

### `devtools/_style_checks/_s5c_constants.py`（7）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_UPPER_CONST_RE` | :21 | 正则 | 私有 | 同 2 | 全大写常量命名 |
| TYPE | `_SNAKE_VAR_RE` | :22 | 正则 | 私有 | 同 2 | 蛇形变量命名 |
| TYPE | `_TYPE_CONSTRUCTORS` | :25 | 冰封集合 | 私有 | 同 1 | 类型构造器名 4 项，样式档不判 |
| TOOL | `owns_style` | :28 | 函数 | 公开 | 跨 1 | 该赋值是否归样式档判 |
| TOOL | `is_type_constructor` | :36 | 函数 | 公开 | 跨 1 + 同 1 | 是否类型构造器赋值 |
| PLUGIN | `check_constants` | :45 | 函数 | 公开 | 跨 1 | 常量与变量命名入口，被 `devtools/_style_checks/_s5.check` 调用 |
| MSG | `_f` | :102 | 函数 | 私有 | 同 2 | 四参 Finding 构造（节名 `命名与门面导出`） |

### `devtools/_style_checks/_s5d_access.py`（2）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | --- |
| PLUGIN | `check` | :19 | 函数 | 公开 | 跨 1 | 「导入」分节的越界取私有名检查 |
| OTHER | `_check_edge` | :32 | 函数 | 私有 | 同 1 | 跨包取私有名边界判据 |

### `devtools/_style_checks/_s5e_enum.py`（13）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_VALUE_BASES` | :19 | 冰封集合 | 私有 | 同 2 | 只允许整数取值的枚举基类 |
| TYPE | `_ALL_BASES` | :20 | 冰封集合 | 私有 | 同 1 | 枚举基类全集 |
| TYPE | `_ORDER_OPS` | :21 | 元组 | 私有 | 同 1 | 排序相关成员名 |
| PLUGIN | `check` | :24 | 函数 | 公开 | 跨 1 | 「枚举」分节入口 |
| OTHER | `_check_class` | :38 | 函数 | 私有 | 同 2 | 单枚举类判定 |
| OTHER | `_check_int_values` | :65 | 函数 | 私有 | 同 1 | 整型取值与显式赋值 |
| OTHER | `_ordering_names` | :113 | 函数 | 私有 | 同 1 | 排序成员名收集 |
| OTHER | `_root_name` | :131 | 函数 | 私有 | 同 1 | 去下划线根名 |
| OTHER | `_import_aliases` | :138 | 函数 | 私有 | 同 1 | 导入别名表 |
| OTHER | `_base_name` | :154 | 函数 | 私有 | 同 2 | 基类名解析 |
| OTHER | `_is_auto` | :163 | 函数 | 私有 | 同 1 | `auto()` 判定 |
| OTHER | `_int_literal` | :167 | 函数 | 私有 | 同 2 | 取整型字面量 |
| MSG | `_f` | :179 | 函数 | 私有 | 同 3 | 四参 Finding 构造（节名 `枚举`） |

### `devtools/_style_checks/_s5f_consumers.py`（13）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_IDENTIFIER` | :19 | 正则 | 私有 | 同 1 | 标识符抽取 |
| TOOL | `unused_private_import_findings` | :22 | 函数 | 公开 | 跨 1 | 私有导入未用违规集 |
| TOOL | `orphan_export_findings` | :46 | 函数 | 公开 | 跨 1 | 门面公开名无包外消费者（内含 `devtools/` 字面量） |
| TOOL | `lazy_targets` | :72 | 函数 | 公开 | 跨 1 + 同 1 | 惰性再导出表项 |
| TOOL | `is_subrepo` | :104 | 函数 | 公开 | 跨 1 + 同 2 | 文件是否属子仓 |
| TOOL | `is_subrepo_name` | :109 | 函数 | 公开 | 跨 1 + 同 1 | 模块名是否属子仓 |
| OTHER | `_string_literal` | :97 | 函数 | 私有 | 同 2 | 取字符串字面量 |
| OTHER | `_private_binding` | :114 | 函数 | 私有 | 同 1 | 私有绑定名 |
| OTHER | `_referenced_names` | :123 | 函数 | 私有 | 同 1 | 引用名收集 |
| OTHER | `_annotation_strings` | :135 | 函数 | 私有 | 同 1 | 注解里的字符串名 |
| OTHER | `_outside_consumed_names` | :155 | 函数 | 私有 | 同 1 | 包外生产消费名集合 |
| OTHER | `_public_exports` | :167 | 函数 | 私有 | 同 1 | 门面公开代发名与惰性键 |
| MSG | `_f` | :181 | 函数 | 私有 | 同 2 | 四参 Finding 构造（节名 `命名与门面导出`） |

### `devtools/_style_checks/_s5f_facade_exports.py`（12）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | --- |
| PLUGIN | `check` | :32 | 函数 | 公开 | 跨 1 | 门面导出检查，被 `devtools/_style_checks/_s5.check` 调用 |
| OTHER | `_outside_consumers` | :46 | 函数 | 私有 | 同 1 | 包外消费者集合 |
| OTHER | `_is_ancestor_package` | :68 | 函数 | 私有 | 同 2 | 子包用父包内部模块 |
| OTHER | `_check_module_prefix` | :73 | 函数 | 私有 | 同 1 | 子模块内外前缀规则 |
| OTHER | `_check_lazy_targets` | :105 | 函数 | 私有 | 同 1 | 惰性表目标在场 |
| OTHER | `_check_public_forwarding` | :126 | 函数 | 私有 | 同 1 | 公开再导出形态 |
| OTHER | `_public_forwarders` | :152 | 函数 | 私有 | 同 1 | 同包公开子模块代发表 |
| OTHER | `_from_module` | :169 | 函数 | 私有 | 同 2 | 解析 `from` 来源模块 |
| OTHER | `_explicit_facade_import_findings` | :181 | 函数 | 私有 | 同 1 | 显式门面导入违规 |
| OTHER | `_private_facade_import_findings` | :209 | 函数 | 私有 | 同 1 | 私有名经门面外流 |
| OTHER | `_check_all_declared` | :238 | 函数 | 私有 | 同 1 | `__all__` 声明齐全性 |
| MSG | `_f` | :266 | 函数 | 私有 | 同 7 | 四参 Finding 构造（节名 `命名与门面导出`） |

### `devtools/_style_checks/_s6_magic.py`（10）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_SENTINELS` | :24 | 冰封集合 | 私有 | 同 1 | 约定数值哨兵 |
| TYPE | `_TIME_UNITS` | :25 | 冰封集合 | 私有 | 同 1 | 时间单位名 |
| PLUGIN | `check` | :28 | 函数 | 公开 | 跨 1 | 「魔法数字与字符串」分节入口，向下委托 2 段 |
| OTHER | `_check_numbers` | :40 | 函数 | 私有 | 同 1 | 魔法数字判据 |
| OTHER | `_innermost_owners` | :74 | 函数 | 私有 | 同 1 | 数值最近归属结点 |
| OTHER | `_named_assign_lines` | :85 | 函数 | 私有 | 同 1 | 已命名赋值行 |
| OTHER | `_structural_parents` | :110 | 函数 | 私有 | 同 1 | 结构父链 |
| OTHER | `_const_nodes` | :130 | 函数 | 私有 | 同 6 | 常量结点收集 |
| OTHER | `_exempt_number` | :139 | 函数 | 私有 | 同 1 | 豁免数值判定 |
| MSG | `_f` | :148 | 函数 | 私有 | 同 1 | 四参 Finding 构造（节名 `魔法数字与字符串`） |

### `devtools/_style_checks/_s6b_protocol_strings.py`（13）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_STR_MIN_LEN` | :20 | 常量 | 私有 | 同 1 | 协议串最短长度 3 |
| TYPE | `_STR_MAX_LEN` | :21 | 常量 | 私有 | 同 1 | 协议串最长长度 |
| TYPE | `_SKIP_CONTAINERS` | :24 | 冰封集合 | 私有 | 同 1 | 跳过的容器结点 |
| TYPE | `_LOGGER_FUNC` | :27 | 常量 | 私有 | 同 1 | 日志域名入口函数名 |
| PLUGIN | `check_strings` | :30 | 函数 | 公开 | 跨 1 | 协议字符串段入口 |
| OTHER | `_non_protocol_nodes` | :69 | 函数 | 私有 | 同 1 | 非协议串结点 |
| OTHER | `_all_args` | :94 | 函数 | 私有 | 同 1 | 全部实参结点 |
| OTHER | `_mark_strings` | :105 | 函数 | 私有 | 同 4 | 标记字符串用处 |
| OTHER | `_mark_str` | :114 | 函数 | 私有 | 同 2 | 单串标记 |
| OTHER | `_is_logger_call` | :120 | 函数 | 私有 | 同 1 | 日志入口调用判定 |
| OTHER | `_parent_container` | :130 | 函数 | 私有 | 同 1 | 所在容器结点 |
| OTHER | `_contains` | :159 | 函数 | 私有 | 同 2 | 结点包含判定 |
| MSG | `_f_by` | :164 | 函数 | 私有 | 同 1 | 按 rel 构造 Finding（首参是 rel 不是 FileData） |

### `devtools/_style_checks/_s6c_link_home.py`（4）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PATH | `_LINK_HOMES` | :20 | 元组表 | 私有 | 同 1 | 地址落在哪些文件/目录属合法 8 项 |
| PATH | `_SCHEMES` | :31 | 元组 | 私有 | 同 1 | URL 协议头 2 项 |
| PLUGIN | `check_links` | :34 | 函数 | 公开 | 跨 1 | 「魔法数字与字符串」的链接落点段 |
| OTHER | `_is_home` | :57 | 函数 | 私有 | 同 1 | 文件是否属地址的家 |

### `devtools/_style_checks/_s7_text.py`（18）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_GUI_LOG_CALLS` | :24 | 冰封集合 | 私有 | 同 3 | 界面日志/打印函数名 |
| TYPE | `_MIN_BUSINESS_LEN` | :37 | 常量 | 私有 | 同 1 | 业务文案最短长度 6 |
| TYPE | `_BANNED_LEVELS` | :40 | 冰封集合 | 私有 | 同 1 | 禁用日志级别 |
| TYPE | `_LOGGER_SUFFIXES` | :43 | 元组 | 私有 | 同 2 | logger 变量名后缀 |
| TYPE | `_LAZY_PLACEHOLDER` | :46 | 正则 | 私有 | 同 1 | 惰性日志占位符 |
| PLUGIN | `check` | :49 | 函数 | 公开 | 跨 1 | 「日志与文案」分节入口 |
| OTHER | `_is_message_module` | :66 | 函数 | 私有 | 同 1 | 文案模块判定 |
| OTHER | `_check_log_levels` | :74 | 函数 | 私有 | 同 1 | 日志级别 |
| OTHER | `_lazy_log_message` | :97 | 函数 | 私有 | 同 1 | 惰性日志消息形态 |
| OTHER | `_check_lazy_log_args` | :109 | 函数 | 私有 | 同 1 | 惰性日志实参 |
| OTHER | `_log_call_lines` | :129 | 函数 | 私有 | 同 2 | 日志/打印调用覆盖行 |
| OTHER | `_string_nodes` | :147 | 函数 | 私有 | 同 3 | 字符串结点收集 |
| OTHER | `_check_gui_text` | :156 | 函数 | 私有 | 同 1 | 界面文案 |
| OTHER | `_check_bot_text` | :187 | 函数 | 私有 | 同 1 | 机器人文案 |
| OTHER | `_check_theme_tokens` | :209 | 函数 | 私有 | 同 1 | 主题词元 |
| OTHER | `_docstring_lines` | :228 | 函数 | 私有 | 同 3 | 全部 docstring 覆盖行 |
| OTHER | `_in_fstring` | :251 | 函数 | 私有 | 同 1 | 串是否属 f-string |
| MSG | `_f` | :260 | 函数 | 私有 | 同 6 | 四参 Finding 构造（节名 `日志与文案`） |

### `devtools/_style_checks/_s7b_changelog.py`（9）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_CN_SEMICOLON` | :19 | 常量 | 私有 | 同 1 | 全角分号单串 |
| TYPE | `_HEADING_RE` | :22 | 正则 | 私有 | 同 1 | `## [版本]` 段标题行 |
| TYPE | `_SEGMENT_RE` | :25 | 正则 | 私有 | 同 1 | 版本号三段形态 |
| TYPE | `_DATE_SUFFIX_RE` | :28 | 正则 | 私有 | 同 1 | 发布日期后缀 |
| TYPE | `_BULLET_RE` | :31 | 正则 | 私有 | 同 1 | 列表子项行 |
| PLUGIN | `check_changelog` | :34 | 函数 | 公开 | 跨 1 | 「日志与文案」的发布记录段 |
| OTHER | `_line_findings` | :45 | 函数 | 私有 | 同 1 | 逐行判据 |
| OTHER | `_heading_findings` | :61 | 函数 | 私有 | 同 1 | 版本段标题判据 |
| MSG | `_f` | :96 | 函数 | 私有 | 同 5 | 三参 Finding 构造（节名 `日志与文案` 硬编码） |

### `devtools/_style_checks/_s8_messages.py`（13）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PATH | `_MESSAGES_PACKAGE` | :23 | 常量 | 私有 | 同 1 | 文案包名 |
| TYPE | `_CLASS_SUFFIX` | :26 | 常量 | 私有 | 同 3 | 文案类后缀 `Message` |
| PATH | `_DOMAIN_DIR` | :29 | 常量 | 私有 | 同 1 | 文案域目录名 |
| PLUGIN | `check` | :32 | 函数 | 公开 | 跨 1 | 「文案类」分节入口 |
| OTHER | `_check_matcher_live` | :69 | 函数 | 私有 | 同 1 | 匹配器存活判定 |
| OTHER | `_check_file_naming` | :83 | 函数 | 私有 | 同 1 | 文案文件名 |
| OTHER | `_check_members` | :115 | 函数 | 私有 | 同 1 | 成员规则 |
| OTHER | `_member_items` | :144 | 函数 | 私有 | 同 1 | 成员项收集 |
| OTHER | `_group_commented` | :161 | 函数 | 私有 | 同 2 | 成员组注释覆盖判定 |
| OTHER | `_class_str_values` | :180 | 函数 | 私有 | 同 1 | 类内字符串取值 |
| OTHER | `_snake` | :194 | 函数 | 私有 | 同 1 | 转蛇形 |
| OTHER | `_camel_to_upper` | :199 | 函数 | 私有 | 同 2 | 驼峰转大写 |
| MSG | `_f` | :204 | 函数 | 私有 | 同 6 | 四参 Finding 构造（节名 `文案类`） |

### `devtools/_style_checks/_s8b_callback_param.py`（22）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | --- |
| TYPE | `_RAW_PARAM` | :22 | 常量 | 私有 | 同 2 | 原始消息形参名 |
| TYPE | `_PLATFORM_RAW_PARAM` | :25 | 常量 | 私有 | 同 1 | 平台原始形参名 |
| TYPE | `_PLATFORM_RAW_TYPE` | :26 | 常量 | 私有 | 同 2 | 平台原始类型名 |
| TYPE | `_CTX_PARAM` | :29 | 常量 | 私有 | 同 2 | 上下文形参名 |
| TYPE | `_CTX_TYPE` | :30 | 常量 | 私有 | 同 1 | 上下文类型名 |
| TYPE | `_MIDDLEWARE_PARAMS` | :33 | 元组 | 私有 | 同 2 | 中间件形参名 |
| TYPE | `_MIDDLEWARE_SUFFIX` | :34 | 常量 | 私有 | 同 1 | 中间件类后缀 |
| TYPE | `_CALL_NAME` | :35 | 常量 | 私有 | 同 3 | 回调调用名 |
| TYPE | `_RECEIVERS` | :38 | 冰封集合 | 私有 | 同 1 | 接收者名 `self`/`cls` |
| TYPE | `_EVENT_TYPES` | :41 | 冰封集合 | 私有 | 同 1 | 注入的原始事件类型名 |
| PLUGIN | `check` | :44 | 函数 | 公开 | 跨 1 | 「回调形参」分节入口 |
| OTHER | `_check_injection` | :60 | 函数 | 私有 | 同 1 | 注入形参判据 |
| OTHER | `_check_middleware` | :120 | 函数 | 私有 | 同 1 | 中间件形参判据 |
| OTHER | `_check_swappable` | :153 | 函数 | 私有 | 同 1 | 可替换形参判据 |
| OTHER | `_params` | :175 | 函数 | 私有 | 同 3 | 形参列表 |
| OTHER | `_is_callback_slot` | :186 | 函数 | 私有 | 同 1 | 回调位判定 |
| OTHER | `_is_platform_raw` | :191 | 函数 | 私有 | 同 2 | 平台原始形参判定 |
| OTHER | `_is_event_arg` | :196 | 函数 | 私有 | 同 2 | 事件实参判定 |
| OTHER | `_is_ctx_arg` | :201 | 函数 | 私有 | 同 1 | 上下文实参判定 |
| OTHER | `_annotation_names` | :206 | 函数 | 私有 | 同 4 | 注解里的名字 |
| OTHER | `_type_text` | :219 | 函数 | 私有 | 同 3 | 注解文本 |
| MSG | `_f` | :227 | 函数 | 私有 | 同 8 | 四参 Finding 构造（节名 `回调形参`） |

### `devtools/_style_checks/_s9_typing.py`（8）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| TYPE | `_EXEMPT_PARAMS` | :21 | 冰封集合 | 私有 | 同 1 | 豁免形参 `self`/`cls` |
| TYPE | `_BARE_IGNORE_RE` | :24 | 正则 | 私有 | 同 1 | 未带错误码的抑制标记 |
| PLUGIN | `check` | :27 | 函数 | 公开 | 跨 1 | 「类型注解」分节入口 |
| OTHER | `_check_bare_ignores` | :38 | 函数 | 私有 | 同 1 | 裸抑制标记 |
| OTHER | `_check_defs` | :49 | 函数 | 私有 | 同 1 | 逐定义注解检查 |
| OTHER | `_is_super_forward` | :93 | 函数 | 私有 | 同 1 | `super` 透传判定 |
| OTHER | `_is_simple_lambda_stub` | :112 | 函数 | 私有 | 同 1 | 简单 lambda 桩判定 |
| MSG | `_f` | :122 | 函数 | 私有 | 同 4 | 四参 Finding 构造（节名 `类型注解`） |

### `devtools/check_coding_style.py`（9）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | --- |
| PATH | `_HERE` | :17 | 路径表达式 | 私有 | 同 4 | 脚本所在目录 |
| PATH | `_ROOT` | :18 | 路径表达式 | 私有 | 同 4 | 仓库根 |
| PATH | `_WAIVER_FILE` | :33 | 路径表达式 | 私有 | 同 1 | 豁免表路径 |
| PLUGIN | `_run` | :36 | 函数 | 私有 | 同 1 | 装载 + 跑全分节 |
| PLUGIN | `_filter_findings` | :57 | 函数 | 私有 | 同 1 | 单选分节过滤 |
| MSG | `_dead_finding` | :81 | 函数 | 私有 | 同 1 | 豁免表中的失效条目转违规 |
| PLUGIN | `_judged_dead` | :92 | 函数 | 私有 | 同 1 | 失效豁免判定 |
| MSG | `_render` | :107 | 函数 | 私有 | 同 1 | 报告输出 |
| PLUGIN | `main` | :126 | 函数 | 公开 | 同 1 | CLI 入口（`argparse`） |

### `devtools/gate_proc.py`（5）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | --- |
| TYPE | `_RC_NOT_FOUND` | :15 | 常量 | 私有 | 同 2 | 工具缺失返回码 127 |
| TYPE | `_HEARTBEAT_SECONDS` | :16 | 常量 | 私有 | 同 1 | 心跳间隔 20 秒 |
| TASK | `run` | :19 | 函数 | 公开 | 跨 5 | 子进程运行并采集输出 |
| TASK | `stream` | :52 | 函数 | 公开 | 跨 1 | 流式运行并逐行回调 |
| LOG | `FileReceipts` | :83 | 类 | 公开 | 跨 1 | 写文件回执（`__init__`/`feed`/`close`） |

### `devtools/gates.py`（29）

| 类别 | 对象 | 行 | 类型 | 公开度 | 使用面 | 备注 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| PATH | `_HERE` | :26 | 路径表达式 | 私有 | 同 1 | 脚本所在目录 |
| PATH | `_ROOT` | :27 | 路径表达式 | 私有 | 同 12 | 仓库根 |
| PATH | `_MAIN_TARGETS` | :29 | 元组 | 私有 | 同 1 | 主目标目录 3 项 |
| PATH | `_MOUNT_ROOT` | :30 | 常量 | 私有 | 同 1 | 挂载根 `finshin` |
| PATH | `_IGNORED_PARTS` | :31 | 冰封集合 | 私有 | 同 1 | 路径忽略段 |
| TYPE | `_STEPS` | :33 | 元组表 | 私有 | 同 3 | 五步顺序表 |
| TYPE | `_IS_WINDOWS` | :35 | 比较表达式 | 私有 | 同 2 | 平台判定 |
| PATH | `_VENV_SCRIPTS_DIR` | :38 | 条件表达式 | 私有 | 同 1 | 虚拟环境脚本目录 |
| PATH | `_EXE_SUFFIX` | :39 | 条件表达式 | 私有 | 同 1 | 可执行后缀 |
| CFG | `_DOC_ENV` | :42 | 字典 | 私有 | 同 3 | 文档环境变量 |
| TYPE | `_FAIL_TAIL_LINES` | :43 | 常量 | 私有 | 同 1 | 失败尾行数 30 |
| TYPE | `_Subrepo` | :47 | 类（frozen dataclass） | 私有 | 同 3 | 子仓 DTO：名/路径/清单 |
| TYPE | `_StepResult` | :56 | 类（dataclass） | 私有 | 同 7 | 步骤结果 DTO：名/返回码/输出 |
| OTHER | `_discover_subrepos` | :64 | 函数 | 私有 | 同 2 | 子仓发现 |
| OTHER | `_package_dirs` | :83 | 函数 | 私有 | 同 1 | 包目录解析 |
| OTHER | `_subrepo_sources` | :93 | 函数 | 私有 | 同 1 | 子仓源文件 |
| OTHER | `_source_targets` | :98 | 函数 | 私有 | 同 3 | 送给静态检查的目标集 |
| OTHER | `_pytest_targets` | :103 | 函数 | 私有 | 同 2 | 测试目标集 |
| OTHER | `_venv_tool` | :109 | 函数 | 私有 | 同 6 | 虚拟环境内工具定位 |
| OTHER | `_match_int` | :114 | 函数 | 私有 | 同 7 | 从输出里取整数 |
| PLUGIN | `_step_ruff` | :120 | 函数 | 私有 | 同 1 | ruff 步 |
| PLUGIN | `_step_pyright` | :137 | 函数 | 私有 | 同 1 | pyright 步 |
| PLUGIN | `_step_imports` | :152 | 函数 | 私有 | 同 1 | 导入连通性步 |
| PLUGIN | `_step_style` | :161 | 函数 | 私有 | 同 1 | 样式步（子进程调 `devtools/check_coding_style.py`） |
| PLUGIN | `_step_pytest` | :175 | 函数 | 私有 | 同 1 | 测试步 |
| PLUGIN | `_STEP_FUNCS` | :186 | 字典表 | 私有 | 同 1 | 步骤名到函数登记表 |
| PLUGIN | `_run_step` | :195 | 函数 | 私有 | 同 1 | 单步执行与结果整形 |
| MSG | `_emit` | :200 | 函数 | 私有 | 同 1 | 结果输出措辞 |
| PLUGIN | `main` | :209 | 函数 | 公开 | 同 1 | CLI 入口（`argparse`） |

### `devtools/_style_checks/__init__.py`（0）

门面文件，8 个 `X as X` 纯转发名不计定义：`SECTIONS`、`Finding`、`ImportGraph`、`load_files`、`run_checks`、`Waiver`、`apply_waivers`、`load_waivers`。其消费点已按原定义文件计入调用账。

## 三、调用账

共 81 点，按类别分表。`形态` 分：调用、实例化、常量引用、属性调用。注解位引用一律不计，单列在表后。

### TYPE（28 点）

| 类别 | 被用对象（定义处） | 使用点 | 形态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| TYPE | `Finding`（`devtools/_style_checks/_common.py:67`） | `devtools/_style_checks/_s10_import_direction.py:83` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s11_docs.py:90` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s12_buttons.py:47` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s1_skeleton.py:167` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s2_split.py:174` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s3_docstring.py:178` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s4_comment.py:194` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s5_naming.py:241` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s5b_naming_style.py:201` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s5c_constants.py:104` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s5d_access.py:58` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s5e_enum.py:181` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s5f_consumers.py:183` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s5f_facade_exports.py:268` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s6_magic.py:150` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s6b_protocol_strings.py:166` | 实例化 | `_f_by` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s6c_link_home.py:46` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s7_text.py:262` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s7b_changelog.py:98` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s8_messages.py:58` | 实例化 | 直接构造（非 `_f`） |
| TYPE | `Finding` | `devtools/_style_checks/_s8_messages.py:206` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s8b_callback_param.py:229` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/_style_checks/_s9_typing.py:124` | 实例化 | `_f` 内 |
| TYPE | `Finding` | `devtools/check_coding_style.py:83` | 实例化 | 失效豁免条目构造 |
| TYPE | `SECTIONS`（`devtools/_style_checks/_common.py:23`） | `devtools/check_coding_style.py:77` | 常量引用 | 分节名校验 |
| TYPE | `SECTIONS` | `devtools/check_coding_style.py:100` | 常量引用 | 单节过滤 |
| TYPE | `SECTIONS` | `devtools/check_coding_style.py:138` | 常量引用 | `--section` 候选 |
| TYPE | `SECTIONS` | `devtools/check_coding_style.py:155` | 常量引用 | 报告分节顺序 |

### PLUGIN（22 点）

| 类别 | 被用对象（定义处） | 使用点 | 形态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| PLUGIN | `devtools/_style_checks/_s1_skeleton.check`（:42） | `devtools/_style_checks/_registry.py:34` | 常量引用 | `_FILE_CHECKS` 表项 |
| PLUGIN | `devtools/_style_checks/_s2_split.check`（:28） | `devtools/_style_checks/_registry.py:35` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s3_docstring.check`（:33） | `devtools/_style_checks/_registry.py:36` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s4_comment.check`（:28） | `devtools/_style_checks/_registry.py:37` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s5e_enum.check`（:24） | `devtools/_style_checks/_registry.py:38` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s6_magic.check`（:28） | `devtools/_style_checks/_registry.py:39` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s7_text.check`（:49） | `devtools/_style_checks/_registry.py:40` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s8_messages.check`（:32） | `devtools/_style_checks/_registry.py:41` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s8b_callback_param.check`（:44） | `devtools/_style_checks/_registry.py:42` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s9_typing.check`（:27） | `devtools/_style_checks/_registry.py:43` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s10_import_direction.check`（:18） | `devtools/_style_checks/_registry.py:44` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s12_buttons.check`（:24） | `devtools/_style_checks/_registry.py:45` | 常量引用 | 表项 |
| PLUGIN | `devtools/_style_checks/_s7b_changelog.check_changelog`（:34） | `devtools/_style_checks/_registry.py:56` | 调用 | 需非 py 载体，单独传参 |
| PLUGIN | `devtools/_style_checks/_s11_docs.check`（:34） | `devtools/_style_checks/_registry.py:57` | 调用 | 同上 |
| PLUGIN | `devtools/_style_checks/_s5_naming.check`（:26） | `devtools/_style_checks/_registry.py:58` | 调用 | 同上 |
| PLUGIN | `devtools/_style_checks/_s5d_access.check`（:19） | `devtools/_style_checks/_registry.py:59` | 调用 | 同上 |
| PLUGIN | `devtools/_style_checks/_s5f_facade_exports.check`（:32） | `devtools/_style_checks/_s5_naming.py:31` | 调用 | 命名分节的门面段委托 |
| PLUGIN | `devtools/_style_checks/_s5c_constants.check_constants`（:45） | `devtools/_style_checks/_s5_naming.py:37` | 调用 | 命名分节常量段委托 |
| PLUGIN | `devtools/_style_checks/_s5b_naming_style.check_style`（:25） | `devtools/_style_checks/_s5_naming.py:38` | 调用 | 命名分节样式段委托 |
| PLUGIN | `devtools/_style_checks/_s6b_protocol_strings.check_strings`（:30） | `devtools/_style_checks/_s6_magic.py:35` | 调用 | 魔法串段委托 |
| PLUGIN | `devtools/_style_checks/_s6c_link_home.check_links`（:34） | `devtools/_style_checks/_s6_magic.py:36` | 调用 | 链接落点段委托 |
| PLUGIN | `run_checks`（`devtools/_style_checks/_registry.py:49`） | `devtools/check_coding_style.py:47` | 调用 | 经门面导入后调 |

### TOOL（21 点）

| 类别 | 被用对象（定义处） | 使用点 | 形态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| TOOL | `has_cjk`（`devtools/_style_checks/_common.py:107`） | `devtools/_style_checks/_s3_docstring.py:118` | 调用 | 标题折行判据 |
| TOOL | `has_cjk` | `devtools/_style_checks/_s3_docstring.py:157` | 调用 | 细节行判据 |
| TOOL | `has_cjk` | `devtools/_style_checks/_s4_comment.py:185` | 调用 | 注释文本判据 |
| TOOL | `has_cjk` | `devtools/_style_checks/_s7_text.py:164` | 调用 | 界面文案判据 |
| TOOL | `has_cjk` | `devtools/_style_checks/_s7_text.py:195` | 调用 | 机器人文案判据 |
| TOOL | `has_cjk` | `devtools/_style_checks/_s7_text.py:216` | 调用 | 主题词元判据 |
| TOOL | `has_cjk` | `devtools/_style_checks/_s8_messages.py:188` | 调用 | 文案取值判据 |
| TOOL | `load_files`（`devtools/_style_checks/_common.py:112`） | `devtools/check_coding_style.py:40` | 调用 | 默认装载 |
| TOOL | `load_files` | `devtools/check_coding_style.py:44` | 调用 | 额外装载 `src` |
| TOOL | `ImportGraph`（`devtools/_style_checks/_common.py:182`） | `devtools/check_coding_style.py:46` | 实例化 | 建图 |
| TOOL | `iter_md`（`devtools/_style_checks/_doc_carriers.py:22`） | `devtools/_style_checks/_common.py:120` | 调用 | 非 py 载体装载 |
| TOOL | `module_name`（`devtools/_style_checks/_package_alias.py:27`） | `devtools/_style_checks/_common.py:141` | 调用 | 装配 FileData |
| TOOL | `owns_style`（`devtools/_style_checks/_s5c_constants.py:28`） | `devtools/_style_checks/_s5_naming.py:212` | 调用 | 样式归属委托 |
| TOOL | `is_type_constructor`（`devtools/_style_checks/_s5c_constants.py:36`） | `devtools/_style_checks/_s5_naming.py:206` | 调用 | 构造器豁免判据 |
| TOOL | `unused_private_import_findings`（`devtools/_style_checks/_s5f_consumers.py:22`） | `devtools/_style_checks/_s5f_facade_exports.py:39` | 调用 | 门面段取对侧判据 |
| TOOL | `orphan_export_findings`（`devtools/_style_checks/_s5f_consumers.py:46`） | `devtools/_style_checks/_s5f_facade_exports.py:41` | 调用 | 同上 |
| TOOL | `lazy_targets`（`devtools/_style_checks/_s5f_consumers.py:72`） | `devtools/_style_checks/_s5f_facade_exports.py:111` | 调用 | 惰性表 |
| TOOL | `is_subrepo`（`devtools/_style_checks/_s5f_consumers.py:104`） | `devtools/_style_checks/_s5f_facade_exports.py:214` | 调用 | 子仓豁免 |
| TOOL | `is_subrepo_name`（`devtools/_style_checks/_s5f_consumers.py:109`） | `devtools/_style_checks/_s5f_facade_exports.py:220` | 调用 | 子仓豁免 |
| TOOL | `load_waivers`（`devtools/_style_checks/_waivers.py:58`） | `devtools/check_coding_style.py:50` | 调用 | 读豁免表 |
| TOOL | `apply_waivers`（`devtools/_style_checks/_waivers.py:78`） | `devtools/check_coding_style.py:69` | 调用 | 抵消违规 |

### TASK（6 点）

| 类别 | 被用对象（定义处） | 使用点 | 形态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| TASK | `run`（`devtools/gate_proc.py:19`） | `devtools/gates.py:124` | 属性调用 | ruff 步 |
| TASK | `run` | `devtools/gates.py:127` | 属性调用 | ruff 自查码 |
| TASK | `run` | `devtools/gates.py:147` | 属性调用 | pyright 步 |
| TASK | `run` | `devtools/gates.py:154` | 属性调用 | 导入连通性步 |
| TASK | `run` | `devtools/gates.py:168` | 属性调用 | 样式步子进程 |
| TASK | `stream`（`devtools/gate_proc.py:52`） | `devtools/gates.py:180` | 属性调用 | 测试步流式 |

### PATH（3 点）

| 类别 | 被用对象（定义处） | 使用点 | 形态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| PATH | `CHANGELOG_NAME`（`devtools/_style_checks/_common.py:61`） | `devtools/_style_checks/_s11_docs.py:38` | 常量引用 | 文档载体入库 |
| PATH | `CHANGELOG_NAME` | `devtools/_style_checks/_s7b_changelog.py:38` | 常量引用 | 发布记录入库 |
| PATH | `DEVTOOLS_PREFIX`（`devtools/_style_checks/_common.py:58`） | `devtools/_style_checks/_s5d_access.py:26` | 常量引用 | 工具树越界豁免 |

### LOG（1 点）

| 类别 | 被用对象（定义处） | 使用点 | 形态 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| LOG | `FileReceipts`（`devtools/gate_proc.py:83`） | `devtools/gates.py:178` | 实例化 | 写回执 |

### 只以注解出现的对象（0 点，不算消费）

`FileData`（`devtools/_style_checks/_common.py:78`，被 10 余处 `TYPE_CHECKING` 段导入作注解）、`Waiver`（`devtools/_style_checks/_waivers.py:21`，`devtools/check_coding_style.py` 注解位 1 处）、`ImportGraph`（除 `devtools/check_coding_style.py:46` 实例化外，另有 4 处仅注解）、`AliasCache`（`devtools/_style_checks/_package_alias.py:24`，`devtools/_style_checks/_common.py` 注解位 1 处）。这些对象在本块内没有跨文件的运行期使用点。

### 块外引用（不进对象数）

`finshin_sdk.PROJECT_MANIFEST_FILE` 2 点：`devtools/_style_checks/_package_alias.py:84`（读清单）、`devtools/gates.py:70`（子仓清单）。

## 四、重复候选

先做规范化精确比对（去 docstring 后 `ast.dump`），再做掩码归一（字符串/数字/标识符抹平），最后人工看近似与同用途。共 25 条：D0 5、D1 7、D2 6、D3 1、D4 6。D3 与 D4 按方案单列。

### D0 精确重复（5）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| D0-1 | MSG | `devtools/_style_checks/_s5_naming.py:239` `_f` | `devtools/_style_checks/_s5b_naming_style.py:199`、`devtools/_style_checks/_s5c_constants.py:102`、`devtools/_style_checks/_s5f_consumers.py:181`、`devtools/_style_checks/_s5f_facade_exports.py:266` | 去 docstring 后 `ast.dump` 完全一致；body 同为 `return Finding("命名与门面导出", file.rel, line, message, hard)`（仅 `devtools/_style_checks/_s5c` 的 docstring 措辞是「构造命名分节违规条目」） | D0 | `_common` 建唯一构造器，节名作参数 | 高 |
| D0-2 | OTHER | `devtools/_style_checks/_s1_skeleton.py:156` `_is_name_main` | `devtools/_style_checks/_s5_naming.py:230` `_is_name_main` | 同体，同语义：判 `if __name__ == "__main__"` 守卫 | D0 | `_common`（AST 助手） | 高 |
| D0-3 | OTHER | `devtools/_style_checks/_s5b_naming_style.py:127` `_camel_to_upper` | `devtools/_style_checks/_s8_messages.py:199` `_camel_to_upper` | 同体，同语义：驼峰转大写常量名 | D0 | `_common`（命名工具） | 高 |
| D0-4 | TYPE | `devtools/_style_checks/_s3_docstring.py:24` `_SEMICOLON_RE` | `devtools/_style_checks/_s4_comment.py:23` `_SEMICOLON_RE` | 同值正则 `[;；]`，同语义：两种分号 | D0 | `_common` 正则表 | 高 |
| D0-5 | TYPE | `devtools/_style_checks/_s3_docstring.py:30` `_CN_BREAK_RE` | `devtools/_style_checks/_s4_comment.py:24` `_CN_BREAK_RE` | 同值正则 `[，、；;]$`，同语义：中文逗号顿号分号收尾 | D0 | `_common` 正则表 | 高 |

### D1 近似（7）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| D1-1 | MSG | `devtools/_style_checks/_s10_import_direction.py:81` `_f` | `devtools/_style_checks/_s1_skeleton.py:165`、`devtools/_style_checks/_s2_split.py:172`、`devtools/_style_checks/_s3_docstring.py:176`、`devtools/_style_checks/_s4_comment.py:192`、`devtools/_style_checks/_s5e_enum.py:179`、`devtools/_style_checks/_s6_magic.py:148`、`devtools/_style_checks/_s7_text.py:260`、`devtools/_style_checks/_s8_messages.py:204`、`devtools/_style_checks/_s8b_callback_param.py:227`、`devtools/_style_checks/_s9_typing.py:122` 的 `_f` | 四参签名，掩码归一后与 D0-1 同体；差别只在节名字面量（导入/文件骨架/拆分粒度/Docstring/注释/枚举/魔法数字与字符串/日志与文案/文案类/回调形参/类型注解） | D1 | 与 D0-1 合并进 `_common` | 高 |
| D1-2 | MSG | `devtools/_style_checks/_s11_docs.py:88` `_f` | `devtools/_style_checks/_s7b_changelog.py:96`、`devtools/_style_checks/_s12_buttons.py:45` 的 `_f` | 三参签名，`hard` 恒 True；`devtools/_style_checks/_s11`/`devtools/_style_checks/_s7b` 掩码后完全同体，`devtools/_style_checks/_s12` 用 `_SECTION` 常量而另两处用字面量 | D1 | 同上，并入统一构造器 | 中 |
| D1-3 | OTHER | `devtools/_style_checks/_s1_skeleton.py:98-104` docstring 判定 | `devtools/_style_checks/_s2_split.py:165-169`、`devtools/_style_checks/_s3_docstring.py:73-79`、`devtools/_style_checks/_s4_comment.py:86-91`、`devtools/_style_checks/_s7_text.py:242-247` | 同一惯用法 5 份：`body[0]` 是 `ast.Expr` 且其 `value` 是 str `ast.Constant`；`devtools/_style_checks/_s2` 判语句、其余取节点 | D1 | `_common` 出 `docstring_expr(node)` | 高 |
| D1-4 | OTHER | `devtools/_style_checks/_s4_comment.py:72` `_docstring_ranges` | `devtools/_style_checks/_s7_text.py:228` `_docstring_lines` | holders 构造（tree + 遍历三类定义节点）与首句判定逐行同构，仅一处收 `end_lineno`、一处收整段 `range` | D1 | `_common`（`devtools/_style_checks/_s4` 版本泛化出两种视图） | 高 |
| D1-5 | TYPE | `devtools/_style_checks/_s12_buttons.py:17` `_SECTION`（`按钮样式`） | `devtools/_style_checks/_common.py:37` `SECTIONS` 第 14 项 | 同字面同义：分节名在表里已有一份，节文件内又硬留一份 | D1 | 取 `SECTIONS[-1]` 或由注册表传入 | 中 |
| D1-6 | TYPE | `devtools/_style_checks/_waivers.py:16` `_SPLIT_SECTION`（`拆分粒度`） | `devtools/_style_checks/_common.py:25` `SECTIONS` 第 2 项 | 同字面同义：豁免表要按分节名匹配，与表项对不上就失配 | D1 | 同上，按名查表 | 中 |
| D1-7 | PATH | `devtools/_style_checks/_s5f_consumers.py:54` 内联 `"devtools/"` | `devtools/_style_checks/_common.py:58` `DEVTOOLS_PREFIX` | 同值同义：判「属工具树、不给公共名转正」；内联字面量绕过已有常量 | D1 | 直接用 `DEVTOOLS_PREFIX` | 高 |

### D2 同用途不同实现（6）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| D2-1 | TYPE | `devtools/_style_checks/_s5c_constants.py:21` `_UPPER_CONST_RE`（`^_?[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$`） | `devtools/_style_checks/_s5b_naming_style.py:22` `_CONSTANT_NAME`（`_*[A-Z][A-Z0-9_]*`） | 同为常量命名识别；一处全名锚定从严，一处宽松取形态；两节各判一半 | D2 | `devtools/_style_checks/_s5c` 作常量命名权威 | 中 |
| D2-2 | OTHER | `devtools/_style_checks/_s6b_protocol_strings.py:120` `_is_logger_call`（配 `:27` `_LOGGER_FUNC`） | `devtools/_style_checks/_s7_text.py:129` `_log_call_lines`（配 `:24` `_GUI_LOG_CALLS`、`:43` `_LOGGER_SUFFIXES`） | 同为日志调用识别：一处判单函数名、一处判名单加属性名与后缀 | D2 | `devtools/_style_checks/_s7`（日志判据集中） | 中低 |
| D2-3 | OTHER | `devtools/_style_checks/_s5f_consumers.py:155` `_outside_consumed_names` | `devtools/_style_checks/_s5f_facade_exports.py:46` `_outside_consumers` | 同为「包外、非工具侧」消费者集合；后者再排祖先包、按目标是否属工具树分向 | D2 | `devtools/_style_checks/_s5f_consumers`（数据层） | 中 |
| D2-4 | OTHER | `devtools/_style_checks/_s5f_consumers.py:167` `_public_exports` | `devtools/_style_checks/_s5f_facade_exports.py:152` `_public_forwarders` | 同为门面公开代发名收集；一处收 `as X` 同名别名加惰性键，一处收同包公开子模块来源 | D2 | `devtools/_style_checks/_s5f_consumers` | 中 |
| D2-5 | OTHER | `devtools/_style_checks/_s5b_naming_style.py:67` `_run_commented` | `devtools/_style_checks/_s8_messages.py:161` `_group_commented` | 同为「段内或紧邻上方有整行注释」判定；后者递归回溯前成员 | D2 | `_common` 共用判据 | 中 |
| D2-6 | PLUGIN | `devtools/_style_checks/_s4_comment.py:28` `check` | `devtools/_style_checks/_s5b_naming_style.py:25` `check_style` | 分节装配骨架同构：`parse_error` 跳过 + 逐段 `extend` + 返回；段数与段名不同 | D2 | 不建议合并，只登记同形 | 低 |

### D3 边界副本（1，只计数不合并）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| D3-1 | PATH | `devtools/check_coding_style.py:17-18` `_HERE`/`_ROOT` | `devtools/gates.py:26-27` `_HERE`/`_ROOT` | 两对表达式与语义全同（`Path(__file__).resolve().parent` 及其 `.parent`），但分属「扫描器包装脚本」与「门禁脚本」两条执行链；合并会让门禁脚本反向依赖扫描器包 | D3 | 维持各自定义 | 高 |

### D4 同字面不同义（6，不算重复）

| 编号 | 类别 | 对象 A | 对象 B | 同字面证据 | 不同义 | 建议 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| D4-1 | TYPE | `devtools/_style_checks/_s5b_naming_style.py:21` `_SCATTER_MIN = 3` | `devtools/_style_checks/_s6b_protocol_strings.py:20` `_STR_MIN_LEN = 3` | 值同为 3 | 裸赋值堆积下限 vs 协议串最短长度 | 各自保留 |
| D4-2 | TYPE | `devtools/_style_checks/_s2_split.py:22` `_TOP_FUNC_MAX = 6` | `devtools/_style_checks/_s7_text.py:37` `_MIN_BUSINESS_LEN = 6` | 值同为 6 | 顶层函数族上限 vs 业务文案最短长度 | 各自保留 |
| D4-3 | TYPE | `devtools/_style_checks/_s8b_callback_param.py:38` `_RECEIVERS` | `devtools/_style_checks/_s9_typing.py:21` `_EXEMPT_PARAMS` | 同为 `frozenset({"self","cls"})` | 回调接收者集合 vs 注解豁免形参集合 | 若要合并须改中性名 |
| D4-4 | PATH | `devtools/_style_checks/_s6c_link_home.py:31` `_SCHEMES` | `devtools/_style_checks/_s11_docs.py:31` `_NON_FILE_PREFIXES` | 重叠 `http://`、`https://` | 协议头判定 vs 不查存在的前缀豁免（后者多 `mailto:`、`#`） | 各自保留 |
| D4-5 | TYPE | `devtools/_style_checks/_s11_docs.py:19` `_SEMIS`（`；` 与 `;`） | `devtools/_style_checks/_s7b_changelog.py:19` `_CN_SEMICOLON`（仅 `；`） | 重叠 `；` | 两种分号同判 vs 只判全角分号 | 各自保留 |
| D4-6 | PATH | `devtools/_style_checks/_common.py:52` `_EXCLUDE_DIRS` 成员 `tests` | `devtools/_style_checks/_s6c_link_home.py:28` `_LINK_HOMES` 成员 `tests` | 同字面 `tests` | 遍历跳过测试目录 vs 链接落点豁免涵盖测试夹具 | 各自保留 |

### 已核验、判为非重复

- `devtools/_style_checks/_s8_messages.py:194` `_snake` 与 `_camel_to_upper`：互逆转换，方向不同。
- `devtools/_style_checks/_s6c_link_home.py:57` `_is_home` 与 `devtools/_style_checks/_s11_docs.py:69` `_link_findings`：一处判「是否地址的家」，一处判「目标文件是否存在」。
- `devtools/_style_checks/_s3_docstring.py:101` `_check_title` 与 `devtools/_style_checks/_s1_skeleton.py:107` `_check_section_titles`：docstring 标题行 vs 文件头区块标题注释，判据与对象不同。
- `devtools/_style_checks/_s1` 与 `devtools/_style_checks/_s3` 的 docstring 取节点：已计入 D1-3，不另立。
- 各分节 `check`/`check_style` 之外的分节入口：入参与形态各异，不构成重复。

## 五、孤儿候选

结论：真孤儿 0 个。逐项核验如下。

| 对象 | 除定义文件外的生产消费者 | 结论 |
| :--- | :--- | :--- |
| `_common.Finding` | 24 点，22 份文件 | 非孤儿 |
| `_common.FileData` | 10 余处仅注解引用；运行期由 `_common._read_file` 构造 | 非孤儿，消费面窄（仅注解） |
| `_common.ImportGraph` | `devtools/check_coding_style.py:46` 实例化；另 4 处注解 | 非孤儿 |
| `_common.SECTIONS` | `devtools/check_coding_style.py` 4 点 | 非孤儿 |
| `_common.load_files` | `devtools/check_coding_style.py:40`、`:44` | 非孤儿 |
| `_common.has_cjk` | 4 份分节、7 点 | 非孤儿 |
| `_common.DEVTOOLS_PREFIX` | `devtools/_style_checks/_s5d_access.py:26` | 非孤儿 |
| `_common.CHANGELOG_NAME` | `devtools/_style_checks/_s11_docs.py:38`、`devtools/_style_checks/_s7b_changelog.py:38` | 非孤儿 |
| `_doc_carriers.iter_md` | `devtools/_style_checks/_common.py:120` | 非孤儿 |
| `_package_alias.module_name` | `devtools/_style_checks/_common.py:141` | 非孤儿 |
| `_package_alias.AliasCache` | 仅 `devtools/_style_checks/_common.py` 注解 1 处 | 非孤儿；观察项：类型别名无运行期使用 |
| `_registry._FILE_CHECKS` | 仅 `run_checks` 使用（同文件），但 `run_checks` 有跨文件消费者 | 非孤儿（经 `run_checks` 传导） |
| `_waivers.Waiver` | `devtools/check_coding_style.py` 注解 1 处；运行期由 `load_waivers` 造 | 非孤儿，消费面窄（仅注解） |
| `_waivers.load_waivers` / `apply_waivers` | `devtools/check_coding_style.py:50` / `:69` | 非孤儿 |
| 16 个分节入口（`devtools/_style_checks/_s1`…`devtools/_style_checks/_s12` 的 `check`/`check_changelog`/`check_style`/`check_constants`/`check_strings`/`check_links`） | 12 个经 `_registry._FILE_CHECKS`，4 个经 `run_checks` 直调；`devtools/_style_checks/_s5b`/`devtools/_style_checks/_s5c`/`devtools/_style_checks/_s5f_facade_exports` 经 `devtools/_style_checks/_s5.check`，`devtools/_style_checks/_s6b`/`devtools/_style_checks/_s6c` 经 `devtools/_style_checks/_s6.check` | 非孤儿 |
| `devtools/_style_checks/_s5f_consumers` 的 5 个对外助手 | `devtools/_style_checks/_s5f_facade_exports.py:39/41/111/214/220` | 非孤儿 |
| `devtools/_style_checks/_s5c.owns_style` / `is_type_constructor` | `devtools/_style_checks/_s5_naming.py:212` / `:206` | 非孤儿 |
| `gate_proc.run` | `devtools/gates.py` 5 点 | 非孤儿 |
| `gate_proc.stream` | `devtools/gates.py:180`（属性调用） | 非孤儿 |
| `gate_proc.FileReceipts` | `devtools/gates.py:178`（属性调用） | 非孤儿 |
| `gates.main` | 仅自身 `if __name__`（`:236`）；`devtools/tests` 引用按方案不计 | 入口链见下，不判孤儿 |
| `check_coding_style.main` | 自身 `if __name__`（`:167-168`）+ `gates._step_style` 子进程（`:165`） | 非孤儿 |

入口链（只由 CLI 去的入口，写明链条，不轻判孤儿）：

1. `devtools/gates.py:236` `if __name__ == "__main__"` → `gates.main`（:209）→ `_run_step`（:195）→ 五个步骤函数。样式步 `_step_style`（:161）以子进程跑 `devtools/check_coding_style.py`（:165）；另四步经 `gate_proc.run`（:124/127/147/154）与 `gate_proc.stream`（:180）执行，写回执 `gate_proc.FileReceipts()`（:178）。
2. `devtools/check_coding_style.py:167-168` `if __name__` → `main`（:126）→ `_run`（:36）→ `load_files` → `ImportGraph` → `run_checks` → `load_waivers`/`apply_waivers` → `_render`。
3. `run_checks`（`devtools/_style_checks/_registry.py:49`）→ `_FILE_CHECKS` 12 项 + 直调 `check_changelog`/`check`（docs）/`check`（naming）/`check`（access）→ 各分节内部 → `_f` → `Finding`。

观察项：`devtools/_style_checks/__init__.py` 的 8 个代发名，唯一消费者是 `devtools/check_coding_style.py`（11 点）。若该脚本改为直连分节模块，门面即成空壳；当前有消费者，不判孤儿。

## 六、本块计数

| 项 | 数 | 说明 |
| :--- | :--- | :--- |
| 文件 / 行 | 31 / 4574 | `devtools/_style_checks` 28 + 顶层脚本 3 |
| 定义 | 332 | class 7、def 223、模块级绑定 102 |
| 调用点 | 81 | 被调块内对象 43；另块外对象 2 点 |
| 重复候选 | 25 | D0 5、D1 7、D2 6、D3 1、D4 6 |
| 孤儿 | 0 | 见第五段 |

定义分类：

| 类别 | 数量 | 主要落点 |
| :--- | :--- | :--- |
| TYPE | 78 | 正则 26、名单与表 32（冰封集合 13）、阈值 14、DTO 5、类型别名 1 |
| PATH | 26 | 目录与文件名、协议头、路径表达式 |
| PLUGIN | 35 | 分节入口 21（注册 16 + 委托 5）、登记表 2、包装脚本 4、门禁 8 |
| OTHER | 151 | 各分节内部判据与 AST 助手 |
| MSG | 24 | `_f` 19、`_f_by` 1、违规描述/报告渲染 4 |
| TOOL | 14 | 装载、中文判定、导入图、命名与豁免工具 |
| TASK | 2 | `gate_proc.run`、`stream` |
| LOG | 1 | `FileReceipts` |
| CFG | 1 | `gates._DOC_ENV` |
| EX/BTN/UI/MIGRATE | 0 | 本块无异常与界面元素 |

调用分类（81 点）：PLUGIN 22、TYPE 28、TOOL 21、TASK 6、PATH 3、LOG 1。

未覆盖项：

1. `devtools/tests/**`（`devtools/tests/test_gates.py`、`devtools/tests/test_style_checker_meta.py`、`devtools/tests/test_connectivity_check.py`、`devtools/tests/test_error_guard.py`、`devtools/tests/test_manager_flow.py` 等）按方案不计消费，内容未逐条核对。
2. `devtools/style_waivers.toml` 条目与 `_waivers` 判据、`devtools/_style_checks/_s2` 单文件体积前缀的对应关系只做静态读，未逐条核对。
3. `devtools/pyproject.toml` 等非 `.py` 配置未审。
4. 扫描器实际运行输出（各分节命中数、豁免命中数）未验证；本报告全为静态记账。
5. 部分私有助手备注只到用途层级（`devtools/_style_checks/_s6._structural_parents`、`devtools/_style_checks/_s8._class_str_values`、`devtools/_style_checks/_s10._from_violation` 等），未逐行核读实现。
6. 工作树洁净度未知（本会话未跑 `git status`）；全部行号为本次现读快照。

