"""HTTP 客户端建连与异常翻译的单元测试

- 建客户端不读环境里的代理表与绕过表
- 状态码异常转成接口包异常时带出归类原因
"""

import asyncio
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

SRC_DIR = Path(__file__).resolve().parents[2] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from exceptions import describe_error
from finshin_sdk.exceptions import HTTPStatusError
from utils.network._client import BaseClient

# 绕过表里的 IPv6 写法是这条用例的触发条件，删掉即测不到东西
_ENV_PROXY = {"NO_PROXY": "localhost,[::1],::1", "HTTPS_PROXY": "http://127.0.0.1:8"}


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
            BaseClient._deal_with_exception(response, "GET")
        self.assertTrue(ctx.exception.cause)
        self.assertIn("GitHub 上没找到那份内容", describe_error(ctx.exception))


if __name__ == "__main__":
    unittest.main()
