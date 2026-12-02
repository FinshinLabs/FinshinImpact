"""宿主注入件统一绑定入口"""

from ._access_host import bind_plugin_access
from ._catalog_host import bind_plugin_catalog
from ._describe_host import bind_plugin_describe
from ._network_host import bind_plugin_network
from ._paths_host import bind_plugin_paths
from ._task_queue_host import bind_plugin_task_queue


def bind_plugin_hosts() -> None:
    """把六只宿主注入件交给接口包

    - 插件装载前先绑一次，平台装配时再绑一次
    """
    bind_plugin_access()
    bind_plugin_paths()
    bind_plugin_catalog()
    bind_plugin_network()
    bind_plugin_task_queue()
    bind_plugin_describe()
