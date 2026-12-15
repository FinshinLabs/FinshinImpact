# 现状

> 只写现读进度与下一步；待拍正文进 [`pending.md`](pending.md)，约束与映射进 [`ledger.md`](ledger.md)，施工项进 [`workplan.md`](workplan.md)。

## 1. 当前节点

- **dev10 已定稿并推送，release 草稿待附件**：主仓 HEAD `2c161da8`（`build(release): 1.0.0-alpha.7.dev10 发布定稿`），tag `1.0.0-alpha.7.dev10` 已推远端，`main` 与 `origin/main` 同步，工作树干净。发布包已构建为 `dist/FinshinImpact-1.0.0-alpha.7.dev10.zip`；GitHub release `1.0.0-alpha.7.dev10` 当前是草稿，附件由用户上传，上传完由用户发布。
- **六个子仓已推送并发布**：SDK `0.4.0`、TG `0.4.0`、随包 ai／help／grant `0.1.0` 与 demo `0.1.0` 均与远端同步、工作树干净，tag 与 release 均已发布并带 wheel 附件（发布时间 2026-12-15）。
- **历史整备已收尾**：主仓、SDK、TG 的全史清洗、并笔与 tag 重打已推送远端并核验；推送后备份分支已删，本地仍保留 `refs/backup/*` 旧引用未清。主仓 665 笔、SDK 34 笔、TG 29 笔，六个子仓各 1 笔。
- **随包插件版本管理**：口径见 [`conclusions.md`](conclusions.md) §12。第 1 件「启动种子逻辑统一」已落入 dev10；第 2 件「随包插件进在线目录与版本面板」未开工，留给 dev11。
- **设计档**：本地 `design-docs` 分支已从远端找回并刷新快照（不含 `handover.md` 与 `local/`）；七份活档与工具／工作活账已按 2026-12-16 现读刷新，旧待推交接与状态已归档。
- **待拍重点**：`F-220` 内置 Python 是否抬版、`F-237` AI 复用失效策略、`F-238` AI 配置 `request_path` 零读、`F-224` D 裁逐条裁定；完整见 [`pending.md`](pending.md)。

## 2. 代码盘面

| 仓 | HEAD | tag | 工作树 |
| --- | --- | --- | --- |
| 主仓 | `2c161da8` | `1.0.0-alpha.7.dev10`（已推） | 干净，已同步 |
| SDK | `3bb6474` | `0.4.0`（已推） | 干净，已同步 |
| TG | `4be3bd4` | `0.4.0`（已推） | 干净，已同步 |
| help | `08fcf77` | `0.1.0`（已推） | 干净，已同步 |
| ai | `116fd1e` | `0.1.0`（已推） | 干净，已同步 |
| grant | `6256a41` | `0.1.0`（已推） | 干净，已同步 |
| demo | `27e7462` | `0.1.0`（已推） | 干净，已同步 |

- 六个子仓 release 均已发布，主仓 release 为草稿（用户正在上传附件）；各仓 HEAD、tag 与工作树现读为准。

## 3. 闸门读数

- 最近一次（2026-12-15，全史整备重写、0.1.x 压基线并清理 release/tag 后复跑）：默认五项全绿，ruff 0/0、pyright 0、imports 0、style 硬性 0／待核 2、pytest 核心组 254 绿；shape 组 799 绿、release 组 137 绿为此前读数，本次未重跑。
- 2026-12-16 只刷新设计档与快照，未改代码，未重跑闸门。

## 4. 在跑

- 无施工窗在跑。dev10 临门动作只剩用户上传附件并发布 release；发布后可按 `python packaging\build.py --check` 核版本页读数。

## 5. 下一步

1. 用户上传 `dist/FinshinImpact-1.0.0-alpha.7.dev10.zip` 附件并发布主仓 release；需要时核 `build.py --check` 的在线版本页读数。
2. dev11 按 [`workplan.md`](workplan.md) 排序推进：随包插件版本管理第 2 件 → 插件运行期字段异常定位与自动 setup → 计划 8 发布前普查（含 `F-230`）→ 计划 10 插件 wheel 端到端验收 → 计划 11 全量依赖升级 → 计划 13 发版审查与正式号。
3. 等用户拍板 [`pending.md`](pending.md) 未决项，重点是 `F-220`、`F-237`、`F-238` 与 `F-224` 组。

## 6. 阻塞

- 无施工阻塞；dev10 主仓 release 附件待用户上传并发布，不影响 dev11 排班。
