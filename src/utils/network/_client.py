"""HTTP 基类客户端

- 会话生命周期与 GET/POST 封装
- SSE 解析
"""

import json
from collections.abc import AsyncGenerator, Iterator
from contextlib import asynccontextmanager, contextmanager
from typing import Any, Literal

import httpx

from finshin_sdk.contracts import BaseClient as _SdkBaseClient
from finshin_sdk.exceptions import (
    ConnectionFailedError,
    HTTPBodyError,
    HTTPStatusError,
    RequestTimeoutError,
)

# 请求默认超时：读、写与连接池三档共用
_DEFAULT_TIMEOUT = 90.0
_CONNECT_TIMEOUT = 10.0

# GitHub 匿名额度：正文出现这些字样即按次数用完说
_LIMIT_MARKS = ("rate limit", "abuse detection")

# 认得出原因的那几个状态码
_LIMIT_CODES = (401, 403, 429)

_CAUSE_LIMITED = "（这台机器一小时内问 GitHub 的次数用完了，稍后再试）"
_CAUSE_MISSING = "（GitHub 上没找到那份内容）"


def _cause_of(status_code: int, msg: str) -> str:
    """按状态码与正文里的信号归类那一句原因"""
    if status_code == 404:
        return _CAUSE_MISSING
    if status_code in _LIMIT_CODES and any(
        mark in msg.lower() for mark in _LIMIT_MARKS
    ):
        return _CAUSE_LIMITED

    return ""


@contextmanager
def _network_errors() -> Iterator[None]:
    """请求侧网络异常统一翻译

    - 超时与连接错转成接口包异常
    """
    try:
        yield
    except httpx.TimeoutException as e:
        raise RequestTimeoutError() from e
    except httpx.ConnectError as e:
        raise ConnectionFailedError() from e


class BaseClient(_SdkBaseClient):
    """通用 HTTP 客户端基类"""

    @classmethod
    @asynccontextmanager
    async def _create_client(
        cls,
        base_url: str = "",
        headers: dict[str, Any] | None = None,
        timeout: float = _DEFAULT_TIMEOUT,
        connect_timeout: float = _CONNECT_TIMEOUT,
    ) -> AsyncGenerator[httpx.AsyncClient, None]:
        """创建异步客户端上下文管理器"""
        timeout_config = httpx.Timeout(
            connect=connect_timeout,
            read=timeout,
            write=timeout,
            pool=timeout,
        )

        client = httpx.AsyncClient(
            base_url=base_url,
            headers=headers,
            timeout=timeout_config,
            # 不吃环境里的代理表与 NO_PROXY，也不读 SSL_CERT_FILE 与 SSL_CERT_DIR
            trust_env=False,
        )
        try:
            yield client
        finally:
            await client.aclose()

    @staticmethod
    async def _send_request(
        client: httpx.AsyncClient,
        method: str,
        request_path: str,
        **kwargs: Any,
    ) -> httpx.Response:
        """发一次请求，超时与连接错转成接口包异常"""
        with _network_errors():
            return await client.request(method, request_path, **kwargs)

    @staticmethod
    def _deal_with_exception(response: httpx.Response) -> None:
        """把状态码异常转成接口包异常"""
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as e:
            raise HTTPStatusError(
                e.response.status_code,
                e.response.text,
                cause=_cause_of(e.response.status_code, e.response.text),
            ) from e

    @classmethod
    async def stream_post(
        cls,
        base_url: str = "",
        request_path: str = "",
        headers: dict[str, Any] | None = None,
        payload: Any = None,
        timeout: float = _DEFAULT_TIMEOUT,
    ) -> AsyncGenerator[str, None]:
        """流式 POST 请求

        - 网络异常转成接口包异常上抛
        """
        async with cls._create_client(
            base_url=base_url, headers=headers, timeout=timeout
        ) as client:
            with _network_errors():
                async with client.stream(
                    "POST", request_path, json=payload
                ) as response:
                    cls._deal_with_exception(response)

                    async for chunk in response.aiter_lines():
                        if chunk is not None:
                            yield chunk

    @classmethod
    async def post_json(
        cls,
        base_url: str = "",
        request_path: str = "",
        headers: dict[str, Any] | None = None,
        payload: Any = None,
        timeout: float = _DEFAULT_TIMEOUT,
        connect_timeout: float = _CONNECT_TIMEOUT,
    ) -> Any:
        """非流式 POST 请求

        - 网络与状态码异常各自转成接口包异常上抛
        """
        async with cls._create_client(
            base_url=base_url,
            headers=headers,
            timeout=timeout,
            connect_timeout=connect_timeout,
        ) as client:
            response = await cls._send_request(
                client, "POST", request_path, json=payload
            )
            cls._deal_with_exception(response)
            try:
                return response.json()
            except json.JSONDecodeError as e:
                raise HTTPBodyError(response.text) from e

    @classmethod
    async def get_content(
        cls,
        method: Literal["json", "text", "bytes"],
        base_url: str = "",
        request_path: str = "",
        headers: dict[str, Any] | None = None,
        timeout: float = _DEFAULT_TIMEOUT,
        connect_timeout: float = _CONNECT_TIMEOUT,
    ) -> dict[str, Any] | str | bytes | None:
        """GET 请求

        - 网络与状态码异常各自转成接口包异常上抛
        """
        async with cls._create_client(
            base_url=base_url,
            headers=headers,
            timeout=timeout,
            connect_timeout=connect_timeout,
        ) as client:
            response = await cls._send_request(client, "GET", request_path)
            cls._deal_with_exception(response)
            if method == "json":
                try:
                    return response.json()
                except json.JSONDecodeError as e:
                    raise HTTPBodyError(response.text) from e
            if method == "bytes":
                return response.content
            return response.text
