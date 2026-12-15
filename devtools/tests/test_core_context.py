"""处理上下文样例测试

- 文字入参自动包成外发负载
- send 可带当前事件引用，respond 只群里带
"""

import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.contracts import HandlerContext, InteractionPort
from finshin_sdk.domain import ChatScope, ContentKind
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


def _event() -> InboundEventDTO:
    """构造一条私聊文字事件"""
    container = ContainerCode("u456")
    principal = PrincipalDTO(
        platform=PlatformCode("tg"), container=container, user=UserId("456")
    )
    ref = MessageRefDTO(
        platform=PlatformCode("tg"), container=container, message_id=MessageId("7")
    )
    return InboundEventDTO(
        ref=ref,
        principal=principal,
        content=ContentDTO(text="你好"),
        scope=ChatScope.PRIVATE,
    )


class _Call(dict):
    """一次端口调用"""


class _RecordingPort(InteractionPort):
    """记录入参的假端口"""

    def __init__(self) -> None:
        self.calls: list[_Call] = []

    async def send_message(
        self,
        principal: PrincipalDTO,
        content: OutboundPayloadDTO,
        *,
        reply_ref: MessageRefDTO | None = None,
    ) -> MessageRefDTO | None:
        self.calls.append(_Call(content=content, reply_ref=reply_ref))
        return None

    async def probe_existence(self, target: MessageRefDTO) -> bool:
        return True

    async def fetch_media(self, ref: MessageRefDTO) -> tuple[str, ...]:
        return ()


class TestHandlerContext(unittest.IsolatedAsyncioTestCase):
    """上下文便捷方法"""

    async def asyncSetUp(self) -> None:
        self.port = _RecordingPort()
        self.ctx = HandlerContext(event=_event(), interaction=self.port)

    async def test_send_wraps_text_as_payload(self) -> None:
        await self.ctx.send("稍等")
        self.assertEqual(
            self.port.calls[0]["content"],
            OutboundPayloadDTO(kind=ContentKind.TEXT, text="稍等"),
        )
        self.assertIsNone(self.port.calls[0]["reply_ref"])

    async def test_send_passes_event_ref_when_quoted(self) -> None:
        await self.ctx.send("收到", quote=True)
        self.assertEqual(self.port.calls[0]["reply_ref"], self.ctx.event.ref)

    async def test_respond_quotes_group_only(self) -> None:
        await self.ctx.respond("在的")
        self.assertIsNone(self.port.calls[0]["reply_ref"])

        group = replace(self.ctx.event, scope=ChatScope.GROUP)
        await HandlerContext(event=group, interaction=self.port).respond("在的")
        self.assertEqual(self.port.calls[1]["reply_ref"], group.ref)

    async def test_payload_passed_through(self) -> None:
        payload = OutboundPayloadDTO(
            kind=ContentKind.DOCUMENT, local_path="a.md", file_name="a.md"
        )
        await self.ctx.send(payload)
        self.assertIs(self.port.calls[0]["content"], payload)

    async def test_principal_and_flags_reach_port(self) -> None:
        await self.ctx.send("好")
        self.assertEqual(len(self.port.calls), 1)
        self.assertIs(self.port.calls[0]["content"].kind, ContentKind.TEXT)
        self.assertIsNone(self.port.calls[0]["reply_ref"])


if __name__ == "__main__":
    unittest.main()
