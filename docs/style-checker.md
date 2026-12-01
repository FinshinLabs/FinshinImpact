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
```

- 命令行给了路径就只扫那几个，没给即默认扫 `src`，子仓按挂载现场点名进扫描。
- `[H]` 是硬性，须改，`[?]` 是待核，人工判断后再改。
- 待核条数与上一轮比对，只许减不许增，基线取登记完豁免清单后的读数。
- 措辞类静态查不出，按 [写作规范](writing-style.md) 人工查，词表如下。

```bash
grep -nE '不再|此前|原本|沿用|同源|待落地|唯一入|不碰|耗时|敏感' <改动文件>
```

## 判法

- 分节名与检查模块的对应关系以扫描器代码为准，未接入注册表的分节不会执行，新增步骤见 [新增规范扫描分节](development.md#新增规范扫描分节)。
- 写了未登记的分节名，排序时当场报错。
- [1. 骨架](coding-style-details.md#1-骨架)：查模块顺序、首行 docstring 与主入口位置，命中报硬性。
- [2. 拆分](coding-style-details.md#2-拆分)：按细则阈值报待核或硬性。
- [3. 复用](coding-style-details.md#3-复用)：不做静态判定，交人工按细则复核。
- [4. 分层](coding-style-details.md#4-分层)：不由本扫描器判，交分层检查，命令见 [五项闸门](release-workflow.md#五项闸门提交与发布前跑齐)。
- [5. 命名](coding-style-details.md#5-命名)：按名字样式、消费范围与门面关系判，具体匹配以代码为准。
  - 模块级函数、类与别名赋值都进检查，`TypeVar`/`NewType`/`ParamSpec`/`TypeAliasType` 不判。
  - 标识类型集中定义处不判，按设计公开。
  - 协议类体声明的属性注解与方法名禁 `_` 起头，双下划线包边的魔术方法名除外，命中报硬性。
- [6. 注解](coding-style-details.md#6-注解)：查缺注解、裸抑制标记、回调注入位与参数隔断。
  - 协程形参含 `Message` 注解或 `platform_raw` 时进入回调检查，事件与上下文形参的命名、位置、注解违规报硬性。
  - `Middleware.__call__` 一并查。
  - 相邻必填与可选参数同型报待核。
- [7. 注释与 docstring](coding-style-details.md#7-注释与-docstring)：查标题、注释位置与禁用形状。
- [8. 文案](coding-style-details.md#8-文案)：查文案域、日志消息与异常取文案入口。
- [9. 导入](coding-style-details.md#9-导入)：查包内相对、跨包绝对与门面导入，违规一律报硬性，门面导出判据见 [5. 命名](coding-style-details.md#5-命名)。
- [10. 枚举与常量](coding-style-details.md#10-枚举与常量)：查枚举基类、比较与常量分组，地址家按代码清单匹配。
- [11. 按钮](coding-style-details.md#11-按钮)：查按钮构造入口与样式来源。
- [12. 收尾](coding-style-details.md#12-收尾)：查 md 分号与相对链接，锚点另跑核对。

## 待核豁免清单

审过并裁定永久不改的待核登记在 `devtools/style_waivers.toml`，随仓库走，扫到同一条即静音，末尾补一行已豁免条数。

- 一条由 `section`、`path`、`reason` 组成，可选 `match` 收口到消息里的关键字。
- 路径可写通配符，一族同形文件共用一条。
- 匹配只看分节、文件与消息子串，不写行号。

### 豁免范围

- 只罩待核，单文件行数超限不罩。
- 加条目前先问是哪个判据太宽，能收紧判据就别拿豁免兜底。
- 条目不再命中即报硬性失效豁免，本轮没装载的路径与只扫单个分节都不作数。
- 只扫本体时指向子仓的条目不算失效，`--hard-only` 也不改变豁免核算。

## 扫描范围与测试目录豁免

<a id="测试目录豁免"></a>
- 入库 md 恒随装载，不受命令行路径影响，范围是根与在册子仓的 `README.md`、根与在册子仓的 `CHANGELOG.md`、`docs/` 与 `assets/` 下的 md，`docs/design/` 除外。
- `CHANGELOG.md` 只进日志与文案，其余 md 只进文档写法，细则只吃对口载体。
- 名为 `tests` 的目录整体跳过，点名扫它也 0 条，其余用例放宽项见 [用例放宽的部分](testing.md#用例放宽的部分)。
- 没挂载的子仓没得扫，提交与发布的扫描范围和通过标准见 [五项闸门](release-workflow.md#五项闸门提交与发布前跑齐) 与 [子仓供件](release-workflow.md#子仓供件)。
