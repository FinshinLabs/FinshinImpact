状态：待施工

# 04 · `src/bundled` + `src/bot` 分块调查

只读调查窗 04。口径、类别与 D 档全依 `docs/design/sweep-2026-12-01-分块调查/00-统计方案.md`（下称方案）。本报告只记台账与候选，不动生产码。行号均为本次现读。

## 1. 范围与基数

| 项 | 值 |
| :--- | :--- |
| 扫描范围 | `src/bundled`、`src/bot` 全部 `.py`（含各自 `declaration.py`；两处插件目录内无 `src/` 子目录） |
| 文件数 | 56（`src/bundled` 29，`src/bot` 27；方案基线 56，一致） |
| 行数 | 5682（方案基线约 5.7k，一致） |
| 有定义的文件 | 49（其余 7 个是纯转发 `__init__.py`，按方案不计定义） |
| 定义账条目 | 311（含文案成员 28 行；不含消息成员的纯顶层计数为 283） |
| 调用点 | 193（跨文件，按方案口径） |
| 被调对象 | 82 |
| 重复候选 | 23（D0 1、D1 4、D2 6、D3 8、D4 4） |
| 孤儿候选 | 201（严格口径 = R1 自用 189 + R2/R3 豁免 8 + R4 运行期交出 4） |

未覆盖项：

- 只做静态引用扫描。运行期才成立的消费（`Moment.*` 订阅回调、`task_queue` 取走的任务动作、`partial` 注入的循环）不入户，只在孤儿例外里点明。
- 跨层 UI 信号（bot → `src/ui`）不算调用点：`src/ui` 对象归 03 块记账，本块只在重复候选里给证据。
- 测试码、`devtools/tests`、`finshin/plugin` 外部插件仓不在范围；`src/bundled` 与 `src/bot` 的 `__pycache__` 已排除。

## 2. 定义账

口径：每只顶层 `class`/`def`/`async def` 一行；模块级可复用绑定一行；纯转发别名按方案记调用而不记定义（`src/bundled/__init__.py`、`src/bundled/_shared/__init__.py`、`src/bundled/ai/core/__init__.py`、`src/bundled/ai/services/__init__.py`、`src/bot/__init__.py`、`src/bot/_adapter_host/__init__.py`、`src/bot/_managers/__init__.py` 无行）。枚举行内写成员数；文案类一行、每个成员各一行；「跨文件点」为该对象在别的文件里的使用点计数（`-` 表示无跨文件消费者）。

### `src/bundled/_shared/messages.py`（8 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| MSG | `BotMessage`:8 | class | 公开 | 13 | - |
| MSG | `CMD_NOT_FOUND`:16 | msg | 公开 | 成员 | - |
| MSG | `CMD_FORMAT_ERROR`:17 | msg | 公开 | 成员 | - |
| MSG | `CMD_USAGE_FLAGS`:18 | msg | 公开 | 成员 | - |
| MSG | `CMD_USAGE_ARGS`:19 | msg | 公开 | 成员 | - |
| MSG | `CMD_USAGE_HINT`:20 | msg | 公开 | 成员 | - |
| MSG | `CMD_FLAG_HELP_DESC`:21 | msg | 公开 | 成员 | - |
| MSG | `CMD_NO_PERMISSION`:22 | msg | 公开 | 成员 | - |

### `src/bundled/ai/__init__.py`（2 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `_start`:41 | def | 私有 | - | - |
| PLUGIN | `AIPlugin`:46 | class | 公开 | - | 基类 BasePlugin |

### `src/bundled/ai/_commands.py`（7 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `_get_file_path`:24 | def | 私有 | - | - |
| PLUGIN | `_history_impl`:28 | def | 私有 | - | - |
| PLUGIN | `_show_history`:53 | const | 私有 | - | - |
| PLUGIN | `_clear_impl`:58 | def | 私有 | - | - |
| PLUGIN | `_clear_history`:68 | const | 私有 | - | - |
| PLUGIN | `_bound`:73 | def | 私有 | - | - |
| PLUGIN | `get_routes`:78 | def | 公开 | - | - |

### `src/bundled/ai/_config.py`（26 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TYPE | `T`:25 | const | 公开 | - | - |
| CFG | `SOURCE`:28 | const | 公开 | 1 | - |
| TYPE | `_HOUR_SECONDS`:30 | const | 私有 | - | - |
| TYPE | `_DAY_SECONDS`:31 | const | 私有 | - | - |
| TYPE | `_K_TOKENS`:32 | const | 私有 | - | - |
| TYPE | `_CUSTOM`:33 | const | 私有 | - | - |
| CFG | `PluginSections`:36 | enum | 公开 | 1 | 成员3; 基类 StrEnum |
| CFG | `PluginKeys`:44 | enum | 公开 | 22 | 成员10; 基类 StrEnum |
| CFG | `URL_ITEM`:60 | const | 公开 | 1 | - |
| CFG | `KEY_ITEM`:61 | const | 公开 | 1 | - |
| CFG | `MODEL_ITEM`:62 | const | 公开 | 2 | - |
| CFG | `_CONTEXT_ITEM`:63 | const | 私有 | - | - |
| CFG | `_CONTEXT_CUSTOM_ITEM`:64 | const | 私有 | - | - |
| CFG | `_TRIGGERS_ITEM`:65 | const | 私有 | - | - |
| CFG | `_LOST_LINES_ITEM`:66 | const | 私有 | - | - |
| CFG | `PERSONA_ITEM`:67 | const | 公开 | 1 | - |
| CFG | `RECORD_KEEP_ITEM`:68 | const | 公开 | 1 | - |
| CFG | `CHECK_INTERVAL_ITEM`:69 | const | 公开 | 1 | - |
| CFG | `_API_SECTION`:71 | const | 私有 | - | - |
| CFG | `_CHAT_SECTION`:125 | const | 私有 | - | - |
| CFG | `_DATA_SECTION`:159 | const | 私有 | - | - |
| TOOL | `_probe_plan`:185 | def | 私有 | - | - |
| TOOL | `_local_probe`:192 | def | 私有 | - | - |
| TOOL | `_local_plan`:197 | def | 私有 | - | - |
| CFG | `CONFIG_SOURCE`:217 | const | 公开 | 1 | - |
| CFG | `AIConfig`:233 | class | 公开 | 30 | - |

### `src/bundled/ai/_markdown.py`（9 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TOOL | `_FENCE_RE`:10 | const | 私有 | - | - |
| TOOL | `_IMAGE_RE`:13 | const | 私有 | - | - |
| TOOL | `_LINK_RE`:14 | const | 私有 | - | - |
| TOOL | `_HEADING_RE`:17 | const | 私有 | - | - |
| TOOL | `_CODE_RE`:20 | const | 私有 | - | - |
| TOOL | `_EMPH_RE`:23 | const | 私有 | - | - |
| TOOL | `_ITALIC_RE`:26 | const | 私有 | - | - |
| TOOL | `_PAIR_PATTERNS`:30 | const | 私有 | - | 带注解 |
| TOOL | `strip_model_marks`:40 | def | 公开 | 2 | - |

### `src/bundled/ai/_messages.py`（7 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| MSG | `ChatMessage`:4 | class | 公开 | 7 | - |
| MSG | `AI_UNAVAILABLE`:11 | msg | 公开 | 成员 | - |
| MSG | `AI_CONTEXT_OVERFLOW`:14 | msg | 公开 | 成员 | - |
| MSG | `CHAT_PRIVATE_DENIED`:17 | msg | 公开 | 成员 | - |
| MSG | `HISTORY_EMPTY`:20 | msg | 公开 | 成员 | - |
| MSG | `HISTORY_CAPTION`:23 | msg | 公开 | 成员 | - |
| MSG | `HISTORY_MEMORY_CLEARED`:26 | msg | 公开 | 成员 | - |

### `src/bundled/ai/_probe.py`（25 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| MSG | `_ROW_ID`:40 | const | 私有 | - | - |
| MSG | `_ROW_TITLE`:41 | const | 私有 | - | - |
| TYPE | `_BUDGET`:44 | const | 私有 | - | - |
| MSG | `_FORMAT_ERROR`:47 | const | 私有 | - | - |
| TYPE | `_KEY_CODES`:50 | const | 私有 | - | - |
| TYPE | `_MISSING_CODE`:51 | const | 私有 | - | - |
| TYPE | `_LIMIT_CODES`:52 | const | 私有 | - | - |
| MSG | `_MODEL_NOTE`:55 | const | 私有 | - | - |
| MSG | `_UNKNOWN_FIELD`:58 | const | 私有 | - | - |
| MSG | `_UNKNOWN_NOTE`:59 | const | 私有 | - | - |
| MSG | `_TIMEOUT_NOTE`:62 | const | 私有 | - | - |
| MSG | `_CONNECT_NOTE`:63 | const | 私有 | - | - |
| TYPE | `_ITEMS`:66 | const | 私有 | - | - |
| TOOL | `_item`:73 | def | 私有 | - | - |
| TOOL | `_text`:78 | def | 私有 | - | - |
| TOOL | `_raw`:85 | def | 私有 | - | - |
| TOOL | `_body_text`:90 | def | 私有 | - | - |
| TOOL | `_field_failure`:98 | def | 私有 | - | - |
| TOOL | `_unknown_failure`:105 | def | 私有 | - | - |
| TOOL | `_judge`:119 | def | 私有 | - | - |
| TOOL | `_exclude_address_key`:132 | def | 私有 | - | - |
| TOOL | `_classify_http`:171 | def | 私有 | - | - |
| TOOL | `_run`:189 | def | 私有 | - | - |
| TOOL | `_finish`:228 | def | 私有 | - | - |
| TOOL | `build_probe`:247 | def | 公开 | 1 | - |

### `src/bundled/ai/_triggers.py`（5 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `_denied_private`:18 | def | 私有 | - | - |
| PLUGIN | `_triggers_chat`:35 | def | 私有 | - | - |
| PLUGIN | `_deny_private`:68 | def | 私有 | - | - |
| PLUGIN | `_process_ai_chat`:74 | def | 私有 | - | - |
| PLUGIN | `get_routes`:79 | def | 公开 | - | - |

