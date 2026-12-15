"""热队列测试

- 出队按到达序取最靠前的一条
- 同一串按人按命令排队，不同串互不影响
- 串排空即释放该串的键
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.contracts import HandlerContext, InteractionPort, TaskItem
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
from services.tasks._queue import HotQueue

_GROUP_CONTAINER = ContainerCode("g100123")
_OTHER_CONTAINER = ContainerCode("g999")


class _NullPort(InteractionPort):
    """入队路径用的占位端口"""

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


def _ctx(
    user: str,
    container: ContainerCode = _GROUP_CONTAINER,
    text: str = "说一句",
) -> HandlerContext:
    """构造一条入站事件的处理上下文"""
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
        scope=ChatScope.GROUP if container.startswith("g") else ChatScope.PRIVATE,
    )
    return HandlerContext(event=event, interaction=_NullPort())


def _item(
    user: str,
    container: ContainerCode = _GROUP_CONTAINER,
    text: str = "说一句",
) -> TaskItem:
    """构造一条排队项"""
    ctx = _ctx(user, container, text)
    return TaskItem(
        principal_key=ctx.event.principal.dotted,
        kind="demo.chat",
        ctx=ctx,
    )


def _serial(user: str, container: ContainerCode = _GROUP_CONTAINER) -> str:
    """按主体键与任务类型拼串行键"""
    principal = PrincipalDTO(
        platform=PlatformCode("tg"), container=container, user=UserId(user)
    )
    return f"{principal.dotted}.demo.chat"


class TestHotQueue(unittest.IsolatedAsyncioTestCase):
    """串行排队"""

    async def asyncSetUp(self) -> None:
        self.queue = HotQueue()

    async def test_push_counts_by_serial(self) -> None:
        await self.queue.push(_item("111", text="一"))
        await self.queue.push(_item("111", text="二"))

        self.assertEqual(self.queue.size(_serial("111")), 2)

    async def test_pop_takes_arrival_order(self) -> None:
        items = [_item("111", text=text) for text in ("一", "二", "三")]
        for item in items:
            await self.queue.push(item)

        for expected in items:
            self.assertIs(await self.queue.pop_next(_serial("111")), expected)

    async def test_empty_serial_yields_none(self) -> None:
        self.assertIsNone(await self.queue.pop_next(_serial("111")))
        self.assertEqual(self.queue.size(_serial("111")), 0)

    async def test_drained_serial_releases_keys(self) -> None:
        item = _item("111")
        await self.queue.push(item)
        await self.queue.pop_next(_serial("111"))

        self.assertEqual(self.queue._by_serial, {})

        await self.queue.push(item)
        self.assertEqual(self.queue.size(_serial("111")), 1)

    async def test_serials_do_not_share_rows(self) -> None:
        await self.queue.push(_item("111"))
        await self.queue.push(_item("222", container=_OTHER_CONTAINER))

        self.assertEqual(self.queue.size(_serial("111")), 1)
        self.assertEqual(self.queue.size(_serial("222", _OTHER_CONTAINER)), 1)

    async def test_discard_all_drops_every_serial(self) -> None:
        await self.queue.push(_item("111"))
        await self.queue.push(_item("222", container=_OTHER_CONTAINER))

        self.assertEqual(await self.queue.discard_all(), 2)
        self.assertEqual(self.queue.size(_serial("111")), 0)
        self.assertEqual(self.queue.size(_serial("222", _OTHER_CONTAINER)), 0)


if __name__ == "__main__":
    unittest.main()
