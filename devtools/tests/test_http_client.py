"""HTTP 客户端建连与异常翻译的单元测试

- 建客户端不读环境里的代理表与绕过表
- 请求侧超时与连接错转成接口包异常
- 状态码异常转成接口包异常时带出归类原因
"""

import asyncio
import os
import sys
import unittest
from contextlib import asynccontextmanager
from pathlib import Path
from unittest.mock import patch

import httpx

SRC_DIR = Path(__file__).resolve().parents[2] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from exceptions import describe_error
from finshin_sdk.exceptions import (
    ConnectionFailedError,
    HTTPStatusError,
    RequestTimeoutError,
)
from utils.network._client import BaseClient

# 绕过表里的 IPv6 写法是这条用例的触发条件，删掉即测不到东西
_ENV_PROXY = {"NO_PROXY": "localhost,[::1],::1", "HTTPS_PROXY": "http://127.0.0.1:8"}


class _BrokenStream(httpx.AsyncByteStream):
    """一读即抛指定异常的字节流；用例传 ReadTimeout 复现读流阶段超时"""

    def __init__(self, error: Exception) -> None:
        self._error = error

    async def __aiter__(self):  # type: ignore[override]
        raise self._error
        yield b""  # 仅为成为异步生成器

    async def aclose(self) -> None:
        pass


class ProxySourceCase(unittest.TestCase):
    """代理只由参数注入"""

    def test_client_builds_without_reading_env(self) -> None:
        """环境里的代理表再怪也建得起客户端

        - 这条红了说明建客户端又去读环境了
        """

        async def build() -> None:
            async with BaseClient._create_client(base_url="https://example.invalid"):
                pass

        with patch.dict(os.environ, _ENV_PROXY, clear=False):
            asyncio.run(build())


class RequestTranslationCase(unittest.TestCase):
    """请求侧异常经共享助手翻译"""

    def _client_raising(self, error: Exception) -> httpx.AsyncClient:
        """建一只一发请求就抛指定异常的客户端"""

        def handler(request: httpx.Request) -> httpx.Response:
            raise error

        return httpx.AsyncClient(transport=httpx.MockTransport(handler))

    def _request_and_catch(self, error: Exception) -> BaseException:
        """跑一次请求，交出翻译后的异常"""

        async def run() -> BaseException:
            client = self._client_raising(error)
            async with client:
                with self.assertRaises(Exception) as ctx:
                    await BaseClient._send_request(
                        client, "GET", "https://example.invalid/x"
                    )
                return ctx.exception

        return asyncio.run(run())

    def test_timeout_becomes_request_timeout(self) -> None:
        """超时转成 RequestTimeoutError"""
        error = self._request_and_catch(httpx.ReadTimeout("slow"))
        self.assertIsInstance(error, RequestTimeoutError)

    def test_connect_error_becomes_connection_failed(self) -> None:
        """连接错转成 ConnectionFailedError"""
        error = self._request_and_catch(httpx.ConnectError("no route"))
        self.assertIsInstance(error, ConnectionFailedError)


class StreamTranslationCase(unittest.TestCase):
    """三段超时与连接错的翻译同普通 POST 口径"""

    def _run_stream(self, handler) -> BaseException | None:
        """把客户端换成 MockTransport 跑一次流式请求，交出翻译后的异常"""

        @asynccontextmanager
        async def fake_create_client(*args, **kwargs):
            client = httpx.AsyncClient(
                transport=httpx.MockTransport(handler),
                base_url=kwargs.get("base_url", ""),
            )
            try:
                yield client
            finally:
                await client.aclose()

        async def run() -> BaseException | None:
            async def consume() -> None:
                async for _ in BaseClient.stream_post(
                    base_url="https://example.invalid",
                    request_path="/x",
                    payload={},
                ):
                    pass

            with patch.object(BaseClient, "_create_client", fake_create_client):
                try:
                    await consume()
                except BaseException as e:
                    return e
                return None

        return asyncio.run(run())

    def test_connect_stage_timeout(self) -> None:
        """建连阶段超时转成 RequestTimeoutError"""

        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectTimeout("slow")

        self.assertIsInstance(self._run_stream(handler), RequestTimeoutError)

    def test_header_stage_timeout(self) -> None:
        """等响应头阶段超时转成 RequestTimeoutError"""

        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ReadTimeout("slow")

        self.assertIsInstance(self._run_stream(handler), RequestTimeoutError)

    def test_stream_read_timeout(self) -> None:
        """读流阶段超时转成 RequestTimeoutError"""

        def handler(request: httpx.Request) -> httpx.Response:
            return httpx.Response(200, stream=_BrokenStream(httpx.ReadTimeout("slow")))

        self.assertIsInstance(self._run_stream(handler), RequestTimeoutError)

    def test_connect_error_becomes_connection_failed(self) -> None:
        """连接错转成 ConnectionFailedError"""

        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("no route")

        self.assertIsInstance(self._run_stream(handler), ConnectionFailedError)


class StatusErrorCase(unittest.TestCase):
    """状态码异常经抛出点带出原因"""

    def test_deal_with_exception_carries_cause(self) -> None:
        """状态码异常转出来时 cause 与原因句都在

        - 这条红了说明抛出点漏传 cause，原因句会静默丢失
        """
        response = httpx.Response(
            404,
            text="<html>页面不存在</html>",
            request=httpx.Request("GET", "https://github.invalid/x"),
        )
        with self.assertRaises(HTTPStatusError) as ctx:
            BaseClient._deal_with_exception(response)
        self.assertTrue(ctx.exception.cause)
        self.assertIn("GitHub 上没找到那份内容", describe_error(ctx.exception))


if __name__ == "__main__":
    unittest.main()
