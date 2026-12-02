"""宿主网络客户端"""

from finshin_sdk import bind_network
from utils.network import BaseClient


def bind_plugin_network() -> None:
    """把通用 HTTP 客户端交给接口包"""
    bind_network(BaseClient())
