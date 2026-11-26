"""AI 插件门面

- 对话与记忆命令入口
- 声明随 Bot 起停的过期记录清理循环与问答动作
- 订阅引擎开跑与配置应用两个时机
- 交出本插件的来源声明与配置字段表
"""

from finshin_sdk.contracts import (
    BasePlugin,
    EventSubscription,
    Moment,
    PluginContract,
)
from finshin_sdk.domain.config import ConfigRef

from .config import CONFIG_SOURCE, PluginKeys, PluginSections
from .core import purge_on_identity_changed
from .handlers import get_routes
from .services import chat_task_handler, cleanup_loop, report_lost_tasks, wake_cleanup


class AIPlugin(BasePlugin):
    """对话与记忆命令及清理循环"""

    def contract(self) -> PluginContract:
        """插件能力与配置来源声明"""
        return PluginContract(
            source=CONFIG_SOURCE,
            routes=get_routes(),
            loops=(cleanup_loop,),
            actions=(chat_task_handler,),
            subscriptions=(
                EventSubscription(Moment.ENGINE_STARTING, (), report_lost_tasks),
                EventSubscription(
                    Moment.CONFIG_APPLIED,
                    (ConfigRef(PluginSections.CHORE, PluginKeys.OWNER),),
                    purge_on_identity_changed,
                ),
                EventSubscription(
                    Moment.CONFIG_APPLIED,
                    (
                        ConfigRef(PluginSections.DATA, PluginKeys.RECORD_KEEP),
                        ConfigRef(PluginSections.DATA, PluginKeys.WAITING),
                    ),
                    wake_cleanup,
                ),
            ),
        )
