"""仓库契约

- 定义主体与任务的存取接口
"""

from abc import ABC, abstractmethod

from finshin_sdk.domain.ids import TaskKey
from finshin_sdk.dto import (
    PrincipalDTO,
    TaskDTO,
    TaskPatchDTO,
    TaskRequestDTO,
)


class PrincipalRepository(ABC):
    """会话主体仓储"""

    @abstractmethod
    async def upsert(self, principal: PrincipalDTO, display_name: str) -> PrincipalDTO:
        """写入或更新主体"""


class TaskRepository(ABC):
    """任务仓储

    - 任务号由主体键与类型拼成
    """

    @abstractmethod
    async def insert(self, request: TaskRequestDTO) -> TaskDTO:
        """落库新任务"""

    @abstractmethod
    async def patch(self, task_id: TaskKey, patch: TaskPatchDTO) -> TaskDTO | None:
        """更新任务"""

    @abstractmethod
    async def find(self, task_id: TaskKey) -> TaskDTO | None:
        """按任务键查询"""

    @abstractmethod
    async def list_unfinished(self, short: str) -> tuple[TaskDTO, ...]:
        """列出该插件名下的未完成任务

        - short 即插件短名，与 kind 首段相同
        - 按主体键与入队序升序
        """
