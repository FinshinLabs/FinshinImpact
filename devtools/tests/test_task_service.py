"""任务排队与调度测试

- 同串按到达序逐条派发
- 队空即退并放掉该串的活跃标记
- 单项报错与缺处理函数都不打死整串
- 并发闸跨串生效，闸为一时同一时刻只跑一条
- 同类型重复交处理函数只认最先那个
- 收尾作废全部排队与在途
- 派发推进的三处逐条记账，报错项按失败记
"""

import asyncio
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.contracts import (
    HandlerContext,
    InteractionPort,
    QueuedAction,
    TaskItem,
)
from finshin_sdk.domain import ChatScope
from finshin_sdk.domain.ids import (
    ContainerCode,
    MessageId,
    PlatformCode,
    UserId,
)
from finshin_sdk.dto import (
    ContentDTO,
    InboundEventDTO,
    MessageRefDTO,
    OutboundPayloadDTO,
    PrincipalDTO,
)
from services.tasks._service import _TaskService

_GROUP_CONTAINER = ContainerCode("g100123")
_OTHER_CONTAINER = ContainerCode("g999")


class _NullPort(InteractionPort):
    """派发路径用的占位端口"""

    async def send_message(
        self,
        principal: PrincipalDTO,
        content: OutboundPayloadDTO,
        *,
        reply_ref: MessageRefDTO | None = None,
    ) -> MessageRefDTO | None:
        return None

    async def probe_existence(self, target: MessageRefDTO) -> bool:
        return True

    async def fetch_media(self, ref: MessageRefDTO) -> tuple[str, ...]:
        return ()


class _StubLedger:
    """记账路径用的占位账本，只留下调用序列"""

    def __init__(self) -> None:
        self.calls: list[str] = []

    async def enqueue(self, item: TaskItem) -> None:
        self.calls.append("enqueue")

    async def begin(self, item: TaskItem) -> None:
        self.calls.append("begin")

    async def settle(self, item: TaskItem, *, failed: bool) -> None:
        self.calls.append("settle:failed" if failed else "settle:ok")

    def reset(self) -> None:
        self.calls.append("reset")


def _item(
    user: str,
    container: ContainerCode = _GROUP_CONTAINER,
    text: str = "说一句",
) -> TaskItem:
    """构造一条排队项"""
    principal = PrincipalDTO(
        platform=PlatformCode("tg"), container=container, user=UserId(user)
    )
    ref = MessageRefDTO(
        platform=PlatformCode("tg"), container=container, message_id=MessageId("7")
    )
    event = InboundEventDTO(
        ref=ref,
        principal=principal,
        content=ContentDTO(text=text),
        scope=ChatScope.GROUP,
    )
    return TaskItem(
        principal_key=principal.dotted,
        kind="demo.chat",
        ctx=HandlerContext(event=event, interaction=_NullPort()),
    )


def _serial(user: str, container: ContainerCode = _GROUP_CONTAINER) -> str:
    """按主体键与任务类型拼串行键"""
    principal = PrincipalDTO(
        platform=PlatformCode("tg"), container=container, user=UserId(user)
    )
    return f"{principal.dotted}.demo.chat"


