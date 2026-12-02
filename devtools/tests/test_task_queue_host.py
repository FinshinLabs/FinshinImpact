"""宿主任务队列测试

- 未完成清单列全表，不按任务类型缩口
- 判死按全表，判完再查即空
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from system.profile_env import set_profile

set_profile("tg.000000")

from db_template import copy_migrated_db

from bot._task_queue_host import _HostTaskQueue
from data import build_repositories, close_all, get_connection
from finshin_sdk.domain import TaskStatus
from finshin_sdk.domain.ids import (
    ContainerCode,
    MessageId,
    PlatformCode,
    TaskKey,
    UserId,
)
from finshin_sdk.dto import (
    MessageRefDTO,
    PrincipalDTO,
    TaskPatchDTO,
    TaskRequestDTO,
)
from services.tasks import TaskLedger, configure_task_service


def _principal(user: str) -> PrincipalDTO:
    """构造测试主体"""
    return PrincipalDTO(
        platform=PlatformCode("tg"),
        container=ContainerCode("g100123"),
        user=UserId(user),
    )


def _task_key(principal: PrincipalDTO, kind: str) -> TaskKey:
    """取该主体某类任务的行号"""
    return TaskKey(f"{principal.dotted}.{kind}")


def _request(principal: PrincipalDTO, kind: str) -> TaskRequestDTO:
    """构造一条任务入库请求"""
    return TaskRequestDTO(
        principal=principal,
        kind=kind,
        source_ref=MessageRefDTO(
            platform=principal.platform,
            container=principal.container,
            message_id=MessageId("789"),
        ),
    )


def _fault(item: object, error: Exception) -> None:
    """账本报错统一收口"""
    raise AssertionError(f"账本不该报错：{error}")


class TestHostTaskQueue(unittest.IsolatedAsyncioTestCase):
    """宿主队列转调账本"""

    async def asyncSetUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="finshin-task-queue-")
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "bot.db"
        await copy_migrated_db(self.db)
        conn = await get_connection(self.db)
        self.addAsyncCleanup(close_all)
        self.repos = build_repositories(conn)
        ledger = TaskLedger(self.db, on_fault=_fault)
        configure_task_service([], ledger=ledger, on_fault=_fault)
        self.queue = _HostTaskQueue()

    async def _owe(self, user: str, kind: str) -> PrincipalDTO:
        """给该主体留一条未完成任务"""
        principal = _principal(user)
        await self.repos.principal.upsert(principal, "张三")
        await self.repos.task.insert(_request(principal, kind))
        return principal

    async def test_pending_lists_every_unfinished_kind(self) -> None:
        """未完成清单含两类任务，已完成的不列"""
        await self._owe("111", "demo.chat")
        done = await self._owe("222", "ai.chat")
        await self.repos.task.patch(
            _task_key(done, "ai.chat"), TaskPatchDTO(status=TaskStatus.SUCCEEDED)
        )

        rows = await self.queue.pending_items()

        self.assertEqual(len(rows), 2)
        self.assertEqual(
            {row.principal.dotted for row in rows},
            {"tg.g100123.111", "tg.g100123.222"},
        )

    async def test_fail_dead_marks_whole_table(self) -> None:
        """判死按全表，判完未完成清单即空"""
        await self._owe("111", "demo.chat")
        await self._owe("222", "other.chat")

        dead = await self.queue.fail_dead()

        self.assertEqual(dead, 2)
        self.assertEqual(await self.queue.pending_items(), ())


if __name__ == "__main__":
    unittest.main()
