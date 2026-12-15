# 规范扫描器

扫描器在 `devtools/check_coding_style.py`，条文见 [代码规范细则](coding-style-details.md)，人读文案见 [写作规范](writing-style.md)，只报不改，输出供人工核实。

## 跑法

```powershell
# 默认扫 src，按分节输出违规清单
python devtools\check_coding_style.py

# 只扫指定目录或文件
python devtools\check_coding_style.py src\bot

# 只看规则明确可判的硬性违规
python devtools\check_coding_style.py --hard-only

# 只看某一节，可重复
python devtools\check_coding_style.py --section 注释

# 只跑一类归属
python devtools\check_coding_style.py --scope project
```

- 命令行给了路径就只扫那几个，没给即默认扫 `src`。子仓源码由五项闸门按挂载现场点名后一并传入。
- `[H]` 是硬性，须改，`[?]` 是待核，人工判断后再改。
- 待核条数与上一轮比对，只许减不许增，基线取登记完豁免清单后的读数。
- 措辞类静态查不出，按 [写作规范](writing-style.md) 人工查，词表如下。

```bash
grep -nE '不再|此前|原本|沿用|同源|待落地|唯一入|不碰|耗时|敏感' <改动文件>
```

## 判法

- 分节名与检查模块的对应关系以扫描器代码为准，未接入注册表的分节不会执行，新增步骤见 [新增规范扫描分节](development.md#新增规范扫描分节)。
- 检查模块写了未登记的分节名会被过滤，靠扫描器自检查出。豁免清单写了未登记分节才会在排序时报错。
- [1. 骨架](coding-style-details.md#1-骨架)：查首行注释、模块 docstring 存在性、区块标题与主入口位置。首行与区块标题报硬性，缺 docstring 与主入口不在末尾报待核。
- [2. 拆分](coding-style-details.md#2-拆分)：函数体超 80 行报硬性。
- [3. 复用](coding-style-details.md#3-复用)：不做静态判定，交人工按细则复核。
- [4. 分层](coding-style-details.md#4-分层)：不由本扫描器判，交分层检查，命令见 [五项闸门](release-workflow.md#五项闸门提交与发布前跑齐)。
- [5. 命名](coding-style-details.md#5-命名)：按名字样式、跨模块引用与门面关系判，具体匹配以代码为准。
  - 模块级函数与类进检查，常量档跳过 `TypeVar`/`NewType`/`ParamSpec`/`TypeAliasType`。
  - 标识类型集中定义处不判，按设计公开。
  - 协议类体声明的属性注解与方法名禁 `_` 起头，双下划线包边的魔术方法名除外，命中报硬性。
- [6. 注解](coding-style-details.md#6-注解)：查缺注解、裸抑制标记、回调注入位与参数隔断。
  - 协程形参含 `Message` 注解或 `platform_raw` 时进入回调检查，事件与上下文形参的命名、位置、注解违规报硬性。
  - `Middleware.__call__` 一并查。
  - 相邻必填与可选参数同型报待核。
- [7. 注释与 docstring](coding-style-details.md#7-注释与-docstring)：查标题、注释位置与禁用形状。
- [8. 文案](coding-style-details.md#8-文案)：查日志消息、GUI 与插件话术归家、CHANGELOG 格式。异常文案映射表交人工复核。
- [9. 导入](coding-style-details.md#9-导入)：查包内相对、跨包绝对与门面导入，违规一律报硬性，门面导出判据见 [5. 命名](coding-style-details.md#5-命名)。
- [10. 枚举与常量](coding-style-details.md#10-枚举与常量)：查枚举基类、IntEnum 重号与常量分组，地址家按代码清单匹配。
- [11. 按钮](coding-style-details.md#11-按钮)：查按钮样式来源（qss 越界）。构造入口由 test_dialog_buttons 守卫。
- [12. 收尾](coding-style-details.md#12-收尾)：查 md 分号与相对链接，锚点交人工核对。
- [13. 仓形状](coding-style-details.md#13-仓形状)：查插件与适配器包根白名单、抽屉普通命名、子包 `__init__.py` 与 `assets/` 只放数据，仓名单按 `package-dir` 动态发现。

## 分节归属

- 通用代码规范：文件骨架、拆分粒度、Docstring、注释、类型注解、导入、文档写法。
- 混合：命名与门面导出、魔法数字与字符串、枚举。同一节里通用与本项目各占一部分。
- 本项目契约：日志与文案、文案类、回调形参、按钮样式、仓形状。
- `--scope general|mixed|project` 只跑一类，缺省跑全部。

## 待核豁免清单

审过并裁定永久不改的待核登记在 `devtools/style_waivers.toml`，随仓库走，扫到同一条即静音，有豁免时末尾补一行已豁免条数。

- 一条由 `section`、`path`、`reason` 组成，可选 `match` 收口到消息里的关键字。
- 路径可写通配符，一族同形文件共用一条。
- 匹配只看分节、文件与消息子串，不写行号。

### 豁免范围

- 只罩待核。
- 加条目前先问是哪个判据太宽，能收紧判据就别拿豁免兜底。
- 条目不再命中即报硬性失效豁免，本轮没装载的路径与只扫部分分节（含 `--scope`）都不作数。
- 只扫本体时指向子仓的条目不算失效，`--hard-only` 也不改变豁免核算。

## 扫描范围与测试目录豁免

<a id="测试目录豁免"></a>
- 入库 md 恒随装载，不受命令行路径影响，范围是根与挂载发现到的各子仓的 `README.md` 与 `CHANGELOG.md`、`docs/` 与 `assets/` 下的 md，非发布的工作底稿目录除外。
- `CHANGELOG.md` 只进日志与文案，其余 md 只进文档写法，细则只吃对口载体。
- 名为 `tests` 的目录整体跳过，点名扫它也 0 条。本地私有发版目录 `local_tests` 随扫描器目录豁免一并跳过，其余用例放宽项见 [用例放宽的部分](testing.md#用例放宽的部分)。
- 没挂载的子仓没得扫，提交与发布的扫描范围和通过标准见 [五项闸门](release-workflow.md#五项闸门提交与发布前跑齐) 与 [子仓供件](release-workflow.md#子仓供件)。
