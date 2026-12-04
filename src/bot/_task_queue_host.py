"""宿主任务队列"""

from finshin_sdk import bind_task_queue
from finshin_sdk.contracts import TaskItem
from finshin_sdk.domain.ids import SessionKey
from finshin_sdk.dto import TaskDTO
from services.tasks import get_task_service


class _HostTaskQueue:
    """转调宿主任务服务与任务表"""

    async def enqueue(self, item: TaskItem) -> None:
        """排入任务"""
        await get_task_service().enqueue(item)

    def size(self, container_key: SessionKey) -> int:
        """该容器当前排队条数"""
        return get_task_service().size(container_key)

    async def release(self) -> None:
        """作废全部排队与在途任务"""
        await get_task_service().release()

    async def pending_items(self) -> tuple[TaskDTO, ...]:
        """列出全部未完成任务"""
        return await get_task_service().pending_items()

    async def fail_dead(self) -> int:
        """把未完成与半途的任务判为失败

        - 返回本次触及条数
        """
        return await get_task_service().fail_dead()


def bind_plugin_task_queue() -> None:
    """把任务队列交给接口包"""
    bind_task_queue(_HostTaskQueue())
