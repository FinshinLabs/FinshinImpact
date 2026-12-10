"""平台装配

- 取件、造运行时、挂消息与日志中间件、绑定宿主注入件整包、按启用序列注册插件
"""

from finshin_sdk import PlatformAssembly
from finshin_sdk.contracts import EventSubscription
from finshin_sdk.domain.ids import PlatformCode
from utils.config import SourceKind, source_identity
from utils.config_state import config_view
from utils.middleware import LoggingMiddleware
from utils.paths import MEDIA_DIR
from utils.plugin import register_plugins

from .._message_host import message_store
from .._plugin_hosts import bind_plugin_hosts
from .._retention import run_retention
from ._message_middleware import MessageMiddleware
from ._parts import parts_for


def assemble_platform(
    platform: PlatformCode, proxy: str | None
) -> tuple[PlatformAssembly, tuple[EventSubscription, ...]]:
    """装配一个平台的运行时、插件清单与时机订阅"""
    source = source_identity(SourceKind.ADAPTER, str(platform))
    view = config_view(source, proxy_provider=lambda: proxy)
    adapter = parts_for(platform).assemble(view, platform, MEDIA_DIR)
    adapter.attach_middleware(MessageMiddleware(message_store()))
    adapter.attach_middleware(LoggingMiddleware())
    bind_plugin_hosts()
    report, loops, actions, subscriptions = register_plugins(
        adapter.route_sink, adapter.router_builder
    )
    loops = (*loops, run_retention)
    return PlatformAssembly(adapter, report, loops, actions), subscriptions
