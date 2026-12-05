"""插件交出的可调用件兜底

- 路由谓词与处理函数：逻辑错记完吞掉，网络错记完上抛
- 常驻循环：出错记完即结束该协程，不重抛也不自动重启
- 时机协程：一律记完上抛，由派发侧决定是否弹配置失败
"""

import functools
from collections.abc import Awaitable, Callable
from dataclasses import replace
from typing import Any, cast

from finshin_sdk.contracts import (
    BackgroundLoop,
    EventSubscription,
    MessageRoute,
    MomentRun,
    RouteMatcher,
)
from finshin_sdk.exceptions import ConnectivityError, NetworkError

from ..error_guard import guard
from ..logger import get_logger

_logger = get_logger("Plugin")


def _report_plugin_error(exc: Exception, stage: str) -> None:
    """插件交出的可调用件出错记录

    - 只落日志，不外弹
    """
    _logger.send_error(f"{stage}出错", exc)


def _is_bad_link(exc: Exception) -> bool:
    """连接与网络错算可恢复，其余一律算逻辑错

    - 插件自带的网络异常须翻成 SDK 那两类才享受上抛语义
    """
    return isinstance(exc, (ConnectivityError, NetworkError))


def _guarded_predicate(predicate: RouteMatcher, plugin: str) -> RouteMatcher:
    """给路由谓词包一层兜底

    - 逻辑错记完归一为 False，这条消息不接管
    - 网络错记完继续上抛，交给平台层
    """
    guarded = guard(
        f"插件 {plugin} 的谓词",
        _report_plugin_error,
        catch_all=True,
        reraise_if=_is_bad_link,
    )(predicate)

    @functools.wraps(predicate)
    async def wrapper(*args: Any, **kwargs: Any) -> bool:
        return bool(await guarded(*args, **kwargs))

    return wrapper


def _guarded_handler(
    handler: Callable[..., Awaitable[None]], plugin: str
) -> Callable[..., Awaitable[None]]:
    """给路由处理函数包一层兜底

    - 逻辑错记完即吞，不给用户回话
    - 网络错记完继续上抛，交给平台层
    """
    return guard(
        f"插件 {plugin} 的路由",
        _report_plugin_error,
        catch_all=True,
        reraise_if=_is_bad_link,
    )(handler)


def guarded_routes(
    routes: tuple[MessageRoute, ...], plugin: str
) -> tuple[MessageRoute, ...]:
    """逐条路由换掉谓词与处理函数

    - 在声明档位校验之后跑，命令名与守卫记号经 wraps 原样保留
    """
    return tuple(
        replace(
            route,
            predicate=_guarded_predicate(route.predicate, plugin),
            handler=_guarded_handler(route.handler, plugin),
        )
        for route in routes
    )


def guarded_loop(loop: BackgroundLoop, plugin: str) -> BackgroundLoop:
    """给常驻循环包一层兜底

    - 出错记完即结束该协程，不重抛也不自动重启
    """
    return cast(
        "BackgroundLoop",
        guard(
            f"插件 {plugin} 的常驻循环",
            _report_plugin_error,
            catch_all=True,
        )(loop),
    )


def guarded_subscription(
    subscription: EventSubscription, plugin: str
) -> EventSubscription:
    """给插件交出的时机协程包一层兜底

    - 一律记完上抛，由派发侧据返回值决定是否弹配置失败
    """
    guarded = guard(
        f"插件 {plugin} 在时机 {subscription.moment}",
        _report_plugin_error,
        catch_all=True,
        reraise=True,
    )(subscription.run)
    return replace(subscription, run=cast("MomentRun", guarded))