### `src/bundled/ai/_utils.py`（30 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TYPE | `_MAX_CONTEXT_MESSAGES`:23 | const | 私有 | - | - |
| TYPE | `_ROUND_ROWS`:26 | const | 私有 | - | - |
| TYPE | `_Rows`:29 | const | 私有 | - | - |
| TYPE | `_Turns`:32 | const | 私有 | - | - |
| TYPE | `_CN_TOKENS_PER_CHAR`:35 | const | 私有 | - | - |
| TYPE | `_OTHER_TOKENS_PER_CHAR`:36 | const | 私有 | - | - |
| TYPE | `_HAN_LOW`:39 | const | 私有 | - | - |
| TYPE | `_HAN_HIGH`:40 | const | 私有 | - | - |
| TOOL | `_URL_RUN`:43 | const | 私有 | - | - |
| TOOL | `build_message`:46 | def | 公开 | 2 | - |
| TOOL | `make_session_key`:54 | def | 公开 | 5 | - |
| TOOL | `open_window`:62 | def | 公开 | 1 | - |
| TOOL | `matches_prompt`:74 | def | 公开 | 1 | - |
| TOOL | `_cut_oldest`:83 | def | 私有 | - | - |
| TYPE | `_TurnOverhead`:95 | class | 私有 | - | - |
| TOOL | `_turn_overhead`:115 | const | 私有 | - | - |
| TOOL | `_estimate_tokens`:118 | def | 私有 | - | - |
| TOOL | `_estimate_turns`:128 | def | 私有 | - | - |
| TOOL | `learn_turn_overhead`:136 | def | 公开 | 1 | - |
| TOOL | `_estimate_window`:144 | def | 私有 | - | - |
| TOOL | `fit_history`:158 | def | 公开 | 1 | - |
| TOOL | `_content_tokens`:175 | def | 私有 | - | - |
| TOOL | `build_turns`:180 | def | 公开 | 1 | - |
| TOOL | `_render_turn`:199 | def | 私有 | - | - |
| TOOL | `_strip_links`:210 | def | 私有 | - | - |
| TOOL | `make_rows`:215 | def | 公开 | 1 | - |
| TOOL | `compose_user_text`:233 | def | 公开 | 2 | - |
| TOOL | `_compose_body`:242 | def | 私有 | - | - |
| TOOL | `_body_text`:250 | def | 私有 | - | - |
| TOOL | `_quote_block`:262 | def | 私有 | - | - |

### `src/bundled/ai/core/_client.py`（11 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| CFG | `_REASONING_REJECT`:20 | const | 私有 | - | - |
| CFG | `_REASONING_FIELD`:21 | const | 私有 | - | - |
| PATH | `_CACHE_FILE`:25 | const | 私有 | - | 带注解 |
| PATH | `_CACHE_KEY`:26 | const | 私有 | - | - |
| TOOL | `_rejected_pairs`:29 | const | 私有 | - | 带注解 |
| TOOL | `bind_cache`:32 | def | 公开 | 1 | - |
| TOOL | `_load_rejected`:39 | def | 私有 | - | - |
| TOOL | `_rejected`:57 | def | 私有 | - | - |
| TOOL | `_remember_rejected`:65 | def | 私有 | - | - |
| TOOL | `StreamUsage`:87 | class | 公开 | 2 | - |
| TOOL | `AIClient`:93 | class | 公开 | 4 | - |

### `src/bundled/ai/core/_session.py`（6 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TYPE | `_TABLES`:18 | const | 私有 | - | 带注解 |
| TOOL | `SessionTable`:40 | class | 公开 | 1 | - |
| TOOL | `_session_tables`:185 | const | 私有 | - | 带注解 |
| TOOL | `get_session_table`:188 | def | 公开 | 1 | - |
| TOOL | `close_session_db`:212 | def | 公开 | 1 | - |
| TOOL | `_split_session_key`:222 | def | 私有 | - | - |

### `src/bundled/ai/core/_store.py`（15 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TOOL | `_write_locks`:22 | const | 私有 | - | 带注解 |
| PATH | `_PENDING_MARK`:25 | const | 私有 | - | - |
| TOOL | `_table`:28 | def | 私有 | - | - |
| TOOL | `_read_session`:33 | def | 私有 | - | - |
| TOOL | `save_session`:41 | def | 公开 | 1 | - |
| TOOL | `clear_session`:55 | def | 公开 | 1 | - |
| TASK | `_purge_history`:65 | def | 私有 | - | - |
| TASK | `purge_on_persona_changed`:76 | def | 公开 | 1 | - |
| TASK | `purge_pending`:84 | def | 公开 | 1 | - |
| TASK | `_pending_mark`:95 | def | 私有 | - | - |
| TASK | `_set_pending_mark`:100 | def | 私有 | - | - |
| TASK | `_purge_records`:116 | def | 私有 | - | - |
| TASK | `purge_stale`:131 | def | 公开 | 2 | - |
| TASK | `purge_sessions`:150 | def | 公开 | 1 | - |
| TASK | `purge_idle_sessions`:163 | def | 公开 | 1 | - |

### `src/bundled/ai/declaration.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `DECLARATION`:6 | const | 公开 | - | - |

### `src/bundled/ai/services/_ai_chat.py`（4 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TASK | `_TASK_KIND`:18 | const | 私有 | - | - |
| TASK | `handle_ai_chat`:21 | def | 公开 | 1 | - |
| TASK | `_run_chat_task`:40 | def | 私有 | - | - |
| TASK | `chat_task_handler`:57 | def | 公开 | 1 | - |

### `src/bundled/ai/services/_cleanup.py`（6 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TASK | `_wakeup`:26 | const | 私有 | - | - |
| TASK | `_sleep_or_wake`:29 | def | 私有 | - | - |
| TASK | `wake_cleanup`:39 | def | 公开 | 1 | - |
| TASK | `_purge_records`:44 | def | 私有 | - | - |
| TASK | `_release_inflight`:67 | def | 私有 | - | - |
| TASK | `cleanup_loop`:72 | def | 公开 | 1 | - |

### `src/bundled/ai/services/_receipt.py`（11 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TASK | `_CANDIDATE_COUNT`:21 | const | 私有 | - | - |
| MSG | `_COMPOSE_PROMPT`:24 | const | 私有 | - | - |
| MSG | `_COMPOSE_ASK`:36 | const | 私有 | - | - |
| TASK | `_LIST_MARK_RE`:39 | const | 私有 | - | - |
| TASK | `_QUOTE_CHARS`:41 | const | 私有 | - | - |
| TASK | `_LINE_CHAR_LIMIT`:44 | const | 私有 | - | - |
| TASK | `report_lost_tasks`:47 | def | 公开 | 1 | - |
| TASK | `_one_per_container`:89 | def | 私有 | - | - |
| TASK | `_compose_line`:97 | def | 私有 | - | - |
| TASK | `_compose_candidates`:111 | def | 私有 | - | - |
| TASK | `_split_candidates`:129 | def | 私有 | - | - |

### `src/bundled/ai/services/_worker.py`（4 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TASK | `_save_conversation_record`:34 | def | 私有 | - | - |
| TASK | `_handle_ai_message`:56 | def | 私有 | - | - |
| TASK | `_collect_reply`:76 | def | 私有 | - | - |
| TASK | `worker_loop`:104 | def | 公开 | 1 | - |

### `src/bundled/grant/__init__.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `GrantPlugin`:18 | class | 公开 | - | 基类 BasePlugin |

### `src/bundled/grant/_commands.py`（7 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TYPE | `GrantStep`:31 | enum | 公开 | 1 | 成员2; 基类 StrEnum |
| PLUGIN | `_is_id`:38 | def | 私有 | - | - |
| PLUGIN | `_apply`:46 | def | 私有 | - | - |
| PLUGIN | `_run_command`:71 | def | 私有 | - | - |
| PLUGIN | `run_step`:81 | def | 公开 | 1 | - |
| PLUGIN | `_show_admins`:97 | def | 私有 | - | - |
| PLUGIN | `build_routes`:122 | def | 公开 | 1 | - |

### `src/bundled/grant/_messages.py`（16 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| MSG | `GrantMessage`:4 | class | 公开 | 15 | - |
| MSG | `GRANT_USAGE`:11 | msg | 公开 | 成员 | - |
| MSG | `UNGRANT_USAGE`:14 | msg | 公开 | 成员 | - |
| MSG | `GRANT_ASK_TARGET`:17 | msg | 公开 | 成员 | - |
| MSG | `UNGRANT_ASK_TARGET`:20 | msg | 公开 | 成员 | - |
| MSG | `GRANT_BAD_TARGET`:23 | msg | 公开 | 成员 | - |
| MSG | `GRANT_RETRY_TARGET`:26 | msg | 公开 | 成员 | - |
| MSG | `GRANT_CANCELED`:29 | msg | 公开 | 成员 | - |
| MSG | `GRANT_ADDED`:32 | msg | 公开 | 成员 | - |
| MSG | `GRANT_EXISTS`:35 | msg | 公开 | 成员 | - |
| MSG | `UNGRANT_REMOVED`:38 | msg | 公开 | 成员 | - |
| MSG | `UNGRANT_MISSING`:41 | msg | 公开 | 成员 | - |
| MSG | `ADMIN_COUNT`:44 | msg | 公开 | 成员 | - |
| MSG | `ADMIN_LIST`:47 | msg | 公开 | 成员 | - |
| MSG | `ADMIN_EMPTY`:50 | msg | 公开 | 成员 | - |
| MSG | `ADMIN_READ_FAILED`:53 | msg | 公开 | 成员 | - |

### `src/bundled/grant/declaration.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `DECLARATION`:6 | const | 公开 | - | - |

### `src/bundled/help/__init__.py`（2 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `_prewarm_menu`:22 | def | 私有 | - | - |
| PLUGIN | `HelpPlugin`:28 | class | 公开 | - | 基类 BasePlugin |

### `src/bundled/help/_commands.py`（11 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `_HELP_MENU`:35 | const | 私有 | - | - |
| PLUGIN | `_bind`:38 | def | 私有 | - | - |
| PLUGIN | `_is_stray`:54 | def | 私有 | - | - |
| PLUGIN | `_is_illegal_command`:63 | def | 私有 | - | - |
| PLUGIN | `_is_single_help`:78 | def | 私有 | - | - |
| PLUGIN | `_is_menu_request`:90 | def | 私有 | - | - |
| PLUGIN | `_reject_text`:99 | def | 私有 | - | - |
| PLUGIN | `_reject_command`:112 | def | 私有 | - | - |
| PLUGIN | `_show_single_help`:132 | def | 私有 | - | - |
| PLUGIN | `_show_menu`:137 | def | 私有 | - | - |
| PLUGIN | `ROUTES`:157 | const | 公开 | 1 | - |

