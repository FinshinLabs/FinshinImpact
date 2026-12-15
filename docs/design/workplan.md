# 施工计划（dev11）

> 只收已拍、未完成的施工项，按依赖排序；已做／已废不列，待拍正文不在这里展开。
> 每条带 `F` 号；没有单号的组用组名，不另造号。进度与卡点见 [`status.md`](status.md)。
> dev10 已完成内容不在本档列出；活档只保留剩余事项。

## 1. 排序

- dev11 发布前普查排在 0.4.0 发版写窗之后；发版尾部四项排在所有写窗之后。

## 2. 施工项

### 批注整改剩余项（保留）

- tg 0.1.0 的笔若要真强推须用户点头（0.1.0 tag 已在远端，wheel 不含 CHANGELOG，旧轮子不受影响）。
- `devtools/gates.py` 子仓范围入口「再议」。

### 随包插件版本管理（2026-12-15 用户定）

- 启动种子逻辑统一：`packaging/launch/runtime.py` 一条 seed 安装链；SDK 钉死，随包 seed 只作推荐版本，已装兼容版本不压回，安装前核 `finshin-sdk` 区间；同步 seed 用例与 `docs/packaging.md`。
- 随包插件进在线目录与版本面板：目录生成与解析放开 bundled 族并保留短名保留位；面板与安装链对随包开放选版与更新；安装链硬核 SDK 区间；同步文档与用例。第一件收笔后在这支窗续作。

### 插件运行期字段异常定位与自动 setup（2026-12-15 用户定方向）

- SDK 定异常形状与报错：插件用异常定位到某个配置字段，具体异常与字段映射由插件自己定。
- 宿主捕获插件运行期异常后，按 SDK 约定打开 setup 并定位／标记对应字段；覆盖路由、时机、动作、常驻循环等入口。
- 先补 SDK 契约与宿主接线，再同步随包插件示例、文档与用例；接口细节由施工窗先读码后定，不新增无消费者字段。

### 计划 8 dev11 发布前普查

- 依赖：dev11 发布前执行。
- 追加项（2026-12-14 用户定）：耦合度与分模块／分包起名一并普查（`F-230`）。
- 约束台账：[`sweep-ledger.md`](sweep-ledger.md)（本目录活账，逐笔累积，执行完的条目删除）。
- 旧报告里的源码坐标按报告成稿时点记录，执行前须按现码重核；已删除的 `src/data/_migrations` 等路径只作当时证据。
- 分块报告：[`reports/survey/sweep-2026-12-01/`](reports/survey/sweep-2026-12-01/)（`00-统计方案.md`、`01`～`10` 分块报告）。
- 汇总候选表：[`reports/survey/99-汇总.md`](reports/survey/99-汇总.md)。
- 查重底账：[`cleanup-ledger.md`](cleanup-ledger.md)（新增重复候选先查此册）。
- 93 条合并候选对账：[`reports/survey/C-93-merge-candidates.md`](reports/survey/C-93-merge-candidates.md)（逐条判现码是否仍成立）。
- 已定可先落：`F-002` 只读口真只读。
- 其余条目待拍，见 [`pending.md`](pending.md)；按前面项之后排队，前置已满足的部分不重等。

### 计划 10 插件 wheel 端到端验收

- 组名：真机升级、外部 demo 装／启／配／卸、三条失败路径、构建 dry run。
- 方案原档：[`reports/plan/plugin-wheel-plan-2026-12-06.md`](reports/plan/plugin-wheel-plan-2026-12-06.md)（12-05 版已被它取代）。
- demo 未完成先不发：等用户定完功能，并补一份假的迁移示例；名单见 `pending` 的 `F-235`。
- 待拍与点名：`F-035` 及用户当次点名；未点名不排。

### 计划 11 发版前全量依赖升级

- 组名：全量升级、锁文件入仓、跨大版上界单独一轮破。
- 依赖：dev11／正式号切版前；不并入其他写窗。

### 计划 13 发版审查 → dev11 → 正式号

- 组名：节点审查、dev11 预发布、正式号；正式号前撤 `release_feed` 的 `v` 前缀容忍并清运行目录缓存（B5）。
- 材料：一次性清理清单 [`reports/plan/pre-release-sweep-list.md`](reports/plan/pre-release-sweep-list.md)（文件内脚本路径仍是旧数据层，取用时先现读重核）。
- 子仓形状与发布内容：逐仓核挂载点、版本、tag、wheel、CHANGELOG、依赖声明、发布件内容、README/AGENTS；底表见 [`reference/migration-shape-ledger-2026-12-11.md`](reference/migration-shape-ledger-2026-12-11.md)、[`reports/audit/package-audit-2026-12-08/D-裁清单.md`](reports/audit/package-audit-2026-12-08/D-裁清单.md)、[`reports/audit/package-audit-2026-12-08/S12-packaging-plugin-shells.md`](reports/audit/package-audit-2026-12-08/S12-packaging-plugin-shells.md) 与各仓文档。
- 关联号：`F-219` 四仓首发顺序、`F-220` 内置 Python 是否抬版、`F-235` demo 首发内容；未拍前不写死发版顺序与版本。
- 依赖：计划 10、11 与发布链收口。

### 推迟项

- 计划 14 按季依赖区间统一上抬（`F-234`）：已拍甲（2026-12-14 用户定，不再逐项拍）。节点 1／4／7／10 月首周，与计划 11 同季合并；每轮体检各仓声明区间与最新可用版、统一抬下界与必要上界、重锁锁文件、跑闸门与回归，跨大版单独一轮评估；Python 版（`F-220`）随轮评估。区间内补丁小版平时随同步自动生效，到点才动各仓 `pyproject.toml` 与锁文件。

- 计划 9 面板观感调整：已拍推迟到下一版，本批不排。2026-12-14 用户实机看面板后重定：版面先不动，随计划 9 一起调，含搜索档控件位置统一。
- 全仓全量审查流水线（`F-228`）：2026-12-13 用户拍定走四层方案（机器筛 → 分片人工读 → 整合 → 深模型只看候选表），**推到 dev11 发布前普查时再做**，不单开施工窗。届时照此排：先剪枝 `runtime/`、`dist/`、各 `*_cache/`；分片沿用 6000 行一片，全量约 18～20 片；先补 4 条扫描器判据（跨仓分层契约、真孤儿符号、AST 指纹级重复、md 锚点存在性）。材料见 [`reports/survey/2026-12-13-review-pipeline-coverage.md`](reports/survey/2026-12-13-review-pipeline-coverage.md)。

## 3. 未排

- B6 低项、B7 面板观感、B8 清理周期、B9 点名类均只记或推迟，未进本档；B10 对应计划 10～13。
- 迁移声明化口径见 [`conclusions.md`](conclusions.md) 第 8 节；正式号前只余撤 `v` 前缀容忍与清缓存，随计划 13。
