"""平台装配

- 取件、造运行时、挂日志中间件、绑三只宿主注入件、按启用序列注册插件
"""

from finshin_sdk import PlatformAssembly
from finshin_sdk.contracts import EventSubscription
from finshin_sdk.domain.ids import PlatformCode
from utils.middleware import LoggingMiddleware
from utils.plugin import register_plugins

from .._plugin_hosts import bind_plugin_hosts
from ._parts import parts_for


def assemble_platform(
    platform: PlatformCode, token: str, proxy: str | None
) -> tuple[PlatformAssembly, tuple[EventSubscription, ...]]:
    """装配一个平台的运行时、插件清单与时机订阅"""
    adapter = parts_for(platform).assemble(token, proxy, platform)
    adapter.attach_middleware(LoggingMiddleware())
    bind_plugin_hosts()
    report, loops, actions, subscriptions = register_plugins(
        adapter.route_sink, adapter.router_builder
    )
    return PlatformAssembly(adapter, report, loops, actions), subscriptions