### `src/bundled/help/_render.py`（2 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| UI | `HelpRenderConfig`:11 | class | 公开 | 1 | - |
| UI | `draw_menu`:25 | def | 公开 | 1 | - |

### `src/bundled/help/_services.py`（24 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| UI | `_MenuRow`:18 | const | 私有 | - | - |
| UI | `_MenuEntry`:21 | const | 私有 | - | - |
| UI | `_MENU_GAP`:24 | const | 私有 | - | 带注解 |
| TOOL | `_RENDER_LOCK`:26 | const | 私有 | - | - |
| UI | `_HELP`:27 | const | 私有 | - | - |
| MSG | `_MENU_HEAD`:31 | const | 私有 | - | 带注解 |
| MSG | `_MENU_TAIL`:39 | const | 私有 | - | 带注解 |
| MSG | `_ROLE_NOTE`:42 | const | 私有 | - | 带注解 |
| PLUGIN | `_flag_label`:48 | def | 私有 | - | - |
| UI | `_build_menu_data`:57 | def | 私有 | - | - |
| UI | `_build_help_menu`:82 | def | 私有 | - | - |
| TYPE | `help_list`:109 | const | 公开 | 4 | 元组解包 |
| TYPE | `command_specs`:109 | const | 公开 | 1 | 元组解包 |
| TYPE | `_display_order`:109 | const | 私有 | - | 元组解包 |
| UI | `_menu_digest`:112 | def | 私有 | - | - |
| UI | `_layout_stamp`:123 | def | 私有 | - | - |
| UI | `_cache_hit`:136 | def | 私有 | - | - |
| PLUGIN | `resolve_single_help`:150 | def | 公开 | 1 | - |
| PLUGIN | `resolve_usage_hint`:165 | def | 公开 | 1 | - |
| PLUGIN | `_usage_lines`:177 | def | 私有 | - | - |
| UI | `prewarm`:196 | def | 公开 | 1 | - |
| UI | `generate_image`:214 | def | 公开 | 1 | - |
| UI | `_render_menu`:226 | def | 私有 | - | - |
| UI | `_menu_cells`:237 | def | 私有 | - | - |

### `src/bundled/help/declaration.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `DECLARATION`:6 | const | 公开 | - | - |

### `src/bot/_access_host.py`（5 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TOOL | `_grant_repo`:12 | const | 私有 | - | 带注解 |
| TOOL | `_repo`:15 | def | 私有 | - | - |
| TOOL | `_LazyGrantRepository`:27 | class | 私有 | - | - |
| TOOL | `_owner_id`:53 | def | 私有 | - | - |
| PLUGIN | `bind_plugin_access`:58 | def | 公开 | 1 | - |

### `src/bot/_adapter_host/_assembly.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TOOL | `assemble_platform`:16 | def | 公开 | 1 | - |

### `src/bot/_adapter_host/_parts.py`（3 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| LOG | `_logger`:23 | const | 私有 | - | - |
| TOOL | `parts_for`:26 | def | 公开 | 4 | - |
| TOOL | `_sdk_in_range`:50 | def | 私有 | - | - |

### `src/bot/_catalog_host.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `bind_plugin_catalog`:7 | def | 公开 | 1 | - |

### `src/bot/_describe_host.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `bind_plugin_describe`:7 | def | 公开 | 1 | - |

### `src/bot/_main.py`（2 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| OTHER | `_LOOP_JOIN_TIMEOUT`:52 | const | 私有 | - | - |
| OTHER | `Main`:55 | class | 公开 | 1 | - |

### `src/bot/_managers/_apply.py`（3 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| OTHER | `get_token_func`:41 | def | 公开 | 1 | - |
| OTHER | `_is_token_fatal`:46 | def | 私有 | - | - |
| OTHER | `ConfigApplier`:60 | class | 公开 | 1 | - |

### `src/bot/_managers/_base.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| OTHER | `BaseManager`:12 | class | 公开 | 3 | 基类 ABC |

### `src/bot/_managers/_config_sources.py`（5 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| LOG | `_logger`:22 | const | 私有 | - | - |
| CFG | `config_sources`:25 | def | 公开 | 2 | - |
| CFG | `_adapter_source`:34 | def | 私有 | - | - |
| CFG | `_enabled_plugin_declarations`:46 | def | 私有 | - | - |
| CFG | `_plugin_sources`:67 | def | 私有 | - | - |

### `src/bot/_managers/_file_apply.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| CFG | `FileApplier`:19 | class | 公开 | 1 | - |

### `src/bot/_managers/_initialization.py`（5 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TYPE | `_FileUpdate`:31 | class | 私有 | - | - |
| TYPE | `_FileTemplateReview`:41 | class | 私有 | - | - |
| TYPE | `FileContentReview`:50 | class | 公开 | 1 | - |
| TYPE | `_FileReview`:62 | const | 私有 | - | - |
| OTHER | `InitializationManager`:65 | class | 公开 | 1 | 基类 BaseManager |

### `src/bot/_managers/_manager.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| OTHER | `BotManager`:28 | class | 公开 | 1 | - |

### `src/bot/_managers/_pending_flow.py`（3 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TYPE | `_PendingState`:14 | const | 私有 | 2 | - |
| TYPE | `_DispatchConfigApplied`:15 | const | 私有 | - | - |
| CFG | `PendingStampFlow`:18 | class | 公开 | 2 | - |

### `src/bot/_managers/_service.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| OTHER | `ServiceManager`:39 | class | 公开 | 1 | 基类 BaseManager |

### `src/bot/_managers/_session_carry.py`（15 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| MIGRATE | `_SESSION_TABLE`:12 | const | 私有 | - | - |
| MIGRATE | `_MESSAGE_TABLE`:13 | const | 私有 | - | - |
| MIGRATE | `_MESSAGE_INDEX`:14 | const | 私有 | - | - |
| TYPE | `_OBJECTS`:17 | const | 私有 | - | - |
| MIGRATE | `_MESSAGE_COLUMNS`:19 | const | 私有 | - | - |
| TYPE | `_MESSAGE_FIELDS`:28 | const | 私有 | - | - |
| MIGRATE | `_MESSAGE_PARAMS`:29 | const | 私有 | - | - |
| MIGRATE | `carry_sessions`:32 | def | 公开 | 1 | - |
| MIGRATE | `_counts`:58 | def | 私有 | - | - |
| MIGRATE | `_has_object`:71 | def | 私有 | - | - |
| MIGRATE | `_has_marker`:79 | def | 私有 | - | - |
| MIGRATE | `_mark_done`:86 | def | 私有 | - | - |
| MIGRATE | `_prepare_target`:92 | def | 私有 | - | - |
| MIGRATE | `_copy_rows`:108 | def | 私有 | - | - |
| MIGRATE | `_covers`:135 | def | 私有 | - | - |

### `src/bot/_managers/_settings.py`（2 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| OTHER | `_label_of`:49 | def | 私有 | - | - |
| OTHER | `SettingsManager`:58 | class | 公开 | 1 | 基类 BaseManager |

### `src/bot/_managers/_signal.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| OTHER | `SignalHandler`:20 | class | 公开 | 1 | - |

### `src/bot/_network_host.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `bind_plugin_network`:7 | def | 公开 | 1 | - |

### `src/bot/_paths_host.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `bind_plugin_paths`:8 | def | 公开 | 1 | - |

### `src/bot/_plugin_hosts.py`（1 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| PLUGIN | `bind_plugin_hosts`:11 | def | 公开 | 2 | - |

### `src/bot/_service.py`（6 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| OTHER | `_LOOP_READY_TIMEOUT`:23 | const | 私有 | - | - |
| OTHER | `_POLL_RETRY_DELAY`:24 | const | 私有 | - | - |
| OTHER | `_BACKGROUND_STOP_TIMEOUT`:25 | const | 私有 | - | - |
| OTHER | `_IDLE_WAIT_TIMEOUT`:26 | const | 私有 | - | - |
| LOG | `_logger`:28 | const | 私有 | - | - |
| TASK | `AdapterRuntime`:31 | class | 公开 | 2 | - |

### `src/bot/_task_queue_host.py`（2 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TOOL | `_HostTaskQueue`:10 | class | 私有 | - | - |
| PLUGIN | `bind_plugin_task_queue`:37 | def | 公开 | 1 | - |

### `src/bot/error_guard.py`（7 条）

| 类别 | 对象:行 | 类型 | 公开度 | 跨文件点 | 备注 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| TYPE | `P`:18 | const | 公开 | - | - |
| TYPE | `T`:19 | const | 公开 | - | - |
| EX | `_setup_errors`:22 | def | 私有 | - | - |
| EX | `_route`:35 | def | 私有 | - | - |
| EX | `_route_unexpected`:63 | def | 私有 | - | - |
| EX | `_handle`:76 | def | 私有 | - | - |
| EX | `error_guard`:87 | def | 公开 | 4 | - |

## 3. 调用账

口径：使用点指本文件用了另一份本地文件定义的对象。标准库、第三方、`import` 行、类型注解、同文件私有助手不算。与定义字段一一对应：下表每行一个使用点，按类别、被调对象排序。

