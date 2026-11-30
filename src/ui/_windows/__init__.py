"""主窗与控制器门面

- 代发主窗装配入口、主窗口与控制器
"""

from ._assembly import create_gui as create_gui
from ._controllers import (
    BaseController as BaseController,
    SettingsController as SettingsController,
    ShutdownController as ShutdownController,
)
from ._main_window import BotGUI as BotGUI
