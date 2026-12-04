"""控制器基类

- 按钮绑定契约与执行入口
"""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, ClassVar

from skin.messages import ToolbarKey
from utils.logger import get_logger

from ._decorator import gui_guard

if TYPE_CHECKING:
    from .._main_window import BotGUI


class BaseController(ABC):
    """控制器基类

    - 统一 GUI 引用与日志注入
    - 强制子类声明按钮契约
    """

    # LOGGER_NAME 缺失在实例化时即报错，BTN_KEY 在取按钮 ID 时才报错
    LOGGER_NAME: ClassVar[str]
    BTN_KEY: ClassVar[ToolbarKey]  # 按钮标识（如 ToolbarKey.CLEAR，自动拼成 btn_clear）

    @abstractmethod
    def _execute(self) -> None:
        """业务逻辑入口

        - 未实现时实例化抛 TypeError
        """

    def __init__(self, gui_ref: "BotGUI") -> None:
        self.gui = gui_ref
        self.logger = get_logger(self.LOGGER_NAME)

    @property
    def btn_id(self) -> str:
        """完整按钮 ID"""
        return f"btn_{self.BTN_KEY}"

    @gui_guard
    def execute(self) -> None:
        """业务执行入口"""
        # 异常由装饰器拦截并记日志，防 GUI 线程卡死
        self._execute()
