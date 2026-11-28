"""AI 插件门面

- 对话与记忆命令入口
- 声明随 Bot 起停的过期记录清理循环与问答动作
- 订阅引擎开跑与配置应用两个时机
- 交出本插件的来源声明与配置字段表
"""

from functools import partial

from finshin_sdk.contracts import (
    BasePlugin,
    EventSubscription,
    Moment,
    MomentEvent,
    PluginContract,
    SourceConfig,
)

from .config import (
    CHECK_INTERVAL_ITEM,
    CONFIG_SOURCE,
    MODEL_ITEM,
    PERSONA_ITEM,
    RECORD_KEEP_ITEM,
    AIConfig,
)
from .core import purge_on_persona_changed
from .handlers import get_routes
from .services import chat_task_handler, cleanup_loop, report_lost_tasks, wake_cleanup


async def _start(config: AIConfig, event: MomentEvent) -> None:
    """补发停机交代"""
    await report_lost_tasks(config, event)


class AIPlugin(BasePlugin):
    """对话与记忆命令及清理循环"""

    def __init__(self) -> None:
        self._config: AIConfig | None = None

    def bind_config(self, view: SourceConfig) -> None:
        """收下当前来源视图，重绑时保持原配置对象"""
        if self._config is None:
            self._config = AIConfig(view)
        else:
            self._config.bind(view)

    def contract(self) -> PluginContract:
        """插件能力与配置来源声明"""
        if self._config is None:
            raise RuntimeError("AI 插件配置视图未绑定")
        config = self._config
        return PluginContract(
            source=CONFIG_SOURCE,
            routes=get_routes(config),
            loops=(partial(cleanup_loop, config),),
            actions=(chat_task_handler(config),),
            subscriptions=(
                EventSubscription(Moment.ENGINE_STARTING, (), partial(_start, config)),
                EventSubscription(
                    Moment.CONFIG_APPLIED,
                    (PERSONA_ITEM,),
                    partial(purge_on_persona_changed, config),
                ),
                EventSubscription(
                    Moment.CONFIG_APPLIED,
                    (MODEL_ITEM, RECORD_KEEP_ITEM, CHECK_INTERVAL_ITEM),
                    partial(wake_cleanup, config),
                ),
            ),
        )
