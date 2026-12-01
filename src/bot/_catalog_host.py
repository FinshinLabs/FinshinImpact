"""启用插件清单的实现"""

from finshin_sdk import bind_plugin_catalog as _bind_plugin_catalog
from utils.plugin import instance_enabled_manifests


def bind_plugin_catalog() -> None:
    """把取启用插件清单的函数交给接口包"""
    _bind_plugin_catalog(instance_enabled_manifests)
