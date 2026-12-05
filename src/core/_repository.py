"""仓库契约

- 定义主体、任务、媒体、命令授权的存取接口
"""

from abc import ABC, abstractmethod

from finshin_sdk.domain.ids import PrincipalKey, TaskKey, UserId
from finshin_sdk.dto import (
    MediaEntryDTO,
    MessageRefDTO,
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


class MediaRepository(ABC):
    """媒体索引仓储"""

    @abstractmethod
    async def register(self, ref: MessageRefDTO, entry: MediaEntryDTO) -> None:
        """登记一条媒体索引"""

    @abstractmethod
    async def locate(self, ref: MessageRefDTO) -> tuple[MediaEntryDTO, ...]:
        """按三元组定位媒体"""

    @abstractmethod
    async def delete_by_principal(self, key: PrincipalKey) -> int:
        """清除主体全部媒体索引"""


class GrantRepository(ABC):
    """命令授权仓储

    - 键为用户在本平台的 id
    """

    @abstractmethod
    async def grant(
        self,
        user: UserId,
        granted_by: PrincipalKey,
        expires_at: float | None = None,
    ) -> bool:
        """授予权限

        - 返回是否新增
        - 到期时间留空即永久
        """

    @abstractmethod
    async def revoke(self, user: UserId) -> bool:
        """撤销权限

        - 返回是否存在
        """

    @abstractmethod
    async def list_active(self) -> tuple[UserId, ...]:
        """列出未到期的授权

        - 按授权先后升序
        """

    @abstractmethod
    async def contains(self, user: UserId) -> bool:
        """判断用户是否持有未过期授权"""