class TestTaskService(unittest.IsolatedAsyncioTestCase):
    """按串排队与派发"""

    async def asyncSetUp(self) -> None:
        self.faults: list[tuple[TaskItem, Exception]] = []
        self.ledger = _StubLedger()

    def _service(self, handlers: dict[str, object], **kwargs: int) -> _TaskService:
        """把类型到处理函数的映射交进服务，报错全部收进本用例"""
        declared = [
            QueuedAction(kind=kind, run=run)  # type: ignore[arg-type]
            for kind, run in handlers.items()
        ]
        return _TaskService(
            declared,
            ledger=self.ledger,
            on_fault=lambda item, e: self.faults.append((item, e)),
            **kwargs,
        )

    async def _finish(self, service: _TaskService) -> None:
        """等所有在跑的消费协程收工"""
        await asyncio.gather(*list(service._runners.values()))

    async def test_dispatch_follows_arrival(self) -> None:
        gate = asyncio.Event()
        order: list[str] = []

        async def run(ctx: HandlerContext) -> None:
            order.append(ctx.event.content.text)
            await gate.wait()

        service = self._service({"demo.chat": run})
        await service.enqueue(_item("111", text="一"))
        for _ in range(5):
            await asyncio.sleep(0)
        self.assertEqual(order, ["一"])

        await service.enqueue(_item("111", text="二"))
        await service.enqueue(_item("111", text="三"))

        gate.set()
        await self._finish(service)
        self.assertEqual(order, ["一", "二", "三"])

    async def test_runner_released_when_queue_drains(self) -> None:
        async def run(ctx: HandlerContext) -> None:
            return None

        service = self._service({"demo.chat": run})
        await service.enqueue(_item("111"))
        await self._finish(service)

        self.assertEqual(service._runners, {})

    async def test_fault_does_not_stop_the_rest(self) -> None:
        order: list[str] = []

        async def run(ctx: HandlerContext) -> None:
            text = ctx.event.content.text
            if text == "一":
                raise RuntimeError("炸了")
            order.append(text)

        service = self._service({"demo.chat": run})
        await service.enqueue(_item("111", text="一"))
        await service.enqueue(_item("111", text="二"))
        await self._finish(service)

        self.assertEqual(len(self.faults), 1)
        self.assertEqual(order, ["二"])
        self.assertEqual(
            self.ledger.calls,
            ["enqueue", "enqueue", "begin", "settle:failed", "begin", "settle:ok"],
        )

    async def test_missing_handler_reports_and_moves_on(self) -> None:
        service = self._service({})
        await service.enqueue(_item("111"))
        await self._finish(service)

        self.assertIsInstance(self.faults[0][1], LookupError)
        self.assertEqual(service._runners, {})
        self.assertEqual(self.ledger.calls, ["enqueue", "settle:failed"])

    async def test_gate_serializes_across_containers(self) -> None:
        inflight = 0
        peak = 0
        done: list[str] = []

        async def run(ctx: HandlerContext) -> None:
            nonlocal inflight, peak
            inflight += 1
            peak = max(peak, inflight)
            await asyncio.sleep(0.01)
            inflight -= 1
            done.append(str(ctx.event.principal.user))

        service = self._service({"demo.chat": run}, max_concurrency=1)
        await service.enqueue(_item("111"))
        await service.enqueue(_item("222", container=_OTHER_CONTAINER))
        await self._finish(service)

        self.assertEqual(peak, 1)
        self.assertEqual(sorted(done), ["111", "222"])

    async def test_new_item_restarts_finished_runner(self) -> None:
        order: list[str] = []

        async def run(ctx: HandlerContext) -> None:
            order.append(str(ctx.event.principal.user))

        service = self._service({"demo.chat": run})
        await service.enqueue(_item("111"))
        await self._finish(service)
        await service.enqueue(_item("222"))
        await self._finish(service)

        self.assertEqual(order, ["111", "222"])

    async def test_same_kind_keeps_first_handler(self) -> None:
        order: list[str] = []

        async def first(ctx: HandlerContext) -> None:
            order.append("first")

        async def second(ctx: HandlerContext) -> None:
            order.append("second")

        service = _TaskService(
            [
                QueuedAction(kind="demo.chat", run=first),
                QueuedAction(kind="demo.chat", run=second),
            ],
            ledger=self.ledger,
            on_fault=lambda item, e: self.faults.append((item, e)),
        )
        await service.enqueue(_item("111"))
        await self._finish(service)

        self.assertEqual(order, ["first"])

    async def test_release_drops_rows_and_runners(self) -> None:
        gate = asyncio.Event()
        order: list[str] = []

        async def run(ctx: HandlerContext) -> None:
            order.append(str(ctx.event.principal.user))
            await gate.wait()

        service = self._service({"demo.chat": run})
        await service.enqueue(_item("111"))
        for _ in range(5):
            await asyncio.sleep(0)
        await service.enqueue(_item("222"))
        await service.enqueue(_item("333", container=_OTHER_CONTAINER))

        await service.release()

        self.assertEqual(service._runners, {})
        self.assertEqual(service.size(_serial("111")), 0)
        self.assertEqual(order, ["111"])
        self.assertEqual(self.faults, [])
        self.assertIn("reset", self.ledger.calls)

    async def test_enqueue_after_release_starts_new_runner(self) -> None:
        order: list[str] = []

        async def run(ctx: HandlerContext) -> None:
            order.append(str(ctx.event.principal.user))

        service = self._service({"demo.chat": run})
        await service.enqueue(_item("111"))
        await self._finish(service)
        await service.enqueue(_item("222"))
        await service.release()
        self.assertEqual(order, ["111"])

        await service.enqueue(_item("333"))
        await self._finish(service)

        self.assertEqual(order, ["111", "333"])


if __name__ == "__main__":
    unittest.main()
