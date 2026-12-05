"""宿主任务队列"""

from finshin_sdk.contracts import TaskItem
from finshin_sdk.dto import TaskDTO
from services.tasks import get_task_service


class HostTaskQueue:
    """转调宿主任务服务与任务表"""

    async def enqueue(self, item: TaskItem) -> None:
        """排入任务"""
        await get_task_service().enqueue(item)

    def size(self, serial_key: str) -> int:
        """该串当前排队条数"""
        return get_task_service().size(serial_key)

    async def release(self) -> None:
        """作废全部排队与在途任务"""
        await get_task_service().release()

    async def pending_items(self, short: str) -> tuple[TaskDTO, ...]:
        """列出该插件名下的未完成任务"""
        return await get_task_service().pending_items(short)

    async def fail_dead(self, short: str) -> int:
        """把该插件名下未完成与半途的任务判为失败

        - 返回本次触及条数
        """
        return await get_task_service().fail_dead(short)
