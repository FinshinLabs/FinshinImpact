"""控制器门面

- 代发控制器装配入口
"""

from collections.abc import Callable
from typing import TYPE_CHECKING, cast

from ._base import BaseController as BaseController
from ._dashboard import DashboardController as _DashboardController
from ._diagnose import (
    DiagnoseController as _DiagnoseController,
    DiagnoseFlow as DiagnoseFlow,
)
from ._release_notes import ReleaseNotesController as _ReleaseNotesController
from ._settings import SettingsController as SettingsController
from ._shutdown import ShutdownController as ShutdownController
from ._system import LogsController as _LogsController

if TYPE_CHECKING:
    from .._main_window import BotGUI as _BotGUI


# 控制器类名册统一遍历，诊断轮另收流程在循环内特判
_CONTROLLER_CLASSES = (
    _DiagnoseController,
    _DashboardController,
    _LogsController,
    SettingsController,
    ShutdownController,
    _ReleaseNotesController,
)


def build_controllers(
    gui_ref: "_BotGUI", diagnose_flow: DiagnoseFlow
) -> tuple[list[tuple[str, Callable]], list[BaseController]]:
    """实例化并打包控制器

    - 诊断轮另收探测流程，其余按名册顺序实例化
    """
    instances: list[BaseController] = []
    for cls in _CONTROLLER_CLASSES:
        # 诊断轮要跑平台探测，流程由上层交进来，视图层不直连适配层
        if cls is _DiagnoseController:
            instances.append(cls(gui_ref, flow=diagnose_flow))
        else:
            constructor = cast("Callable[[_BotGUI], BaseController]", cls)
            instances.append(constructor(gui_ref))

    # 提取契约并打包
    controllers = [(instance.btn_id, instance.execute) for instance in instances]

    return controllers, instances
