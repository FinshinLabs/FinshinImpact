"""宿主注入件统一绑定入口"""

from ._access_host import bind_plugin_access
from ._catalog_host import bind_plugin_catalog
from ._paths_host import bind_plugin_paths


def bind_plugin_hosts() -> None:
    """把三张宿主实现交给接口包

    - 装配平台时会再绑一次
    """
    bind_plugin_access()
    bind_plugin_paths()
    bind_plugin_catalog()
