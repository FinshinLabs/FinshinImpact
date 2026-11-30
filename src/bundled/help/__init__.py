"""帮助插件门面

- 代发命令路由出口
- 声明引擎开跑前的备图订阅
"""

import asyncio

from finshin_sdk.contracts import (
    BasePlugin,
    EventSubscription,
    Moment,
    MomentEvent,
    PluginContract,
    SourceDeclaration,
)

from ._commands import ROUTES as _ROUTES
from ._services import prewarm as _prewarm


async def _prewarm_menu(event: MomentEvent) -> None:
    """引擎开跑前把帮助图画好"""
    # 画图是同步重活，交线程池防卡事件循环
    await asyncio.to_thread(_prewarm)


class HelpPlugin(BasePlugin):
    """帮助图与单命令用法出口"""

    def contract(self) -> PluginContract:
        """插件能力与配置来源声明"""
        return PluginContract(
            source=SourceDeclaration(title="帮助", sections=()),
            routes=_ROUTES,
            subscriptions=(
                EventSubscription(Moment.ENGINE_STARTING, (), _prewarm_menu),
            ),
        )
