"""控制器门面

- 代发控制器装配入口
"""

from collections.abc import Callable
from typing import TYPE_CHECKING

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


# 只收 GUI 引用的控制器类，统一遍历实例化
_CONTROLLER_CLASSES = (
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

    - 诊断控制器另收探测流程，不进统一遍历
    """
    # 诊断轮要跑平台探测，流程由上层交进来，视图层不直连适配层
    instances: list[BaseController] = [_DiagnoseController(gui_ref, flow=diagnose_flow)]
    instances.extend(cls(gui_ref) for cls in _CONTROLLER_CLASSES)

    # 提取契约并打包
    controllers = [(instance.btn_id, instance.execute) for instance in instances]

    return controllers, instances