| 类别 | 被调对象 | 定义 | 使用点 | 形态 |
| :--- | :--- | :--- | :--- | :--- |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/__init__.py:41` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/__init__.py:50` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/__init__.py:55` | 实例化 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/_commands.py:29` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/_commands.py:59` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/_commands.py:73` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/_commands.py:78` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/_triggers.py:35` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/_triggers.py:79` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_client.py:155` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:28` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:33` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:42` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:55` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:65` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:76` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:84` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:131` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:150` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/core/_store.py:163` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_ai_chat.py:40` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_ai_chat.py:57` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_cleanup.py:39` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_cleanup.py:72` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_receipt.py:47` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_receipt.py:97` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_receipt.py:111` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_worker.py:57` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_worker.py:77` | 引用 |
| CFG | `AIConfig` | `src/bundled/ai/_config.py:233` | `src/bundled/ai/services/_worker.py:104` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:67` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:68` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:69` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:73` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:78` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:98` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:112` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:113` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:114` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:145` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:149` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:153` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:155` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:168` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:178` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:182` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:207` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:210` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:213` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:253` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:254` | 引用 |
| CFG | `PluginKeys` | `src/bundled/ai/_config.py:44` | `src/bundled/ai/_probe.py:255` | 引用 |
| CFG | `config_sources` | `src/bot/_managers/_config_sources.py:25` | `src/bot/_managers/_manager.py:37` | 引用 |
| CFG | `config_sources` | `src/bot/_managers/_config_sources.py:25` | `src/bot/_managers/_settings.py:77` | 调用 |
| CFG | `PendingStampFlow` | `src/bot/_managers/_pending_flow.py:18` | `src/bot/_managers/_apply.py:63` | 引用 |
| CFG | `PendingStampFlow` | `src/bot/_managers/_pending_flow.py:18` | `src/bot/_managers/_manager.py:45` | 实例化 |
| CFG | `MODEL_ITEM` | `src/bundled/ai/_config.py:62` | `src/bundled/ai/__init__.py:79` | 引用 |
| CFG | `MODEL_ITEM` | `src/bundled/ai/_config.py:62` | `src/bundled/ai/_probe.py:69` | 引用 |
| CFG | `FileApplier` | `src/bot/_managers/_file_apply.py:19` | `src/bot/_managers/_manager.py:48` | 实例化 |
| CFG | `SOURCE` | `src/bundled/ai/_config.py:28` | `src/bundled/ai/_probe.py:75` | 引用 |
| CFG | `PluginSections` | `src/bundled/ai/_config.py:36` | `src/bundled/ai/_probe.py:80` | 引用 |
| CFG | `URL_ITEM` | `src/bundled/ai/_config.py:60` | `src/bundled/ai/_probe.py:67` | 引用 |
| CFG | `KEY_ITEM` | `src/bundled/ai/_config.py:61` | `src/bundled/ai/_probe.py:68` | 引用 |
| CFG | `PERSONA_ITEM` | `src/bundled/ai/_config.py:67` | `src/bundled/ai/__init__.py:74` | 引用 |
| CFG | `RECORD_KEEP_ITEM` | `src/bundled/ai/_config.py:68` | `src/bundled/ai/__init__.py:79` | 引用 |
| CFG | `CHECK_INTERVAL_ITEM` | `src/bundled/ai/_config.py:69` | `src/bundled/ai/__init__.py:79` | 引用 |
| CFG | `CONFIG_SOURCE` | `src/bundled/ai/_config.py:217` | `src/bundled/ai/__init__.py:66` | 引用 |
| EX | `error_guard` | `src/bot/error_guard.py:87` | `src/bot/_access_host.py:52` | 调用 |
| EX | `error_guard` | `src/bot/error_guard.py:87` | `src/bot/_managers/_apply.py:70` | 调用 |
| EX | `error_guard` | `src/bot/error_guard.py:87` | `src/bot/_managers/_apply.py:135` | 调用 |
| EX | `error_guard` | `src/bot/error_guard.py:87` | `src/bot/_managers/_manager.py:56` | 调用 |
| MIGRATE | `carry_sessions` | `src/bot/_managers/_session_carry.py:32` | `src/bot/_managers/_initialization.py:152` | 调用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/__init__.py:23` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:57` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:57` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:61` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:61` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:65` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:91` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:106` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:110` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:113` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:116` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:136` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:137` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:150` | 引用 |
| MSG | `GrantMessage` | `src/bundled/grant/_messages.py:4` | `src/bundled/grant/_commands.py:151` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/ai/_commands.py:53` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/ai/_commands.py:68` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/grant/_commands.py:96` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/grant/_commands.py:127` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/grant/_commands.py:141` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/help/_commands.py:108` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/help/_commands.py:109` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/help/_services.py:158` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/help/_services.py:173` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/help/_services.py:174` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/help/_services.py:186` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/help/_services.py:191` | 引用 |
| MSG | `BotMessage` | `src/bundled/_shared/messages.py:8` | `src/bundled/help/_services.py:192` | 引用 |
| MSG | `ChatMessage` | `src/bundled/ai/_messages.py:4` | `src/bundled/ai/_commands.py:40` | 引用 |
| MSG | `ChatMessage` | `src/bundled/ai/_messages.py:4` | `src/bundled/ai/_commands.py:46` | 引用 |
| MSG | `ChatMessage` | `src/bundled/ai/_messages.py:4` | `src/bundled/ai/_commands.py:65` | 引用 |
| MSG | `ChatMessage` | `src/bundled/ai/_messages.py:4` | `src/bundled/ai/_triggers.py:71` | 引用 |
| MSG | `ChatMessage` | `src/bundled/ai/_messages.py:4` | `src/bundled/ai/services/_worker.py:130` | 引用 |
| MSG | `ChatMessage` | `src/bundled/ai/_messages.py:4` | `src/bundled/ai/services/_worker.py:139` | 引用 |
| MSG | `ChatMessage` | `src/bundled/ai/_messages.py:4` | `src/bundled/ai/services/_worker.py:164` | 引用 |
| OTHER | `BaseManager` | `src/bot/_managers/_base.py:12` | `src/bot/_managers/_initialization.py:65` | 引用 |
| OTHER | `BaseManager` | `src/bot/_managers/_base.py:12` | `src/bot/_managers/_service.py:39` | 引用 |
| OTHER | `BaseManager` | `src/bot/_managers/_base.py:12` | `src/bot/_managers/_settings.py:58` | 引用 |
| OTHER | `Main` | `src/bot/_main.py:55` | `src/bootstrap/_slot.py:288` | 实例化 |
| OTHER | `get_token_func` | `src/bot/_managers/_apply.py:41` | `src/bot/_managers/_manager.py:53` | 引用 |
| OTHER | `ConfigApplier` | `src/bot/_managers/_apply.py:60` | `src/bot/_managers/_manager.py:51` | 实例化 |
| OTHER | `InitializationManager` | `src/bot/_managers/_initialization.py:65` | `src/bot/_managers/_manager.py:37` | 实例化 |
| OTHER | `BotManager` | `src/bot/_managers/_manager.py:28` | `src/bot/_main.py:73` | 实例化 |
| OTHER | `ServiceManager` | `src/bot/_managers/_service.py:39` | `src/bot/_managers/_manager.py:52` | 实例化 |
| OTHER | `SettingsManager` | `src/bot/_managers/_settings.py:58` | `src/bot/_managers/_manager.py:53` | 实例化 |
| OTHER | `SignalHandler` | `src/bot/_managers/_signal.py:20` | `src/bot/_managers/_manager.py:54` | 实例化 |
| PLUGIN | `bind_plugin_hosts` | `src/bot/_plugin_hosts.py:11` | `src/bot/_adapter_host/_assembly.py:22` | 调用 |
| PLUGIN | `bind_plugin_hosts` | `src/bot/_plugin_hosts.py:11` | `src/bot/_main.py:98` | 调用 |
| PLUGIN | `bind_plugin_access` | `src/bot/_access_host.py:58` | `src/bot/_plugin_hosts.py:16` | 调用 |
| PLUGIN | `bind_plugin_catalog` | `src/bot/_catalog_host.py:7` | `src/bot/_plugin_hosts.py:18` | 调用 |
| PLUGIN | `bind_plugin_describe` | `src/bot/_describe_host.py:7` | `src/bot/_plugin_hosts.py:21` | 调用 |
| PLUGIN | `bind_plugin_network` | `src/bot/_network_host.py:7` | `src/bot/_plugin_hosts.py:19` | 调用 |
| PLUGIN | `bind_plugin_paths` | `src/bot/_paths_host.py:8` | `src/bot/_plugin_hosts.py:17` | 调用 |
| PLUGIN | `bind_plugin_task_queue` | `src/bot/_task_queue_host.py:37` | `src/bot/_plugin_hosts.py:20` | 调用 |
| PLUGIN | `run_step` | `src/bundled/grant/_commands.py:81` | `src/bundled/grant/__init__.py:23` | 引用 |
| PLUGIN | `build_routes` | `src/bundled/grant/_commands.py:122` | `src/bundled/grant/__init__.py:30` | 调用 |
| PLUGIN | `ROUTES` | `src/bundled/help/_commands.py:157` | `src/bundled/help/__init__.py:35` | 引用 |
| PLUGIN | `resolve_single_help` | `src/bundled/help/_services.py:150` | `src/bundled/help/_commands.py:134` | 调用 |
| PLUGIN | `resolve_usage_hint` | `src/bundled/help/_services.py:165` | `src/bundled/help/_commands.py:106` | 调用 |
| TASK | `AdapterRuntime` | `src/bot/_service.py:31` | `src/bot/_managers/_service.py:50` | 引用 |
| TASK | `AdapterRuntime` | `src/bot/_service.py:31` | `src/bot/_managers/_service.py:86` | 实例化 |
| TASK | `purge_stale` | `src/bundled/ai/core/_store.py:131` | `src/bundled/ai/_commands.py:36` | 调用 |
| TASK | `purge_stale` | `src/bundled/ai/core/_store.py:131` | `src/bundled/ai/services/_worker.py:121` | 调用 |
| TASK | `purge_on_persona_changed` | `src/bundled/ai/core/_store.py:76` | `src/bundled/ai/__init__.py:75` | 引用 |
| TASK | `purge_pending` | `src/bundled/ai/core/_store.py:84` | `src/bundled/ai/services/_cleanup.py:79` | 调用 |
| TASK | `purge_sessions` | `src/bundled/ai/core/_store.py:150` | `src/bundled/ai/services/_cleanup.py:83` | 调用 |
| TASK | `purge_idle_sessions` | `src/bundled/ai/core/_store.py:163` | `src/bundled/ai/services/_cleanup.py:86` | 调用 |
| TASK | `handle_ai_chat` | `src/bundled/ai/services/_ai_chat.py:21` | `src/bundled/ai/_triggers.py:76` | 调用 |
| TASK | `chat_task_handler` | `src/bundled/ai/services/_ai_chat.py:57` | `src/bundled/ai/__init__.py:69` | 调用 |
| TASK | `wake_cleanup` | `src/bundled/ai/services/_cleanup.py:39` | `src/bundled/ai/__init__.py:80` | 引用 |
| TASK | `cleanup_loop` | `src/bundled/ai/services/_cleanup.py:72` | `src/bundled/ai/__init__.py:68` | 引用 |
| TASK | `report_lost_tasks` | `src/bundled/ai/services/_receipt.py:47` | `src/bundled/ai/__init__.py:43` | 调用 |
| TASK | `worker_loop` | `src/bundled/ai/services/_worker.py:104` | `src/bundled/ai/services/_ai_chat.py:47` | 调用 |
| TOOL | `make_session_key` | `src/bundled/ai/_utils.py:54` | `src/bundled/ai/_commands.py:35` | 调用 |
| TOOL | `make_session_key` | `src/bundled/ai/_utils.py:54` | `src/bundled/ai/_commands.py:62` | 调用 |
| TOOL | `make_session_key` | `src/bundled/ai/_utils.py:54` | `src/bundled/ai/services/_ai_chat.py:23` | 调用 |
| TOOL | `make_session_key` | `src/bundled/ai/_utils.py:54` | `src/bundled/ai/services/_ai_chat.py:45` | 调用 |
| TOOL | `make_session_key` | `src/bundled/ai/_utils.py:54` | `src/bundled/ai/services/_worker.py:115` | 调用 |
| TOOL | `parts_for` | `src/bot/_adapter_host/_parts.py:26` | `src/bot/_adapter_host/_assembly.py:20` | 调用 |
| TOOL | `parts_for` | `src/bot/_adapter_host/_parts.py:26` | `src/bot/_main.py:83` | 调用 |
| TOOL | `parts_for` | `src/bot/_adapter_host/_parts.py:26` | `src/bot/_managers/_apply.py:51` | 调用 |
| TOOL | `parts_for` | `src/bot/_adapter_host/_parts.py:26` | `src/bot/_managers/_config_sources.py:36` | 调用 |
| TOOL | `AIClient` | `src/bundled/ai/core/_client.py:93` | `src/bundled/ai/_probe.py:140` | 引用 |
| TOOL | `AIClient` | `src/bundled/ai/core/_client.py:93` | `src/bundled/ai/_probe.py:197` | 引用 |
| TOOL | `AIClient` | `src/bundled/ai/core/_client.py:93` | `src/bundled/ai/services/_receipt.py:122` | 引用 |
| TOOL | `AIClient` | `src/bundled/ai/core/_client.py:93` | `src/bundled/ai/services/_worker.py:66` | 引用 |
| TOOL | `strip_model_marks` | `src/bundled/ai/_markdown.py:40` | `src/bundled/ai/services/_receipt.py:126` | 调用 |
| TOOL | `strip_model_marks` | `src/bundled/ai/_markdown.py:40` | `src/bundled/ai/services/_worker.py:143` | 调用 |
| TOOL | `build_message` | `src/bundled/ai/_utils.py:46` | `src/bundled/ai/services/_receipt.py:117` | 调用 |
| TOOL | `build_message` | `src/bundled/ai/_utils.py:46` | `src/bundled/ai/services/_receipt.py:118` | 调用 |
| TOOL | `compose_user_text` | `src/bundled/ai/_utils.py:233` | `src/bundled/ai/services/_worker.py:45` | 调用 |
| TOOL | `compose_user_text` | `src/bundled/ai/_utils.py:233` | `src/bundled/ai/services/_worker.py:124` | 调用 |
| TOOL | `StreamUsage` | `src/bundled/ai/core/_client.py:87` | `src/bundled/ai/services/_worker.py:57` | 引用 |
| TOOL | `StreamUsage` | `src/bundled/ai/core/_client.py:87` | `src/bundled/ai/services/_worker.py:86` | 实例化 |
| TOOL | `assemble_platform` | `src/bot/_adapter_host/_assembly.py:16` | `src/bot/_managers/_service.py:126` | 调用 |
| TOOL | `build_probe` | `src/bundled/ai/_probe.py:247` | `src/bundled/ai/_config.py:189` | 调用 |
| TOOL | `open_window` | `src/bundled/ai/_utils.py:62` | `src/bundled/ai/services/_worker.py:123` | 调用 |
| TOOL | `matches_prompt` | `src/bundled/ai/_utils.py:74` | `src/bundled/ai/core/_store.py:138` | 调用 |
| TOOL | `learn_turn_overhead` | `src/bundled/ai/_utils.py:136` | `src/bundled/ai/services/_worker.py:95` | 调用 |
| TOOL | `fit_history` | `src/bundled/ai/_utils.py:158` | `src/bundled/ai/services/_worker.py:128` | 调用 |
| TOOL | `build_turns` | `src/bundled/ai/_utils.py:180` | `src/bundled/ai/services/_worker.py:134` | 调用 |
| TOOL | `make_rows` | `src/bundled/ai/_utils.py:215` | `src/bundled/ai/services/_worker.py:149` | 调用 |
| TOOL | `bind_cache` | `src/bundled/ai/core/_client.py:32` | `src/bundled/ai/__init__.py:58` | 调用 |
| TOOL | `SessionTable` | `src/bundled/ai/core/_session.py:40` | `src/bundled/ai/core/_store.py:28` | 引用 |
| TOOL | `get_session_table` | `src/bundled/ai/core/_session.py:188` | `src/bundled/ai/core/_store.py:30` | 调用 |
| TOOL | `close_session_db` | `src/bundled/ai/core/_session.py:212` | `src/bundled/ai/services/_cleanup.py:94` | 调用 |
| TOOL | `save_session` | `src/bundled/ai/core/_store.py:41` | `src/bundled/ai/services/_worker.py:148` | 调用 |
| TOOL | `clear_session` | `src/bundled/ai/core/_store.py:55` | `src/bundled/ai/_commands.py:63` | 调用 |
| TYPE | `help_list` | `src/bundled/help/_services.py:109` | `src/bundled/help/_commands.py:70` | 引用 |
| TYPE | `help_list` | `src/bundled/help/_services.py:109` | `src/bundled/help/_commands.py:85` | 引用 |
| TYPE | `help_list` | `src/bundled/help/_services.py:109` | `src/bundled/help/_commands.py:105` | 引用 |
| TYPE | `help_list` | `src/bundled/help/_services.py:109` | `src/bundled/help/_commands.py:119` | 引用 |
| TYPE | `_PendingState` | `src/bot/_managers/_pending_flow.py:14` | `src/bot/_managers/_apply.py:199` | 引用 |
| TYPE | `_PendingState` | `src/bot/_managers/_pending_flow.py:14` | `src/bot/_managers/_apply.py:200` | 引用 |
| TYPE | `FileContentReview` | `src/bot/_managers/_initialization.py:50` | `src/bot/_managers/_manager.py:75` | 引用 |
| TYPE | `GrantStep` | `src/bundled/grant/_commands.py:31` | `src/bundled/grant/__init__.py:22` | 引用 |
| TYPE | `command_specs` | `src/bundled/help/_services.py:109` | `src/bundled/help/_commands.py:44` | 引用 |
| UI | `HelpRenderConfig` | `src/bundled/help/_render.py:11` | `src/bundled/help/_services.py:27` | 实例化 |
| UI | `draw_menu` | `src/bundled/help/_render.py:25` | `src/bundled/help/_services.py:232` | 调用 |
| UI | `prewarm` | `src/bundled/help/_services.py:196` | `src/bundled/help/__init__.py:25` | 引用 |
| UI | `generate_image` | `src/bundled/help/_services.py:214` | `src/bundled/help/_commands.py:145` | 引用 |

