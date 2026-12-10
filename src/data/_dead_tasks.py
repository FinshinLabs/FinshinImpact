"""任务判死

- 把该插件名下未完成与半途的任务判为失败
"""

import aiosqlite

from finshin_sdk.domain import TaskStatus


async def fail_dead_tasks(conn: aiosqlite.Connection, short: str) -> int:
    """把该插件名下未完成与半途的任务判为失败

    - 死行不清，下次结算只重补本次名下的欠账
    - 返回本次触及条数
    """
    async with conn.execute(
        "UPDATE task SET status = ? WHERE kind GLOB ? AND status IN (?, ?)",
        (TaskStatus.FAILED, f"{short}.*", TaskStatus.PENDING, TaskStatus.RUNNING),
    ) as cursor:
        affected = cursor.rowcount
    await conn.commit()
    return affected
