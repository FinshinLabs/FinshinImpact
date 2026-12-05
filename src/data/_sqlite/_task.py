"""任务仓储实装

- 状态推进按迁移表判定合法性
"""

import json
from typing import cast

import aiosqlite

from core import TaskRepository
from finshin_sdk.domain import ChatRole, TaskPayload, TaskStatus
from finshin_sdk.domain.ids import (
    ContainerCode,
    MessageId,
    PlatformCode,
    PrincipalKey,
    TaskKey,
    UserId,
)
from finshin_sdk.dto import (
    MessageRefDTO,
    PrincipalDTO,
    TaskDTO,
    TaskPatchDTO,
    TaskRequestDTO,
)

from ._base import SqliteRepositoryBase

# 任务行的读取列，与仓储返回值一一对应
_TASK_COLUMNS = "principal, kind, status, source_ref, payload"

# 状态迁移表，终态不出边
_ALLOWED_TRANSITIONS: dict[TaskStatus, frozenset[TaskStatus]] = {
    TaskStatus.PENDING: frozenset({TaskStatus.RUNNING, TaskStatus.FAILED}),
    TaskStatus.RUNNING: frozenset({TaskStatus.SUCCEEDED, TaskStatus.FAILED}),
    TaskStatus.SUCCEEDED: frozenset(),
    TaskStatus.FAILED: frozenset(),
}


class SqliteTaskRepository(SqliteRepositoryBase, TaskRepository):
    """任务仓储的 SQLite 实装"""

    async def insert(self, request: TaskRequestDTO) -> TaskDTO:
        """落库新任务

        - 同 id 重写即覆盖
        """
        await self._conn.execute(
            "INSERT INTO task(id, principal, kind, sequence, status,"
            " payload, source_ref)"
            " VALUES(?, ?, ?, ?, ?, ?, ?)"
            " ON CONFLICT(id) DO UPDATE SET"
            " sequence = excluded.sequence, status = excluded.status,"
            " payload = excluded.payload, source_ref = excluded.source_ref",
            (
                request.dotted,
                request.principal.dotted,
                request.kind,
                await self._next_sequence(request.principal.dotted),
                TaskStatus.PENDING,
                _encode_payload(request.payload),
                _encode_ref(request.source_ref),
            ),
        )
        await self._conn.commit()

        return TaskDTO(
            principal=request.principal,
            kind=request.kind,
            status=TaskStatus.PENDING,
            source_ref=request.source_ref,
            payload=request.payload,
        )

    async def patch(self, task_id: TaskKey, patch: TaskPatchDTO) -> TaskDTO | None:
        """更新任务

        - 任务不存在或状态迁移非法返回 None
        """
        current = await self.find(task_id)
        if current is None:
            return None

        if patch.status is None:
            return current
        if patch.status not in _ALLOWED_TRANSITIONS[current.status]:
            return None

        await self._conn.execute(
            "UPDATE task SET status = ? WHERE id = ?", (patch.status, task_id)
        )
        await self._conn.commit()
        return await self.find(task_id)

    async def find(self, task_id: TaskKey) -> TaskDTO | None:
        """按任务键查询"""
        async with self._conn.execute(
            f"SELECT {_TASK_COLUMNS} FROM task WHERE id = ?", (task_id,)
        ) as cursor:
            row = await cursor.fetchone()
        return self._to_dto(row) if row is not None else None

    async def list_unfinished(self, short: str) -> tuple[TaskDTO, ...]:
        """列出该插件名下的未完成任务

        - 按主体键与入队序升序
        """
        async with self._conn.execute(
            f"SELECT {_TASK_COLUMNS} FROM task"
            " WHERE kind GLOB ? AND status IN (?, ?)"
            " ORDER BY principal, sequence",
            (f"{short}.*", TaskStatus.PENDING, TaskStatus.RUNNING),
        ) as cursor:
            rows = await cursor.fetchall()
        return tuple(self._to_dto(row) for row in rows)

    async def _next_sequence(self, key: PrincipalKey) -> int:
        """取主体内下一个入队序号"""
        async with self._conn.execute(
            "SELECT COALESCE(MAX(sequence), 0) + 1 FROM task WHERE principal = ?",
            (key,),
        ) as cursor:
            # 聚合查询恒有一行
            row = cast("aiosqlite.Row", await cursor.fetchone())
        return int(row[0])

    def _to_dto(self, row: aiosqlite.Row) -> TaskDTO:
        """行转任务快照"""
        platform, container, user = row["principal"].split(".", 2)
        source = json.loads(row["source_ref"])
        return TaskDTO(
            principal=PrincipalDTO(
                platform=PlatformCode(platform),
                container=ContainerCode(container),
                user=UserId(user),
            ),
            kind=row["kind"],
            status=TaskStatus(row["status"]),
            source_ref=MessageRefDTO(
                platform=PlatformCode(source["platform"]),
                container=ContainerCode(source["container"]),
                message_id=MessageId(source["message_id"]),
            ),
            payload=_decode_payload(row["payload"]),
        )


def _encode_payload(payload: TaskPayload) -> str:
    """对话轮次编码为 JSON"""
    return json.dumps([[str(role), text] for role, text in payload], ensure_ascii=False)


def _decode_payload(raw: str) -> TaskPayload:
    """JSON 还原为对话轮次"""
    return tuple((ChatRole(role), text) for role, text in json.loads(raw))


def _encode_ref(ref: MessageRefDTO) -> str:
    """消息定位三元组编码为 JSON"""
    return json.dumps(
        {
            "platform": ref.platform,
            "container": ref.container,
            "message_id": ref.message_id,
        },
        ensure_ascii=False,
    )