十项对象榜：`AIConfig` 30、`PluginKeys` 22、`GrantMessage` 15、`BotMessage` 13、`ChatMessage` 7、`make_session_key` 5、`AIClient` 4、`error_guard` 4、`parts_for` 4、`help_list` 4。跨块消费仅 1 点：`src/bootstrap/_slot.py:288` 实例化 `Main`。

## 4. 重复候选

### 4.1 D0 确定重复（1 条）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C1 | TYPE | `_FileTemplateReview` `src/bot/_managers/_initialization.py:41` | `_TemplateReview` `src/ui/_windows/_file_reviews.py:20` | 两侧都是 `@dataclass(frozen=True)`，字段逐个相同且同序：`source: str`、`item: ConfigRef`、`root: Path 或 None`；只差类名与 docstring。界面侧 `src/ui/_windows/_file_reviews.py:59` 用同样三个值再建一只，说明 DTO 在两侧各留一份 | D0 | `src/ui/_windows/_file_reviews.py`（改公开名后 bot 引 ui；bot 已在用 `ui.gui_bridge`，方向合法） | 高 |

### 4.2 D1 近似重复（4 条）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C2 | TYPE | `FileContentReview` `src/bot/_managers/_initialization.py:50` | `_ContentReview` `src/ui/_windows/_file_reviews.py:27` | 字段集完全相同（`source`/`item`/`root`/`old`/`new`/`old_label`/`new_label`），只有顺序与类名不同：bot 侧 `source,item,root` 在前，ui 侧在后；两侧同一 `@dataclass(frozen=True)` | D1 | 同 C1，并到 ui 侧 | 高 |
| C3 | TYPE | `_PendingState` `src/bot/_managers/_pending_flow.py:14` | `src/utils/config/__init__.py:101-103` 的返回注解、`src/utils/config/_pending.py:19` 的 `action: Literal["restart", "dispatch"]` | 同一二元组形状写三遍：`tuple[Literal["restart","dispatch"], tuple[ConfigRef, ...]]`；`restart`/`dispatch` 两个字面量另在 `src/bot/_managers/_apply.py:87`、`_pending_flow.py:34,66,71` 直写比较 | D1 | `src/utils/config`（导出 `PendingAction` 与 `PendingState` 别名，bot 侧改引） | 高 |
| C4 | MSG | `"权限授权"` `src/bundled/grant/__init__.py:29`（`SourceDeclaration(title=…)`） | `"权限授权"` `src/bundled/grant/declaration.py:7`（`PluginDeclaration(title=…)`） | 同一插件标题在门面与声明文件各写一遍，同值同义；两处都是用户可见串 | D1 | `src/bundled/grant/declaration.py` 的 `DECLARATION.title`（门面改引用） | 高 |
| C5 | CFG | `"hook_async"`/`"thread"` 字面量 `src/bot/_service.py:138,157,158` | `_LifecycleType` `src/utils/lifecycle.py:13`（注册表键 `:19-21`） | 同一类型判别串在 bot 侧直写三处，utils 侧有 `Literal` 别名与注册表键；bot 已 import utils，属同层可合 | D1 | `src/utils/lifecycle.py`（导出具名常量或 `StrEnum`，bot 改引） | 高 |

