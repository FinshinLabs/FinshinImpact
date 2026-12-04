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

from ._config import (
    CHECK_INTERVAL_ITEM as _CHECK_INTERVAL_ITEM,
    CONFIG_SOURCE as _CONFIG_SOURCE,
    MODEL_ITEM as _MODEL_ITEM,
    PERSONA_ITEM as _PERSONA_ITEM,
    RECORD_KEEP_ITEM as _RECORD_KEEP_ITEM,
    AIConfig as _AIConfig,
)
from .core import (
    bind_cache as _bind_cache,
    purge_on_persona_changed as _purge_on_persona_changed,
)
from . import _commands as _commands, _triggers as _triggers
from .services import (
    chat_task_handler as _chat_task_handler,
    cleanup_loop as _cleanup_loop,
    report_lost_tasks as _report_lost_tasks,
    wake_cleanup as _wake_cleanup,
)


async def _start(config: _AIConfig, event: MomentEvent) -> None:
    """补发停机交代"""
    await _report_lost_tasks(config, event)


class AIPlugin(BasePlugin):
    """对话与记忆命令及清理循环"""

    def __init__(self) -> None:
        self._config: _AIConfig | None = None

    def bind_config(self, view: SourceConfig) -> None:
        """收下当前来源视图，重绑时保持原配置对象"""
        if self._config is None:
            self._config = _AIConfig(view)
        else:
            self._config.bind(view)
        _bind_cache(self._config.cache_file)

    def contract(self) -> PluginContract:
        """插件能力与配置来源声明"""
        if self._config is None:
            raise RuntimeError("AI 插件配置视图未绑定")
        config = self._config
        return PluginContract(
            source=_CONFIG_SOURCE,
            routes=(*_commands.get_routes(config), *_triggers.get_routes(config)),
            loops=(partial(_cleanup_loop, config),),
            actions=(_chat_task_handler(config),),
            subscriptions=(
                EventSubscription(Moment.ENGINE_STARTING, (), partial(_start, config)),
                EventSubscription(
                    Moment.CONFIG_APPLIED,
                    (_PERSONA_ITEM,),
                    partial(_purge_on_persona_changed, config),
                ),
                EventSubscription(
                    Moment.CONFIG_APPLIED,
                    (_MODEL_ITEM, _RECORD_KEEP_ITEM, _CHECK_INTERVAL_ITEM),
                    partial(_wake_cleanup, config),
                ),
            ),
        )
