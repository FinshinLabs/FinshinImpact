"""命令谓词的匹配形状测试

- 命令头与带其他开关的命令都算接管
- 带 -h 让给帮助，别的命令头不归本条
"""

import sys
import unittest
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from system.profile_env import set_profile

set_profile("tg.000000")

from catalog_bind import bind_test_catalog

bind_test_catalog()

from inbound_events import Chat as _Chat
from inbound_events import Msg as _Msg
from inbound_events import User as _User
from inbound_events import event as _event
from inbound_events import message

from finshin_sdk import CommandMatch
from finshin_sdk.contracts import HandlerContext
from finshin_sdk.dto import MessageRefDTO, OutboundPayloadDTO

_GROUP = _Chat(id=-100123, type="supergroup", title="测试群")
_PRIVATE = _Chat(id=456, type="private")
_USER = _User(id=456, full_name="三")
_BOT = _User(id=777, full_name="机器人", username="MyBot")


class _RecordingInteraction:
    """记录外发内容的假交互端口

    - 只实现 send_message
    """

    def __init__(self) -> None:
        self.sent: list[str] = []
        self.payloads: list[OutboundPayloadDTO] = []
        self.replies: list[MessageRefDTO | None] = []

    async def send_message(
        self,
        principal: Any,
        payload: OutboundPayloadDTO,
        *,
        reply_ref: MessageRefDTO | None = None,
    ) -> MessageRefDTO | None:
        self.sent.append(payload.text)
        self.payloads.append(payload)
        self.replies.append(reply_ref)
        return None


def _message(chat: _Chat = _GROUP, **fields: Any) -> _Msg:
    """构造一条消息，发言人默认是群友"""
    fields.setdefault("sender", _USER)
    return message(chat, **fields)


def _ctx(msg: _Msg) -> HandlerContext:
    """组一条带归一事件的上下文"""
    return HandlerContext(
        event=_event(msg, bot=_BOT), interaction=_RecordingInteraction()
    )


class TestCommandMatchYield(unittest.IsolatedAsyncioTestCase):
    """命令谓词的头匹配与 -h 让行"""

    async def _hit(self, name: str, text: str) -> bool:
        message = _message(chat=_PRIVATE, text=text)
        return await CommandMatch(name)(_ctx(message))

    async def test_command_shapes_take(self) -> None:
        """命令头与带其他开关的命令都算接管"""
        for text in ("/history", "/history -a"):
            with self.subTest(text=text):
                self.assertTrue(await self._hit("history", text))

    async def test_help_or_other_head_yields(self) -> None:
        """-h 让给帮助，别的命令头不归本条"""
        for text in ("/history -h", "/demo"):
            with self.subTest(text=text):
                self.assertFalse(await self._hit("history", text))
