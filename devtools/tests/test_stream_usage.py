"""流式用量回读测试

- 末帧带的输入 token 读数写进读数容器
- 末帧不带读数即保持空值
- 读数帧不产出正文，正文帧照常拼全
- 端点读数与字符估并排记一行，没读数即不记
"""

import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from bundled.ai.core import _client
from bundled.ai.core._client import AIClient, StreamUsage
from bundled.ai.services import _worker
from finshin_sdk import LogLevel
from finshin_sdk.domain.ids import SessionKey
from finshin_sdk.exceptions import HTTPStatusError

_TURN = [{"role": "user", "content": "说一句"}]


def _sse(frames: list[dict[str, Any]]) -> list[str]:
    """把响应帧拼成 SSE 行"""
    lines = [f"data: {json.dumps(frame, ensure_ascii=False)}" for frame in frames]
    return lines + ["data: [DONE]"]


def _lines(lines: list[str]) -> object:
    """交出按行吐出 SSE 的流式替身"""

    async def _fake(*_args: object, **_kwargs: object):
        for line in lines:
            yield line

    return _fake


def _delta(text: str) -> dict[str, Any]:
    """构造一帧正文"""
    return {"choices": [{"delta": {"content": text}}]}


def _config() -> SimpleNamespace:
    """交出客户端组装请求体与鉴权头读到的那组配置"""
    return SimpleNamespace(
        model_name="模型",
        temperature=0.5,
        base_url="https://example.test/v1",
        request_path="/chat/completions",
        api_key="密钥串",
    )


async def _stream_text(lines: list[str], usage: StreamUsage) -> str:
    """按给定的 SSE 行跑一遍流式请求，交出拼全的正文"""
    cfg = _config()
    parts: list[str] = []
    network = SimpleNamespace(stream_post=_lines(lines))
    with patch.object(_client, "network_client", lambda: network):
        async for delta in AIClient.stream_chat(cfg, _TURN, usage):
            parts.append(delta.get("content", ""))
    return "".join(parts)


async def _collect_with_reading(
    reading: int | None,
) -> tuple[str, bool, list[str]]:
    """按给定的端点读数收全一轮应答，连同记下的日志一起交出"""
    logged: list[str] = []

    def _sink(
        source: str,
        level: LogLevel,
        msg: str,
        exc: BaseException | None,
    ) -> None:
        if level is LogLevel.DEBUG:
            logged.append(msg)

    async def _fake_stream(config: object, _msg: object, sink: StreamUsage):
        sink.prompt_tokens = reading
        yield {"content": "回话"}

    with (
        patch.object(_worker.AIClient, "stream_chat", _fake_stream),
        patch("finshin_sdk._log._sink", _sink),
    ):
        final_msg, has_error = await _worker._collect_reply(
            _TURN, SessionKey("tg.000000"), 3, _config()
        )
    return final_msg, has_error, logged


class TestStreamUsage(unittest.TestCase):
    def test_last_frame_reading_recorded(self) -> None:
        """末帧带回数即填入，不带回数即留空"""
        body = [_delta("你"), _delta("好")]
        cases = [
            (_sse(body), None),
            (_sse([*body, {"choices": [], "usage": {"prompt_tokens": 17}}]), 17),
        ]

        for lines, expected in cases:
            with self.subTest(期望读数=expected):
                usage = StreamUsage()

                self.assertEqual(asyncio.run(_stream_text(lines, usage)), "你好")
                self.assertEqual(usage.prompt_tokens, expected)

    def test_collect_reply_logs_usage_pair(self) -> None:
        """收全一轮应答把估算、条数与端点读数并排记一行，没读数即不记"""
        cases = [(42, ["tg.000000 上下文估算 3，1 条，端点报 42"]), (None, [])]

        for reading, expected in cases:
            with self.subTest(端点读数=reading):
                final_msg, has_error, logged = asyncio.run(
                    _collect_with_reading(reading)
                )

                self.assertEqual(final_msg, "回话")
                self.assertFalse(has_error)
                self.assertEqual(logged, expected)


class TestReasoningRetry(unittest.IsolatedAsyncioTestCase):
    """推理强度开关被拒后的重试"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._cache = Path(self._tmp.name) / "ai_no_reasoning.json"
        self._cache_patch = patch.object(_client, "_CACHE_FILE", self._cache)
        self._cache_patch.start()
        sink = patch("finshin_sdk._log._sink", lambda source, level, msg, exc: None)
        sink.start()
        self.addCleanup(sink.stop)
        _client._rejected_pairs = None

    def tearDown(self) -> None:
        self._cache_patch.stop()
        _client._rejected_pairs = None
        self._tmp.cleanup()

    async def _run_once(self, *errors: Exception) -> list[dict[str, Any]]:
        """跑一次非流式请求，按序抛给定的异常，交出每次请求体"""
        calls: list[dict[str, Any]] = []

        async def _fake(**kwargs: Any) -> dict[str, Any]:
            calls.append(dict(kwargs["payload"]))
            if len(calls) <= len(errors):
                raise errors[len(calls) - 1]
            return {}

        network = SimpleNamespace(post_json=_fake)
        with patch.object(_client, "network_client", lambda: network):
            await AIClient.probe(
                _TURN,
                1,
                base_url=_config().base_url,
                api_key=_config().api_key,
                model=_config().model_name,
            )
        return calls

    async def test_drops_field_and_remembers_after_success(self) -> None:
        """422 后去字段重试成功即记住这组接口与模型"""
        calls = await self._run_once(HTTPStatusError(422, "bad field"))

        self.assertIn("reasoning_effort", calls[0])
        self.assertNotIn("reasoning_effort", calls[1])
        self.assertEqual(
            _client._load_rejected(), {("https://example.test/v1", "模型")}
        )

        again = await self._run_once()
        self.assertNotIn("reasoning_effort", again[0])

    async def test_model_error_does_not_remember(self) -> None:
        """400 与推理强度无关时重试仍失败，不记住"""
        with self.assertRaises(HTTPStatusError):
            await self._run_once(
                HTTPStatusError(400, "model not found"),
                HTTPStatusError(400, "model not found"),
            )

        self.assertEqual(_client._load_rejected(), set())


class TestStreamErrorLog(unittest.IsolatedAsyncioTestCase):
    """流式失败记日志"""

    async def test_failure_logs_status_and_body(self) -> None:
        """状态码与正文一起写进日志，异常原样上抛"""
        logged: list[tuple[str, LogLevel, str]] = []

        def _sink(
            source: str,
            level: LogLevel,
            msg: str,
            exc: BaseException | None,
        ) -> None:
            logged.append((source, level, msg))

        async def _fail(*_args: Any, **_kwargs: Any):
            raise HTTPStatusError(401, '{"error": "bad key"}')
            yield {}

        network = SimpleNamespace(stream_post=_fail)
        with (
            patch.object(_client, "network_client", lambda: network),
            patch("finshin_sdk._log._sink", _sink),
        ):
            with self.assertRaises(HTTPStatusError):
                async for _ in AIClient.stream_chat(_config(), _TURN):
                    pass

        self.assertEqual(
            logged,
            [
                (
                    "Plg.AI.Client",
                    LogLevel.ERROR,
                    '流式请求失败：HTTP 401 {"error": "bad key"}',
                )
            ],
        )


if __name__ == "__main__":
    unittest.main()
