# 测试

用例分三处：本体在 `devtools/tests/`，各平台适配器随子仓带在 `finshin/adapter/<平台>/tests/`，接口包在 `finshin/sdk/tests/` 单独跑，一份文件对一个主题，命名 `test_<主题>.py`。
条文见 [代码规范](coding-style.md)，静态检查见 [规范扫描器](style-checker.md)，发布前检查顺序见 [发布工作流](release-workflow.md#五项闸门提交与发布前跑齐)。

## 跑法

```powershell
# 跑本体与各平台适配器
python -m pytest

# 只跑一组，逐条列用例名
python -m pytest devtools/tests/test_grant_access.py -v
```

- 项目根一条命令跑完本体、接口包与各平台适配器，单独跑接口包用例用 `python -m pytest finshin/sdk/tests`。
- 收集范围写在 `pytest.ini` 的 `testpaths`，列出 `devtools/tests` 与整棵 `finshin` 挂载根：sdk、各平台适配器、bundled 与 plugin 下的用例都随挂载自动收到，没挂载时少收也不报错。

## 文件规矩

- 首行模块 docstring 用要点列出本文件证明的全部行为。
- 本体用例开头自行把 `src` 挂进 `sys.path`，直接 import 真实模块，不需要装发布物。
- 用例侧共享件不带 `test_` 前缀，pytest 不收它们，只被用例 import。
- 子仓用例按各自包名引用，接口包与引擎库从环境取，导入业务模块前先调 `set_profile` 落身份码。
- 迁移导入范围用例只在宿主放一份，按 `**/src/migration` 通扫已挂载子仓，缺目录跳过，源码遍历剪枝口径统一在 `devtools/scan_paths.toml`。
- 插件与适配器的配置迁移计划由各自子仓用例直接验：AI 子仓验默认值、改名、说明子表与人设搬家，TG 子仓验代理键改名与新键已在时保留新键。宿主用例验引导层的执行时机与失败档位、写回备份与失败拦住库迁移。
- 真库用例每例自开临时库，收尾合并 WAL 再删目录，例与例不共享状态，网络一律打桩，只验编排。

## 加用例的判据

- 改 `src` 行为就配一条回归，写得出一句"这条红了说明什么"才动手。
- 测私有函数可以，别为了好测把内部符号提升进门面。
- 同一分支的多种入参用 `subTest` 铺在一个用例里，别为每档复制断言。
- `test_style_checker_meta.py` 查扫描器自己，每个分节各备一份必违规样本，判据脱节即红，样本只落临时目录，豁免清单留了不再命中的条目也红。

## 用例放宽的部分

- 风格上免这几处，规范扫描器的目录豁免见 [测试目录豁免](style-checker.md#测试目录豁免)，内部实现访问范围见 [对外判据](coding-style.md#对外判据)。
- 类型检查（pyright）在 `pyrightconfig.json` 里管两层：`exclude` 让闸门跳过本目录，编辑器单开用例时另按目录配 `extraPaths` 补 `src` 与 `devtools`，只关 `reportArgumentType` 与 `reportAttributeAccessIssue`，其余照报。
- ruff 在 `ruff.toml` 里对本目录关掉 docstring 一组规则。
