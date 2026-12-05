"""任务状态账

- 同一主体的一串问答共记库里一行，入队、开答、落定三处推进
- 记不进只上报，派发照走
"""

from collections.abc import Callable
from pathlib import Path
from typing import cast

from aiosqlite import Connection

from data import (
    Repositories,
    build_repositories,
    fail_dead_tasks,
    get_connection,
)
from finshin_sdk.contracts import TaskItem
from finshin_sdk.domain import TaskStatus
from finshin_sdk.domain.ids import PrincipalKey
from finshin_sdk.dto import TaskDTO, TaskPatchDTO, TaskRequestDTO


class TaskLedger:
    """主体级任务账

    - 中间某条单独失败只进上报
    """

    def __init__(
        self, db_path: Path, *, on_fault: Callable[[TaskItem, Exception], None]
    ) -> None:
        self._db_path = db_path
        self._on_fault = on_fault
        self._repos: Repositories | None = None
        self._conn: Connection | None = None

        # 在途计数归零即代表整串落定，开过答的主体整串只推到在跑一次
        self._inflight: dict[PrincipalKey, int] = {}
        self._began: set[PrincipalKey] = set()

    async def enqueue(self, item: TaskItem) -> None:
        """记入队

        - 该主体这一串的头一条才落库，后续只加在途计数
        - 主体行随任务行一起写
        """
        key = item.principal_key
        if self._inflight.get(key, 0) > 0:
            self._inflight[key] += 1
            return
        self._inflight[key] = 1

        principal = item.ctx.event.principal
        try:
            repos = await self._book()
            await repos.principal.upsert(principal, item.ctx.event.display_name)
            await repos.task.insert(
                TaskRequestDTO(
                    principal=principal,
                    kind=item.kind,
                    source_ref=item.ctx.event.ref,
                )
            )
        except Exception as e:
            self._on_fault(item, e)

    async def begin(self, item: TaskItem) -> None:
        """记开答

        - 同一串只推到在跑一次
        """
        key = item.principal_key
        if key in self._began:
            return
        self._began.add(key)
        await self._patch(item, TaskPatchDTO(status=TaskStatus.RUNNING))

    async def settle(self, item: TaskItem, *, failed: bool) -> None:
        """记落定

        - 在途计数归零才写终态
        - 没开过答就落定即没答上，按失败记
        """
        key = item.principal_key
        left = self._inflight.get(key, 0) - 1
        if left > 0:
            self._inflight[key] = left
            return
        self._inflight.pop(key, None)
        began = key in self._began
        self._began.discard(key)
        status = TaskStatus.SUCCEEDED if began and not failed else TaskStatus.FAILED
        await self._patch(item, TaskPatchDTO(status=status))

    def reset(self) -> None:
        """清空在途计数与已开答集合

        - 库里那行原样留着
        """
        self._inflight.clear()
        self._began.clear()

    async def pending_items(self, short: str) -> tuple[TaskDTO, ...]:
        """列出该插件名下的未完成任务"""
        repos = await self._book()
        return await repos.task.list_unfinished(short)

    async def fail_dead(self, short: str) -> int:
        """把该插件名下未完成与半途的任务判为失败

        - 返回本次触及条数
        """
        await self._book()
        return await fail_dead_tasks(cast(Connection, self._conn), short)

    async def _book(self) -> Repositories:
        """取出仓储集合"""
        # 首次用时按当前事件循环装配，之后每次走同一条连接
        if self._repos is None:
            self._conn = await get_connection(self._db_path)
            self._repos = build_repositories(self._conn)
        return self._repos

    async def _patch(self, item: TaskItem, patch: TaskPatchDTO) -> None:
        """推进任务状态

        - 报错与查无此行一并上报
        """
        task_key = TaskRequestDTO(
            principal=item.ctx.event.principal,
            kind=item.kind,
            source_ref=item.ctx.event.ref,
        ).dotted
        try:
            repos = await self._book()
            await repos.task.patch(task_key, patch)
        except Exception as e:
            self._on_fault(item, e)
