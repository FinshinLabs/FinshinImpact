"""导入帮助模块用例的启用清单绑定

- 交的是取值函数，绑定本身不读盘，读盘发生在帮助模块导入那一刻
"""

from finshin_sdk import bind_plugin_catalog
from utils.plugin import instance_enabled_manifests


def bind_test_catalog() -> None:
    """把取启用清单的函数绑到接口包"""
    bind_plugin_catalog(instance_enabled_manifests)
