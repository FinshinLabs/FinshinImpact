# 注释整改进度台账

**工具读的活文件，别当历史档回收**：外部审计脚本靠这份判「还剩哪些面」，读不到才退回 commit 正文推。
每落完一片勾一行；行数按 slices.py 现跑更新（2026-12-07 用 wc 现算刷新，提交 sha 以 `git log` 现取为准）。下表行数与状态是 2026-12-07 时点读数，后续包名与目录已变动，执行前须按现码重核。

| 面 | 行数 | 状态 | 落的那笔 |
| :--- | :--- | :--- | :--- |
| bundled＋adapters | 9703＋adapters 已出仓 | 已落 | 见 `git log`，重放前 sha 作废 |
| ui | 9368 | 已落 | 同上 |
| bot | 2447 | 已落 | `git log` 里那笔 style 提交 |
| bootstrap＋core＋data＋exceptions＋finshin_sdk | 4512 | 已落 | 子代理片 1，62 处 |
| skin＋system | 5275 | 已落 | 子代理片 2，17 处 |
| utils＋packaging | 6013 | 已落 | 子代理片 3，31 处 |
| services | 3119 | 未单审 | 随片 1 派下时被拆开，没单独过 |
| 11-12 新落的那批（`utils/external_scope.py`、`finshin_sdk/_log.py` 与 `link.py`、`adapters_installed/telegram/_media.py` 与 `_log.py`） | 约 520 | 未审 | 我自己写的，判据要外部过一遍 |
| devtools | 不审 | 豁免 | 扫描器自身已自查合规，测试树按 `style_waivers.toml` 豁免 |
| 发布文档详情段（README＋docs 根 7 份＋CHANGELOG Unreleased＋lessons 12 份） | 约 2350 | 已落 | `3a6bca7`，片 A 48 条落 40、片 B 25 条落 20，台账见 `style-audit-docs-2026-11-15.md` |

- 全部落完后又做过一次措辞重放：未发布段与提交文案里的比喻说法换成直说法，退路 `backup/pre-wording-replay`。
- 11-21 他要求之后跑一次注释全量整改：逐条核对全仓注释的位置与措辞，不只查写法；首条样例 `src/ui/_guide/_conflict.py:61-62`（第二句与所管代码对不上，疑似旧形状残留）。
- 11-12 之后 `adapters_installed/` 出仓成子仓，那一侧的注释整改归子仓自己跑，别记在主仓这张表里。
- 12-04 全仓注释文档审计：P1 435 条，03–06 的需改项已随批一落盘；07 私有设计档 12 组（34 条死链、3 条锚点等）未做，留待维护轮。⚠️ 归 `current-conclusions-2026-12-07` 未做清单「注释与文档」。报告已用完，不随本分支保留。
