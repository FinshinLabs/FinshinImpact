"""宿主注入件统一绑定入口"""

from exceptions import describe_error
from finshin_sdk import HostServices, bind_host_services
from finshin_sdk.contracts import BundledTools
from system.profile_env import ASSET_FONT_NAME, ASSETS_DIR
from utils.logger import public_log_sink
from utils.network import BaseClient, link_report
from utils.plugin import instance_enabled_manifests, set_bundled_tools

from ._access_host import grant_repository, owner_of
from ._message_host import message_store
from ._task_queue_host import HostTaskQueue


def bind_plugin_hosts() -> None:
    """把整包注入件交给接口包与装载侧

    - 插件装载前先绑一次，平台装配时再绑一次
    - 字体是全局资源，不随实例复制
    """
    bind_host_services(
        HostServices(
            logger=public_log_sink,
            owner_of=owner_of,
            grants=grant_repository(),
            catalog=instance_enabled_manifests,
            network=BaseClient(),
            task_queue=HostTaskQueue(),
            message_store=message_store(),
            describe=describe_error,
            on_link_failure=link_report.failed,
            on_link_recovery=link_report.recovered,
            font_file=ASSETS_DIR / ASSET_FONT_NAME,
        )
    )
    set_bundled_tools(BundledTools(grants=grant_repository()))
