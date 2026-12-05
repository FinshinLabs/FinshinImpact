"""数据库迁移运行器

- 建库永远只留最新形状，不做版本账本
- 启动前先给有表的库备份整份，再逐支跑形状迁移，最后按最新形状补齐
- 每支迁移自己认旧形状、幂等重放，出错即停不兜底
"""

import shutil
from datetime import datetime
from pathlib import Path
from types import ModuleType

import aiosqlite

from finshin_sdk.domain import TaskStatus

from .._schema import apply as apply_schema
from . import _0001_dev10_drop_surplus

# 迁移顺序，升序即执行顺序，文件名只决定先后
_MIGRATIONS: tuple[ModuleType, ...] = (_0001_dev10_drop_surplus,)

_BACKUP_KEEP = 3  # 超出份数即删最旧

# 含微秒，同一秒内连续迁移才不会互相覆盖
_BACKUP_STAMP = "%Y%m%d-%H%M%S-%f"

_BACKUP_SUFFIX = ".db"


async def run_migrations(
    conn: aiosqlite.Connection, db_path: Path, backup_dir: Path
) -> None:
    """把库结构补到最新形状

    - 旧库先备份整份，新库没有表即跳过
    - 每支迁移自己判旧形状，命中才动，一支一个事务
    - 收尾按最新形状补齐缺的表与索引
    """
    backed_up = not await _has_tables(conn)

    for module in _MIGRATIONS:
        if not await module.matches(conn):
            continue
        if not backed_up:
            await _backup(db_path, backup_dir, conn)
            backed_up = True
        if await module.apply(conn):
            await conn.commit()

    await apply_schema(conn)
    await conn.commit()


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


async def _has_tables(conn: aiosqlite.Connection) -> bool:
    """判断库里是否已经建过表"""
    async with conn.execute(
        "SELECT 1 FROM sqlite_master"
        " WHERE type IN ('table', 'index') AND name NOT LIKE 'sqlite_%' LIMIT 1"
    ) as cursor:
        return await cursor.fetchone() is not None


async def _backup(db_path: Path, backup_dir: Path, conn: aiosqlite.Connection) -> None:
    """复制整库备份文件

    - 只保留最近三份
    """
    # WAL 中的已提交内容先落回主文件，复制出的库才完整
    # 这行 pragma 会回一行，不取空就锁着结构，随后的删列当场被拒
    async with conn.execute("PRAGMA wal_checkpoint(FULL)") as cursor:
        await cursor.fetchall()

    stamp = datetime.now().strftime(_BACKUP_STAMP)
    target = backup_dir / f"{db_path.stem}-{stamp}{_BACKUP_SUFFIX}"
    try:
        shutil.copy2(db_path, target)
    except OSError as e:
        raise RuntimeError(f"迁移前备份数据库失败：{e}") from e

    pattern = f"{db_path.stem}-*{_BACKUP_SUFFIX}"
    for old in sorted(backup_dir.glob(pattern), reverse=True)[_BACKUP_KEEP:]:
        old.unlink()
