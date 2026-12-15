# 报告分区

> 本目录只放还在用的报告；根目录只放七份活档与三本活账。新报告不再直接落根目录。
> 报告里的源码坐标与行数按成稿时点记录，执行前须按现码重核。

## 1. 根目录边界

- 根目录只留：`README.md`、`status.md`、`pending.md`、`workplan.md`、`ledger.md`、`conclusions.md`、`handover.md` 七份活档，加 `style-audit-progress.md`、`sweep-ledger.md`、`cleanup-ledger.md` 三本工具／工作活账。
- 其余文档按类别落本目录、`reference/` 或临时落 `scratch/`；旧档归档在本机仓外，不进本分支，不写本机路径。

## 2. 四个类别

| 目录 | 放什么 |
| --- | --- |
| `audit/` | 审查结果，含 `package-audit-2026-12-08/`。 |
| `survey/` | 调查、普查、查重表，含 `sweep-2026-12-01/`；普查类归此，不另开 `census/`。 |
| `plan/` | 施工单、方案、待执行计划。 |
| `history/` | 历史提交审查、并笔建议。 |

## 3. 状态行

- 每份报告第一行固定写 `状态：待拍`／`状态：待施工`／`状态：已完成`／`状态：已迁移`／`状态：已作废`，空一行后才是原标题。
- `待拍`、`待施工` 留本目录；`已完成`、`已迁移`、`已作废` 当轮移出本分支。
- 报告状态只是报告自己的生命周期，不替代 `pending.md`／`workplan.md`／`conclusions.md`：`待拍` 的可执行项须在 `pending.md` 或 `ledger.md` 有对应登记；`待施工` 须在 `workplan.md` 有对应项；只是来源证据、没有可执行项的报告不留本分支。

## 4. 命名

- 新报告文件名用 `YYYY-MM-DD-主题.md`；旧报告搬入时保留原名。

## 5. 五类重扫入口

> 账丢了照这里重扫，每类写清扫什么、方法在哪、结果写哪。

- 查重：按 [`sweep-2026-12-01/00-统计方案.md`](survey/sweep-2026-12-01/00-统计方案.md) 的定义与调用口径重扫现码；底账 [`cleanup-ledger.md`](../cleanup-ledger.md)，候选表 [`survey/99-汇总.md`](survey/99-汇总.md) 与 [`survey/C-93-merge-candidates.md`](survey/C-93-merge-candidates.md)。
- 文档清扫：按 [`README.md`](../README.md) 的目录分区、状态行与发布规矩重扫；旧模板已用完，不留链接。
- 历史清扫：按 `docs/release-workflow.md` 的提交文案规则重扫 `git log`；旧清单与已并笔记录已用完，不在本分支保留。
- 旧代码翻新：按 [`workplan.md`](../workplan.md) 计划 8 与 [`ledger.md`](../ledger.md) 的判据重扫，来源报告在 [`audit/package-audit-2026-12-08/`](audit/package-audit-2026-12-08/) 的 S05／S06／S07／S11 与 [`survey/C-93-merge-candidates.md`](survey/C-93-merge-candidates.md)。
- 子仓形状与发布内容：按 `docs/development.md#挂载子仓`、`docs/release-workflow.md#子仓供件`、迁移口径账 [`reference/migration-shape-ledger-2026-12-11.md`](../reference/migration-shape-ledger-2026-12-11.md)、D 裁 [`audit/package-audit-2026-12-08/D-裁清单.md`](audit/package-audit-2026-12-08/D-裁清单.md)、S12 [`audit/package-audit-2026-12-08/S12-packaging-plugin-shells.md`](audit/package-audit-2026-12-08/S12-packaging-plugin-shells.md) 与各子仓 README/AGENTS，逐仓核挂载点、版本、tag、wheel、CHANGELOG、依赖声明、发布件内容。
