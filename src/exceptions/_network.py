"""网络异常文案表

- 定义 HTTP 请求细分异常到文案的映射
"""

from finshin_sdk.exceptions import (
    ConnectionFailedError,
    HTTPBodyError,
    HTTPStatusError,
    RequestTimeoutError,
)

NETWORK_MAP = {
    RequestTimeoutError: "请求超时",
    ConnectionFailedError: "连接失败",
    HTTPStatusError: "HTTP 状态码：{status_code}{cause}",
    HTTPBodyError: "接口返回的内容不是预期的格式",
}