### 4.3 D2 同用途不同实现（6 条）

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C6 | TASK | `_purge_records` `src/bundled/ai/core/_store.py:116` | `_purge_records` `src/bundled/ai/services/_cleanup.py:44` | 同名同职责：都 `record_dir.glob("*.md")` + `unlink(missing_ok=True)` + `OSError` 记日志；差异是 store 全删并交 `bool`，cleanup 按 `st_mtime` 删并回收 `SessionKey`。同插件同层，可抽一个带 `deadline` 的实现 | D2 | `src/bundled/ai/core/_store.py`（出 `sweep_records(record_dir, deadline=None)`） | 中 |
| C7 | PLUGIN | `get_routes(config)` `src/bundled/ai/_commands.py:78`、`src/bundled/ai/_triggers.py:79` | `build_routes(declaration, flow)` `src/bundled/grant/_commands.py:122`、`ROUTES` `src/bundled/help/_commands.py:157` | 同职责「插件交出命令表」，四只出口三种形状：带 config 的工厂两只、带 flow 的工厂一只、模块级常量一只。注入物不同，形状难以归一 | D2 | 不设宿主（SDK `PluginContract.routes` 已定对外形状，内部构造按依赖自由） | 中 |
| C8 | PLUGIN | `src/bundled/ai/declaration.py:6` | `src/bundled/grant/declaration.py:6`、`src/bundled/help/declaration.py:6` | 三份同骨架：前三行 import 一致（`CommandHelp, PluginDeclaration, SectionHelp` + `CommandRole`），随后一只 `DECLARATION = PluginDeclaration(title, summary, assets=(), help=(SectionHelp(...)))`。内容必须分文件，只有骨架同形 | D2 | 保持各自一份 | 中 |
| C9 | PLUGIN | `contract()` 覆写 `src/bundled/ai/__init__.py:60`、`src/bundled/grant/__init__.py:26`、`src/bundled/help/__init__.py:31` | 基类 `finshin/sdk/src/contracts/_plugin.py:124`（`PluginContract contract()`，docstring「插件能力与配置来源声明」） | 三处覆写同签名、docstring 与基类逐字相同；返回值各不同，属覆写惯例 | D2 | SDK 基类（已存在；三处不必再抄 docstring） | 中 |
| C10 | PLUGIN | `bind_plugin_access` `src/bot/_access_host.py:58`、`bind_plugin_paths` `src/bot/_paths_host.py:8`、`bind_plugin_catalog` `src/bot/_catalog_host.py:7`、`bind_plugin_network` `src/bot/_network_host.py:7`、`bind_plugin_task_queue` `src/bot/_task_queue_host.py:37`、`bind_plugin_describe` `src/bot/_describe_host.py:7` | 汇总点 `bind_plugin_hosts` `src/bot/_plugin_hosts.py:11`（`:16-21` 依次调用六只） | 六只同形注入器：无参、单行 `bind_*(适配实例/闭包)`、docstring「把 X 交给接口包」；差异只在注入物 | D2 | 不设宿主（每个绑定面由 SDK 各自定义；拆文件是本品读法） | 中 |
| C23 | MSG | 命令字在路由表里 `src/bundled/ai/_commands.py:81,82`（`CommandMatch("history"/"clear")`）、`src/bundled/grant/_commands.py:163,164,165`（`CommandMatch("grant"/"ungrant"/"admin")`）、`src/bundled/help/_commands.py:35`（`_HELP_MENU="help"`） | 同一批命令字在声明文件里再写一遍 `src/bundled/ai/declaration.py:16,21`、`src/bundled/grant/declaration.py:15,21,27`、`src/bundled/help/declaration.py:14`（`cmd=…`） | 三条命令六个命令字，路由与帮助声明各写一遍；两边必须一致却无编译期约束（改漏一处即命令不在帮助里）。跨插件同形：三个插件都是「路由字面量 + 声明字面量」双份 | D2 | 各插件 `declaration.py`（路由改从 `CommandHelp.cmd` 取字，或 SDK 出单源命令表） | 中 |

### 4.4 D3 边界副本（8 条，只记数、不计入可合并）

判 D3 的依据：`src/utils/external_scope.py:19-34` 的 `_BODY_ROOTS` 把 `finshin`/`bootstrap`/`bot`/`plugin`/`core`/`data`/`services`/`skin`/`system`/`ui`/`utils` 全部禁引，`src/bundled` 与外部码只能走 `finshin_sdk`；`src/bot` 与 `src/bundled` 亦互不可引。故两侧各留一份者一律 D3。

| 编号 | 类别 | 对象 A | 对象 B | 相似证据 | D 档 | 建议宿主 | 置信度 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| C11 | TYPE | `_TABLES` `src/bundled/ai/core/_session.py:18`（`session_message` 建表串 `:24`、`idx_message_seq` `:36`） | `src/data/_migrations/_0001_baseline.py:31`（同建表串）、`:43`（同索引串） | 建表串 425 字符与索引串 86 字符落盘逐字相同（含列名、约束、`IF NOT EXISTS`）；只有编排位置不同 | D3 | 若日后解禁，`src/data/_migrations/_0001_baseline.py` 单一建表源 | 高 |
| C12 | PATH | `PRAGMA` 三串 `src/bundled/ai/core/_session.py:132,202,203` | `src/data/_sqlite/_connection.py:31,32,44` | `PRAGMA journal_mode=WAL`、`PRAGMA foreign_keys=ON`、`PRAGMA wal_checkpoint(TRUNCATE)` 三串在插件会话库与本体连接层各写一遍，顺序与用途一致 | D3 | `src/data/_sqlite/_connection.py` | 高 |
| C13 | CFG | 插件配置模式 `src/bundled/ai/_config.py:28,40,41,49,50,51,55,56,154`（`plugin.ai`、段 `api/chat/data`、键 `url/key/model/context/context_custom/check_interval/persona`、`persona.md`） | `src/system/migrations/_0002_ai_layout.py:26,27,31,32,33,45,49`（`_NEW_SOURCE="plugin.ai"`、`_KEYS` 五组新旧名、`_OLD_PERSONA="persona"`、`persona.md`） | 迁移脚本为改旧配置表把插件的段名/键名逐个抄成常量；插件侧 `StrEnum` 是同一套字面量的正本 | D3 | 不可合并；正本在 `src/bundled/ai/_config.py`，迁移脚本侧应改读声明或等 SDK 交出模式 | 高 |
| C14 | PATH | `record_dir`/`cache_file`/`session_db` `src/bundled/ai/_config.py:319,324,329` | `src/system/migrations/_0003_data_layout.py:16,17,24,25`；`src/utils/paths.py:33` | `records`、`cache`/`ai_no_reasoning.json`、`db/sessions.db` 三组目录/文件名两侧同值；`src/utils/paths.py:32` 的注释直接写明「插件内部按 `data_dir` 自拼同一条路径」，承认这是副本 | D3 | 不可合并；正本在 `src/utils/paths.py`，插件侧副本待 SDK 交出路径 | 高 |
| C15 | PATH | `"%Y-%m-%d %H:%M:%S"` `src/bundled/ai/services/_worker.py:44` | `_DATEFMT` `src/utils/logger/_formatter.py:11` | 时间格式串同值同义（记录正文时间头 vs 日志格式日期） | D3 | `src/utils/logger/_formatter.py` | 中 |
| C16 | MSG | `_HostTaskQueue` 五个 docstring `src/bot/_task_queue_host.py:14,18,22,26,30` | `TaskQueue` 协议 `finshin/sdk/src/contracts/_task.py:36,40,44,48,52`；同义文案另见 `src/services/tasks/_service.py:62,80,84`、`src/services/tasks/_ledger.py:106,111` | 五句「排入任务」「该容器当前排队条数」「作废全部排队与在途任务」「列出全部未完成任务」「把中断在半途的任务判为失败（返回判死条数）」在协议、宿主实现、本体服务三处逐字重复 | D3 | `finshin/sdk/src/contracts/_task.py`（协议正本；宿主实现只需签名不再抄文档） | 高 |
| C17 | TOOL | `_owner_id` `src/bot/_access_host.py:53-55`、`_LazyGrantRepository.list_active` `src/bot/_access_host.py:43-45` | `owner_id` `finshin/sdk/src/_access.py:24-28`、`list_active` `finshin/sdk/src/_access.py:59` | docstring「取实例主人 id」「列出未到期的授权」与 SDK 公开件逐字相同；实现是注入式转调 | D3 | `finshin/sdk/src/_access.py` | 中 |
| C18 | MIGRATE | 会话表结构知识 `src/bot/_managers/_session_carry.py:12,13,14,19,28,29`（`session`/`session_message`/`idx_message_seq`、列名与参数表） | `src/bundled/ai/core/_session.py:18`（`_TABLES`）、`src/data/_migrations/_0001_baseline.py:31-43` | 同一张表的表名、列名、索引名在 bot 搬迁器、AI 插件会话层、本体基线迁移三处各写一遍；bot 与 bundled 互不可引，只能三份 | D3 | 表结构正本归 `src/data/_migrations`，两侧等 SDK 交出 schema | 高 |

### 4.5 D4 同字面不同义（4 条，不算重复）

| 编号 | 字面 | 两处 | 语义差异 | D 档 | 处置 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| C19 | `"#FFFFFF"` | `HelpRenderConfig.bg_color` `src/bundled/help/_render.py:21`；`src/skin/theme/_palette.py:16,20`（`hover_color`/`sel_color`） | 帮助图画布底色 vs 主题悬停/选中文字色，取值同属白，语义无关 | D4 | 各留；不并 |
| C20 | `"clear"` | AI 命令名 `src/bundled/ai/_commands.py:82`、`src/bundled/ai/declaration.py:21`；`src/skin/messages/_misc.py:20` `CLEAR` | 聊天命令字 vs 界面菜单动作键 | D4 | 各留 |
| C21 | `"help"` | 命令名 `src/bundled/help/_commands.py:35`；插件名 `src/system/plugin_roster.py:18,21`；实例数据目录名 `src/system/migrations/_0003_data_layout.py:18,23` | 命令、插件标识、数据目录三义，仅是拼写撞车 | D4 | 各留 |
| C22 | `"BotManager"` | 前向引用注解 `src/bot/_managers/_apply.py:63`、`src/bot/_managers/_signal.py:26`；类本身 `src/bot/_managers/_manager.py:28` | 同名字符串是 `TYPE_CHECKING` 下的字符串注解，非可复用常量 | D4 | 不算重复；见观察项 |

## 5. 孤儿候选

严格按方案「生产码里除定义文件外没有任何生产消费者」：201 条。分三类写：

- R1（189 条）仅本文件内自用：私有助手与私有常量，属正常封装；按方案口径仍记候选，只为口径完整，不给合并建议。
- R2/R3（8 条）有豁免标记：反射装载（3 只插件入口类 + 3 份 `DECLARATION`）与宿主协议实现（`_LazyGrantRepository`、`_HostTaskQueue`），不判死。
- R4（4 条）运行期合同交出：`partial` 装进消息订阅、`require_role` 包成命令回调，静态扫描看不见消费方，不判死。

