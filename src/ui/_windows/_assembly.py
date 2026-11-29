"""主窗装配

- 建主窗口并挂载日志面板与断连计时观察器
- 按按钮契约装配控制器
"""

from skin.messages import (
    MiscMessage,
    ToolbarKey,
)
from skin.qss import build_global_qss
from skin.theme import BODY, FONT, WINDOW
from utils.logger import GUI_FORMATTER

from ._controllers import BaseController, DiagnoseFlow, build_controllers
from ._link_watcher import LinkWatcher
from ._main_window import BotGUI


def create_gui(
    diagnose_flow: DiagnoseFlow,
) -> tuple[BotGUI, dict[ToolbarKey, BaseController]]:
    """创建并装配 BotGUI 实例"""
    botgui = BotGUI(
        qss=build_global_qss(),
        buttons=MiscMessage.TOOLBAR_BUTTONS,
        configs=(FONT, WINDOW, BODY),
        formatter=GUI_FORMATTER,
    )

    # 打包业务控制器
    controllers, instances = build_controllers(botgui, diagnose_flow)

    botgui.set_action_map(dict(controllers))
    botgui.set_logger_handler()
    LinkWatcher(botgui).start()

    instance_map = {inst.BTN_KEY: inst for inst in instances}

    return botgui, instance_map
