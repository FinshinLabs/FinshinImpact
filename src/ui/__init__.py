"""视图层门面

- 代发引导期窗体、生命周期件、信号桥与主窗装配
"""

import importlib
from typing import TYPE_CHECKING

_SYMBOL_MODULES = {
    "gui_bridge": "._bridge",
    "pick_profile": "._guide",
    "show_launch_wait": "._guide",
    "show_popup": "._guide",
    "open_panel": "._guide",
    "open_platform_dialog": "._guide",
    "MODE_AUTO": "._guide",
    "settle_runtime": "._guide",
    "ensure_app": "._lifecycle",
    "pump_events": "._lifecycle",
    "create_gui": "._windows",
    "BotGUI": "._windows",
    "BaseController": "._windows",
    "SettingsController": "._windows",
    "ShutdownController": "._windows",
}

if TYPE_CHECKING:
    from ._bridge import gui_bridge as gui_bridge
    from ._guide import (
        MODE_AUTO as MODE_AUTO,
        open_panel as open_panel,
        open_platform_dialog as open_platform_dialog,
        pick_profile as pick_profile,
        settle_runtime as settle_runtime,
        show_launch_wait as show_launch_wait,
        show_popup as show_popup,
    )
    from ._lifecycle import (
        ensure_app as ensure_app,
        pump_events as pump_events,
    )
    from ._windows import (
        BaseController as BaseController,
        BotGUI as BotGUI,
        SettingsController as SettingsController,
        ShutdownController as ShutdownController,
        create_gui as create_gui,
    )


def __getattr__(name: str) -> object:
    module_path = _SYMBOL_MODULES.get(name)
    if module_path is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = importlib.import_module(module_path, __name__)
    return getattr(module, name)