**真·零引用（连定义文件内也不用）为 0 条**——已用同名 `Name`/`Attribute`/同值字符串三重比对确认。

| 对象 | 文件:行 | 为何判无生产消费者 | 例外可能 |
| :--- | :--- | :--- | :--- |
| `_start` | `src/bundled/ai/__init__.py:41` | R1 仅定义文件内自用，无跨文件生产消费者 | R4 合同交出：`src/bundled/ai/__init__.py:71` 以 `partial(_start, config)` 装进消息订阅 |
| `AIPlugin` | `src/bundled/ai/__init__.py:46` | R1 仅定义文件内自用，无跨文件生产消费者 | R2 反射装载：`src/utils/plugin/_register.py:158-178` 按 `BasePlugin` 子类反射；`DECLARATION` 由 `src/system/plugin_declaration.py:118,123` exec 读名字 |
| `_get_file_path` | `src/bundled/ai/_commands.py:24` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_history_impl` | `src/bundled/ai/_commands.py:28` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_show_history` | `src/bundled/ai/_commands.py:53` | R1 仅定义文件内自用，无跨文件生产消费者 | R4 权限闸：`src/bundled/ai/_commands.py:53` 由 `require_role(...)` 包成命令回调 |
| `_clear_impl` | `src/bundled/ai/_commands.py:58` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_clear_history` | `src/bundled/ai/_commands.py:68` | R1 仅定义文件内自用，无跨文件生产消费者 | R4 权限闸：`src/bundled/ai/_commands.py:68` 同上 |
| `_bound` | `src/bundled/ai/_commands.py:73` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `get_routes` | `src/bundled/ai/_commands.py:78` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `T` | `src/bundled/ai/_config.py:25` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_HOUR_SECONDS` | `src/bundled/ai/_config.py:30` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_DAY_SECONDS` | `src/bundled/ai/_config.py:31` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_K_TOKENS` | `src/bundled/ai/_config.py:32` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CUSTOM` | `src/bundled/ai/_config.py:33` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CONTEXT_ITEM` | `src/bundled/ai/_config.py:63` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CONTEXT_CUSTOM_ITEM` | `src/bundled/ai/_config.py:64` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_TRIGGERS_ITEM` | `src/bundled/ai/_config.py:65` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_LOST_LINES_ITEM` | `src/bundled/ai/_config.py:66` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_API_SECTION` | `src/bundled/ai/_config.py:71` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CHAT_SECTION` | `src/bundled/ai/_config.py:125` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_DATA_SECTION` | `src/bundled/ai/_config.py:159` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_probe_plan` | `src/bundled/ai/_config.py:185` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_local_probe` | `src/bundled/ai/_config.py:192` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_local_plan` | `src/bundled/ai/_config.py:197` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_FENCE_RE` | `src/bundled/ai/_markdown.py:10` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_IMAGE_RE` | `src/bundled/ai/_markdown.py:13` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_LINK_RE` | `src/bundled/ai/_markdown.py:14` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_HEADING_RE` | `src/bundled/ai/_markdown.py:17` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CODE_RE` | `src/bundled/ai/_markdown.py:20` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_EMPH_RE` | `src/bundled/ai/_markdown.py:23` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_ITALIC_RE` | `src/bundled/ai/_markdown.py:26` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_PAIR_PATTERNS` | `src/bundled/ai/_markdown.py:30` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_ROW_ID` | `src/bundled/ai/_probe.py:40` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_ROW_TITLE` | `src/bundled/ai/_probe.py:41` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_BUDGET` | `src/bundled/ai/_probe.py:44` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_FORMAT_ERROR` | `src/bundled/ai/_probe.py:47` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_KEY_CODES` | `src/bundled/ai/_probe.py:50` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MISSING_CODE` | `src/bundled/ai/_probe.py:51` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_LIMIT_CODES` | `src/bundled/ai/_probe.py:52` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MODEL_NOTE` | `src/bundled/ai/_probe.py:55` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_UNKNOWN_FIELD` | `src/bundled/ai/_probe.py:58` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_UNKNOWN_NOTE` | `src/bundled/ai/_probe.py:59` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_TIMEOUT_NOTE` | `src/bundled/ai/_probe.py:62` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CONNECT_NOTE` | `src/bundled/ai/_probe.py:63` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_ITEMS` | `src/bundled/ai/_probe.py:66` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_item` | `src/bundled/ai/_probe.py:73` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_text` | `src/bundled/ai/_probe.py:78` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_raw` | `src/bundled/ai/_probe.py:85` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_body_text` | `src/bundled/ai/_probe.py:90` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_field_failure` | `src/bundled/ai/_probe.py:98` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_unknown_failure` | `src/bundled/ai/_probe.py:105` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_judge` | `src/bundled/ai/_probe.py:119` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_exclude_address_key` | `src/bundled/ai/_probe.py:132` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_classify_http` | `src/bundled/ai/_probe.py:171` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_run` | `src/bundled/ai/_probe.py:189` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_finish` | `src/bundled/ai/_probe.py:228` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_denied_private` | `src/bundled/ai/_triggers.py:18` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_triggers_chat` | `src/bundled/ai/_triggers.py:35` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_deny_private` | `src/bundled/ai/_triggers.py:68` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_process_ai_chat` | `src/bundled/ai/_triggers.py:74` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `get_routes` | `src/bundled/ai/_triggers.py:79` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MAX_CONTEXT_MESSAGES` | `src/bundled/ai/_utils.py:23` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_ROUND_ROWS` | `src/bundled/ai/_utils.py:26` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_Rows` | `src/bundled/ai/_utils.py:29` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_Turns` | `src/bundled/ai/_utils.py:32` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CN_TOKENS_PER_CHAR` | `src/bundled/ai/_utils.py:35` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_OTHER_TOKENS_PER_CHAR` | `src/bundled/ai/_utils.py:36` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_HAN_LOW` | `src/bundled/ai/_utils.py:39` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_HAN_HIGH` | `src/bundled/ai/_utils.py:40` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_URL_RUN` | `src/bundled/ai/_utils.py:43` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_cut_oldest` | `src/bundled/ai/_utils.py:83` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_TurnOverhead` | `src/bundled/ai/_utils.py:95` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_turn_overhead` | `src/bundled/ai/_utils.py:115` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_estimate_tokens` | `src/bundled/ai/_utils.py:118` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_estimate_turns` | `src/bundled/ai/_utils.py:128` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_estimate_window` | `src/bundled/ai/_utils.py:144` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_content_tokens` | `src/bundled/ai/_utils.py:175` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_render_turn` | `src/bundled/ai/_utils.py:199` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_strip_links` | `src/bundled/ai/_utils.py:210` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_compose_body` | `src/bundled/ai/_utils.py:242` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_body_text` | `src/bundled/ai/_utils.py:250` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_quote_block` | `src/bundled/ai/_utils.py:262` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_REASONING_REJECT` | `src/bundled/ai/core/_client.py:20` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_REASONING_FIELD` | `src/bundled/ai/core/_client.py:21` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CACHE_FILE` | `src/bundled/ai/core/_client.py:25` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CACHE_KEY` | `src/bundled/ai/core/_client.py:26` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_rejected_pairs` | `src/bundled/ai/core/_client.py:29` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_load_rejected` | `src/bundled/ai/core/_client.py:39` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_rejected` | `src/bundled/ai/core/_client.py:57` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_remember_rejected` | `src/bundled/ai/core/_client.py:65` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_TABLES` | `src/bundled/ai/core/_session.py:18` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_session_tables` | `src/bundled/ai/core/_session.py:185` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_split_session_key` | `src/bundled/ai/core/_session.py:222` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_write_locks` | `src/bundled/ai/core/_store.py:22` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_PENDING_MARK` | `src/bundled/ai/core/_store.py:25` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_table` | `src/bundled/ai/core/_store.py:28` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_read_session` | `src/bundled/ai/core/_store.py:33` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_purge_history` | `src/bundled/ai/core/_store.py:65` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_pending_mark` | `src/bundled/ai/core/_store.py:95` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_set_pending_mark` | `src/bundled/ai/core/_store.py:100` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_purge_records` | `src/bundled/ai/core/_store.py:116` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `DECLARATION` | `src/bundled/ai/declaration.py:6` | R1 仅定义文件内自用，无跨文件生产消费者 | R2 反射装载：`src/utils/plugin/_register.py:158-178` 按 `BasePlugin` 子类反射；`DECLARATION` 由 `src/system/plugin_declaration.py:118,123` exec 读名字 |
| `_TASK_KIND` | `src/bundled/ai/services/_ai_chat.py:18` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_run_chat_task` | `src/bundled/ai/services/_ai_chat.py:40` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_wakeup` | `src/bundled/ai/services/_cleanup.py:26` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_sleep_or_wake` | `src/bundled/ai/services/_cleanup.py:29` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_purge_records` | `src/bundled/ai/services/_cleanup.py:44` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_release_inflight` | `src/bundled/ai/services/_cleanup.py:67` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_CANDIDATE_COUNT` | `src/bundled/ai/services/_receipt.py:21` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_COMPOSE_PROMPT` | `src/bundled/ai/services/_receipt.py:24` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_COMPOSE_ASK` | `src/bundled/ai/services/_receipt.py:36` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_LIST_MARK_RE` | `src/bundled/ai/services/_receipt.py:39` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_QUOTE_CHARS` | `src/bundled/ai/services/_receipt.py:41` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_LINE_CHAR_LIMIT` | `src/bundled/ai/services/_receipt.py:44` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_one_per_container` | `src/bundled/ai/services/_receipt.py:89` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_compose_line` | `src/bundled/ai/services/_receipt.py:97` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_compose_candidates` | `src/bundled/ai/services/_receipt.py:111` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_split_candidates` | `src/bundled/ai/services/_receipt.py:129` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_save_conversation_record` | `src/bundled/ai/services/_worker.py:34` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_handle_ai_message` | `src/bundled/ai/services/_worker.py:56` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_collect_reply` | `src/bundled/ai/services/_worker.py:76` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `GrantPlugin` | `src/bundled/grant/__init__.py:18` | R1 仅定义文件内自用，无跨文件生产消费者 | R2 反射装载：`src/utils/plugin/_register.py:158-178` 按 `BasePlugin` 子类反射；`DECLARATION` 由 `src/system/plugin_declaration.py:118,123` exec 读名字 |
| `_is_id` | `src/bundled/grant/_commands.py:38` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_apply` | `src/bundled/grant/_commands.py:46` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_run_command` | `src/bundled/grant/_commands.py:71` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_show_admins` | `src/bundled/grant/_commands.py:97` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `DECLARATION` | `src/bundled/grant/declaration.py:6` | R1 仅定义文件内自用，无跨文件生产消费者 | R2 反射装载：`src/utils/plugin/_register.py:158-178` 按 `BasePlugin` 子类反射；`DECLARATION` 由 `src/system/plugin_declaration.py:118,123` exec 读名字 |
| `_prewarm_menu` | `src/bundled/help/__init__.py:22` | R1 仅定义文件内自用，无跨文件生产消费者 | R4 合同交出：`src/bundled/help/__init__.py:37` 装进消息订阅 |
| `HelpPlugin` | `src/bundled/help/__init__.py:28` | R1 仅定义文件内自用，无跨文件生产消费者 | R2 反射装载：`src/utils/plugin/_register.py:158-178` 按 `BasePlugin` 子类反射；`DECLARATION` 由 `src/system/plugin_declaration.py:118,123` exec 读名字 |
| `_HELP_MENU` | `src/bundled/help/_commands.py:35` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_bind` | `src/bundled/help/_commands.py:38` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_is_stray` | `src/bundled/help/_commands.py:54` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_is_illegal_command` | `src/bundled/help/_commands.py:63` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_is_single_help` | `src/bundled/help/_commands.py:78` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_is_menu_request` | `src/bundled/help/_commands.py:90` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_reject_text` | `src/bundled/help/_commands.py:99` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_reject_command` | `src/bundled/help/_commands.py:112` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_show_single_help` | `src/bundled/help/_commands.py:132` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_show_menu` | `src/bundled/help/_commands.py:137` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MenuRow` | `src/bundled/help/_services.py:18` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MenuEntry` | `src/bundled/help/_services.py:21` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MENU_GAP` | `src/bundled/help/_services.py:24` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_RENDER_LOCK` | `src/bundled/help/_services.py:26` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_HELP` | `src/bundled/help/_services.py:27` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MENU_HEAD` | `src/bundled/help/_services.py:31` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MENU_TAIL` | `src/bundled/help/_services.py:39` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_ROLE_NOTE` | `src/bundled/help/_services.py:42` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_flag_label` | `src/bundled/help/_services.py:48` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_build_menu_data` | `src/bundled/help/_services.py:57` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_build_help_menu` | `src/bundled/help/_services.py:82` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_display_order` | `src/bundled/help/_services.py:109` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_menu_digest` | `src/bundled/help/_services.py:112` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_layout_stamp` | `src/bundled/help/_services.py:123` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_cache_hit` | `src/bundled/help/_services.py:136` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_usage_lines` | `src/bundled/help/_services.py:177` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_render_menu` | `src/bundled/help/_services.py:226` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_menu_cells` | `src/bundled/help/_services.py:237` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `DECLARATION` | `src/bundled/help/declaration.py:6` | R1 仅定义文件内自用，无跨文件生产消费者 | R2 反射装载：`src/utils/plugin/_register.py:158-178` 按 `BasePlugin` 子类反射；`DECLARATION` 由 `src/system/plugin_declaration.py:118,123` exec 读名字 |
| `_grant_repo` | `src/bot/_access_host.py:12` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_repo` | `src/bot/_access_host.py:15` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_LazyGrantRepository` | `src/bot/_access_host.py:27` | R1 仅定义文件内自用，无跨文件生产消费者 | R3 宿主协议实现，`src/bot/_plugin_hosts.py:16-21` 注入接口包才算消费 |
| `_owner_id` | `src/bot/_access_host.py:53` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_logger` | `src/bot/_adapter_host/_parts.py:23` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_sdk_in_range` | `src/bot/_adapter_host/_parts.py:50` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_LOOP_JOIN_TIMEOUT` | `src/bot/_main.py:52` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_is_token_fatal` | `src/bot/_managers/_apply.py:46` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_logger` | `src/bot/_managers/_config_sources.py:22` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_adapter_source` | `src/bot/_managers/_config_sources.py:34` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_enabled_plugin_declarations` | `src/bot/_managers/_config_sources.py:46` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_plugin_sources` | `src/bot/_managers/_config_sources.py:67` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_FileUpdate` | `src/bot/_managers/_initialization.py:31` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_FileTemplateReview` | `src/bot/_managers/_initialization.py:41` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_FileReview` | `src/bot/_managers/_initialization.py:62` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_DispatchConfigApplied` | `src/bot/_managers/_pending_flow.py:15` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_SESSION_TABLE` | `src/bot/_managers/_session_carry.py:12` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MESSAGE_TABLE` | `src/bot/_managers/_session_carry.py:13` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MESSAGE_INDEX` | `src/bot/_managers/_session_carry.py:14` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_OBJECTS` | `src/bot/_managers/_session_carry.py:17` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MESSAGE_COLUMNS` | `src/bot/_managers/_session_carry.py:19` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MESSAGE_FIELDS` | `src/bot/_managers/_session_carry.py:28` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_MESSAGE_PARAMS` | `src/bot/_managers/_session_carry.py:29` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_counts` | `src/bot/_managers/_session_carry.py:58` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_has_object` | `src/bot/_managers/_session_carry.py:71` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_has_marker` | `src/bot/_managers/_session_carry.py:79` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_mark_done` | `src/bot/_managers/_session_carry.py:86` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_prepare_target` | `src/bot/_managers/_session_carry.py:92` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_copy_rows` | `src/bot/_managers/_session_carry.py:108` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_covers` | `src/bot/_managers/_session_carry.py:135` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_label_of` | `src/bot/_managers/_settings.py:49` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_LOOP_READY_TIMEOUT` | `src/bot/_service.py:23` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_POLL_RETRY_DELAY` | `src/bot/_service.py:24` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_BACKGROUND_STOP_TIMEOUT` | `src/bot/_service.py:25` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_IDLE_WAIT_TIMEOUT` | `src/bot/_service.py:26` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_logger` | `src/bot/_service.py:28` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_HostTaskQueue` | `src/bot/_task_queue_host.py:10` | R1 仅定义文件内自用，无跨文件生产消费者 | R3 宿主协议实现，`src/bot/_plugin_hosts.py:16-21` 注入接口包才算消费 |
| `P` | `src/bot/error_guard.py:18` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `T` | `src/bot/error_guard.py:19` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_setup_errors` | `src/bot/error_guard.py:22` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_route` | `src/bot/error_guard.py:35` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_route_unexpected` | `src/bot/error_guard.py:63` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
| `_handle` | `src/bot/error_guard.py:76` | R1 仅定义文件内自用，无跨文件生产消费者 | - |
## 6. 本块计数

**定义数按类别**（311 条）：EX 5 | LOG 3 | MSG 44 | TOOL 71 | TYPE 34 | CFG 26 | PATH 3 | TASK 33 | UI 15 | PLUGIN 48 | MIGRATE 13 | OTHER 16。

- 枚举 3 只：`PluginSections`（3 成员）、`PluginKeys`（10 成员）、`GrantStep`（2 成员），各记 1 行。
- 文案类 3 只（`BotMessage` 7、`ChatMessage` 6、`GrantMessage` 15），类各 1 行、成员共 28 行；三类的文案值无跨类同值，故无 MSG 型 D0。
- 公开/私有：公开 120 条、私有 191 条（按对象名首字符判）。

**调用点数按类别**（193 点 / 82 对象）：EX 4 | MSG 35 | TOOL 35 | TYPE 9 | CFG 67 | TASK 14 | UI 4 | PLUGIN 13 | MIGRATE 1 | OTHER 11。

**候选数**：D0 1、D1 4、D2 6、D3 8、D4 4，共 23；D0-D2 同层同包可合并 11 条（C1-C10、C23），D3 边界副本 8 条只记数。

**孤儿**：严格口径 201 条 = R1 自用 189 + R2/R3 豁免 8（反射装载、宿主协议注入）+ R4 运行期交出 4；真零引用 0 条。

**可疑但未判定（观察项）**：

1. 同名不同义：`_body_text` 两处（`src/bundled/ai/_probe.py:90` 把响应体转文本、`src/bundled/ai/_utils.py:250` 把事件转文本）；`get_routes` 两处（`src/bundled/ai/_commands.py:78` 命令路由、`src/bundled/ai/_triggers.py:79` 触发路由）；`T` 两处（`src/bundled/ai/_config.py:25`、`src/bot/error_guard.py:19`）。按 D4 精神记，但同名混淆确有维护风险，建议改名而非合并。
2. `_purge_records` 之外，AI 清理还有三层同名近义：`_purge_history`(`src/bundled/ai/core/_store.py:65`)、`purge_stale`(`:131`)、`purge_sessions`(`:150`)、`purge_idle_sessions`(`:163`) 与 `_cleanup._purge_records`；职责可分但命名不成体系，未判重复。
3. `get_logger("Config")` 四处各自创建：`src/bot/_managers/_config_sources.py:22`、`src/utils/_config_body.py:23`、`src/utils/config/_io.py:20`、`src/utils/config/_sources.py:18`。属同通道约定（logger 按名复用），不算重复实现，但 bot 侧跨层引用了本体的日志通道名。
4. 日志器命名不成体系：`"Mgr.Adapter"`(`src/bot/_adapter_host/_parts.py:23`)、`"Mgr."+LOGGER_NAME`(`src/bot/_managers/_base.py:23`)、`"Service"`(`src/bot/_service.py:28`)、`"Main"`(`src/bot/_main.py:65`)、`"Manager"`(`src/bot/_managers/_manager.py:35`)、`"ErrorGuard"`（`src/bot/error_guard.py:41,68` 同文件两次创建）。
5. `AIConfig` 与 `AIClient` 各写一份 `temperature = 0.7`、`request_path = "/chat/completions"`（`src/bundled/ai/_config.py:237`、`src/bundled/ai/core/_client.py:96,97`）。前者是配置默认值、后者是请求缺省，值同义近，判 D2 偏保守，故留观察。
6. `make_session_key`(`src/bundled/ai/_utils.py:54`) 与 `_split_session_key`(`src/bundled/ai/core/_session.py:222`) 是同一键格式的正逆两半，分散在 `_utils` 与 `core`；建议同址，但非重复。
7. `src/bundled/grant/declaration.py:17,23` 的 `args="用户 id"` 同文件写两次；同文件内重复，不进候选。
8. `src/bundled/ai/_config.py:203,206,207` 的 `ai_local`/`AI 本地配置` 同段两处；`_config.py:30-33` 四个时间/字符系数恒量未跨文件消费。
