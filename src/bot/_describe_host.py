"""宿主报错文案"""

from exceptions import describe_error
from finshin_sdk import bind_describe


def bind_plugin_describe() -> None:
    """把报错文案交给接口包"""
    bind_describe(describe_error)
