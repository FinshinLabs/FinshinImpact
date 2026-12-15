# 测试

本体用例放在 `devtools/tests/`，子仓用例放在各仓的 `tests/`。一份文件对应一个主题，命名为 `test_<主题>.py`，核心组长驻用例加 `test_core_` 前缀。
条文见 [代码规范](coding-style.md)，静态检查见 [规范扫描器](style-checker.md)，发布前检查顺序见 [发布工作流](release-workflow.md#五项闸门提交与发布前跑齐)。

## 分组

测试组别由 `devtools/test_groups.toml` 单一清单定义，`devtools/gates.py` 的目标发现、`--list`、`--group` 与交互数字菜单都读同一份。

| 组名 | 面板标签 | 收什么 | 什么时候跑 |
| --- | --- | --- | --- |
| `core` | 核心功能 | 长期稳定的对外行为与核心流程 | 默认闸门，每次提交前跑 |
| `shape` | 形状回归 | 实现镜像、夹具堆叠、细分支与架构守卫 | 不随默认闸门常绿，按需点名跑 |
| `release` | 本地发版 | 打包、装库、升级、GUI 与端到端重型用例 | 发版前或点名时跑 |

- 清单按 `order` 顺序首次认领文件，同一文件只归一组。`paths` 只写目录或通配，不逐个列文件名。`core` 组收 `test_core_*.py`，其余 `test_*.py` 自动归 `shape`。
- `release` 组的文件落在主仓 `devtools/local_tests/`，该目录被版本库忽略，不进默认闸门，换机后按需重建。
- 核心组只收能说清「这条红了说明什么」的长期契约与主流程，约 250 条。内部形状与实现细节放 `shape`，形状变了先改形状组而非拖慢默认闸门。

## 跑法

```powershell
# 默认闸门：五步齐跑，pytest 只跑 core 组
.venv\Scripts\python.exe devtools\gates.py

# 列出各组文件数与条数
.venv\Scripts\python.exe devtools\gates.py --list

# 数字菜单选一组只跑 pytest
.venv\Scripts\python.exe devtools\gates.py --menu

# 指定组跑，可配合 --only 只跑 pytest
.venv\Scripts\python.exe devtools\gates.py --only pytest --group shape
.venv\Scripts\python.exe devtools\gates.py --only pytest --group release

# 全量跑本体与已挂载子仓的所有跟踪用例
.venv\Scripts\python.exe -m pytest

# 只跑一个文件，逐条列用例名
.venv\Scripts\python.exe -m pytest devtools/tests/test_core_public_pieces.py -v
```

`pytest.ini` 的 `testpaths` 包含 `devtools/tests` 和整个 `finshin` 挂载目录。接口包、适配器、随包插件和外部插件的测例都随挂载收集。只测某个子仓时，在命令末尾指定该仓的 `tests/` 路径。修改子仓源码后先按 [挂载子仓](development.md#挂载子仓) 重装。`devtools/local_tests/` 不在 `testpaths` 里，只由 `release` 组或直接点名路径收集。

## 文件规矩

- 首行模块 docstring 用要点列出本文件证明的全部行为。
- 本体用例开头自行把 `src` 挂进 `sys.path`，直接 import 真实模块，不需要装发布物。
- 用例侧共享件不带 `test_` 前缀，pytest 不收它们，只被用例 import。
- 子仓用例按各自包名引用，接口包与引擎库从环境取，导入业务模块前先调 `set_profile` 落身份码。
- 迁移导入范围用例只在宿主放一份，按 `**/src/migration` 通扫已挂载子仓，缺目录跳过，源码遍历剪枝口径统一在 `devtools/scan_paths.toml`。
- 插件与适配器的配置迁移计划由各自子仓用例直接验：AI 子仓验默认值、改名、说明子表与人设搬家，TG 子仓验代理键改名与新键已在时保留新键。宿主用例验引导层的执行时机与失败档位、写回备份与失败拦住库迁移。
- 真库用例每例自开临时库，收尾合并 WAL 再删目录，例与例不共享状态，网络一律打桩，只验编排。

## 加用例的判据

- 改 `src` 行为就配一条回归，写得出一句"这条红了说明什么"才动手。新增长期契约用例时文件名用 `test_core_` 前缀，自动进 `core` 组。
- 测私有函数可以，别为了好测把内部符号提升进门面。
- 同一分支的多种入参用 `subTest` 铺在一个用例里，别为每档复制断言。
- `test_style_checker_meta.py` 查扫描器自己，每个分节各备一份必违规样本，判据脱节即红，样本只落临时目录，豁免清单留了不再命中的条目也红。

## 用例放宽的部分

- 风格上免这几处，规范扫描器的目录豁免见 [测试目录豁免](style-checker.md#测试目录豁免)，内部实现访问范围见 [对外判据](coding-style.md#对外判据)。
- 类型检查（pyright）在 `pyrightconfig.json` 里管两层：`exclude` 让闸门跳过本目录，编辑器单开用例时另按目录配 `extraPaths` 补 `src` 与 `devtools`，只关 `reportArgumentType` 与 `reportAttributeAccessIssue`，其余照报。
- ruff 在 `ruff.toml` 里对本目录关掉 docstring 一组规则。
