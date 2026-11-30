"""AI 路由门面

- 交出全部业务路由的有序清单
"""

from finshin_sdk.contracts import MessageRoute

from .._config import AIConfig as _AIConfig
from . import _ai_chat, _history


def get_routes(config: _AIConfig) -> tuple[MessageRoute, ...]:
    """按优先级拼出路由清单

    - 子路由按匹配优先级拼成清单，对话判定在最后
    """
    return (*_history.get_routes(config), *_ai_chat.get_routes(config))
