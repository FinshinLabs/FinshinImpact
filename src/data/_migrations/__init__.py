"""数据库迁移门面

- 代发迁移入口与判死入口
"""

from ._runner import (
    fail_dead_tasks as fail_dead_tasks,
    run_migrations as run_migrations,
)
