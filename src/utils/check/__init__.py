"""连通检查门面

- 代发并发调度、诊断编排与检查窗短句符号
"""

from ._advice import (
    display_note as display_note,
    failure_note as failure_note,
    log_verdict as log_verdict,
)
from ._diagnose import bind_diagnose as bind_diagnose
from ._verify import (
    local_row as local_row,
    run_probe_round as run_probe_round,
)
