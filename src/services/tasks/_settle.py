"""禁用插件的任务收尾

- 面板取消勾选与启动期装失败禁用走同一支收尾
- 只结算被禁插件名下的未完成与半途任务，别的插件账不动
- 只改任务状态，不删已装库与运行数据
"""

import asyncio
from collections.abc import Iterable

import aiosqlite

from data import fail_dead_tasks


def settle_disabled(shorts: Iterable[str]) -> int:
    """把被禁插件名下的欠账判死

    - 没有禁用项即不动库
    - 库还没建出来即无账可结
    """
    names = tuple(name for name in shorts if name)
    if not names:
        return 0

    # 面板在身份码落定前就会被导入，实例路径只能等到真收尾时再取
    from utils.paths import DB_FILE

    if not DB_FILE.exists():
        return 0
    return asyncio.run(_settle(names))


async def _settle(shorts: tuple[str, ...]) -> int:
    """逐插件判死并合计触及条数"""
    from utils.paths import DB_FILE

    async with aiosqlite.connect(DB_FILE) as conn:
        if not await _has_task_table(conn):
            return 0
        total = 0
        for short in shorts:
            total += await fail_dead_tasks(conn, short)
        return total


async def _has_task_table(conn: aiosqlite.Connection) -> bool:
    """判断库里是否已建任务表"""
    async with conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'task'"
    ) as cursor:
        return await cursor.fetchone() is not None
