# 现状

> 只写现读进度与下一步；待拍正文进 [`pending.md`](pending.md)，约束与映射进 [`ledger.md`](ledger.md)，施工项进 [`workplan.md`](workplan.md)。

## 1. 当前节点

- **dev10 已定稿，未 push**：主仓 HEAD `73055962`（`build(release): 1.0.0-alpha.7.dev10 发布定稿`）；SDK HEAD `7392057`（0.4.0）；TG HEAD `ae9b07c`（0.4.0）；三个 bundled 各一笔初版并打本地 `0.1.0` tag（help `4899720`、ai `a18bbe5`、grant `2d03d00`）。主仓、SDK、TG 未打 0.4.0／dev10 tag，均未 push。
- **设计档已按维护规则整理**：根目录只留七份活档与三本工具／工作活账；`reports/`、`reference/` 收在用材料，`scratch/` 仅 README；`cleanup-ledger` 只留现行查重判据与待拍指针；普查口径为 dev11 发布前执行；`handover.md` 留本机不推；本机私有口径不入公开档与发布分支；主仓设计分支 `design-docs` 将推送快照。
- **发布文档收尾在途**：主仓 README、tg／sdk README、`docs/` 根发布文档与 `docs/lessons/` 旧口径核对修正。
- **随包插件版本管理**：口径见 [`conclusions.md`](conclusions.md) §12；第 1 件「启动种子逻辑统一」已交回并修正，未提交；第 2 件「随包插件进在线目录与版本面板」等第 1 件收笔后同窗续作。
- **插件运行期字段异常定位与自动 setup** 已定方向并排进 `workplan`；待拍重点见下条。
- **待拍重点**：`F-219` 四仓首发顺序、`F-220` 内置 Python、`F-235` demo 首发内容、`F-236` 测试分层与 gates 菜单、`F-237` AI 复用失效策略、`F-238` AI 配置 `request_path` 零读；demo 暂不发布（`F-235`）。

## 2. 代码盘面

| 仓 | HEAD | tag | 工作树 |
| --- | --- | --- | --- |
| 主仓 | `73055962` | dev10 未打 | 有未提交改动（用户手改文件＋种子修正） |
| SDK | `7392057` | 0.4.0 未打 | README 在途 |
| TG | `ae9b07c` | 0.4.0 未打 | README 与测试在途 |
| help | `4899720` | `0.1.0`（本地） | 测试在途 |
| ai | `a18bbe5` | `0.1.0`（本地） | 测试在途 |
| grant | `2d03d00` | `0.1.0`（本地） | 干净 |
| demo | `417d0bc` | 无 | 干净 |

- 主仓 26 笔、SDK 16 笔、TG 14 笔未推历史已并笔；三仓备份分支已删。
- 旧壳 12 只已移出仓树，`finshin/plugin/` 只剩 `demo`。

## 3. 闸门读数

- 最近一次全量（2026-12-15，设计档整理后）：pyright 0、imports 0、pytest 1473 绿；ruff FAIL format 1／check 2、style FAIL 硬性 35／待核 2，红项均在用户手改或保留的测试与 `README.md`、`docs/lessons/` 内，本轮未动。
- 上次 dev10 定稿后全量：五项全绿（ruff 0/0、pyright 0、imports 0、style 硬性 0／待核 2、pytest 1493）。

## 4. 在跑

- 施工窗：随包插件版本管理第 1 件「启动种子逻辑统一」已交回并修正，未提交；第 2 件未开工。

## 5. 下一步

1. 等用户拍板 [`pending.md`](pending.md) 中未决项，重点是 `F-219` 四仓首发顺序、`F-220` 内置 Python、`F-235` demo 首发内容、`F-236` 测试分层与 gates 菜单、`F-237` AI 复用失效策略、`F-238` AI 配置 `request_path` 零读。
2. dev11 按 [`workplan.md`](workplan.md) 排序推进：插件运行期字段异常定位与自动 setup；dev11 发布前按计划 8 普查 → 计划 10 插件 wheel 端到端验收 → 计划 11 全量依赖升级 → 计划 13 发版审查。
3. 设计档发主仓分支：按 [`README.md`](README.md) §8 与 §6.4 体检后生成快照并推 `design-docs` 分支（不含 `handover.md` 与 `local/`）；后续建分支、提交、push 均须用户当次授权。
4. 发版日流程（push、打 tag、release、构建实测）按用户当次授权执行；`tg 0.1.0` 真强推须用户点头。

## 6. 阻塞

- demo 首发等用户定功能并补假迁移示例（`F-235`），不挡其他事项。
- 其余未拍项不挡计划 8；当前无施工阻塞。
