"""引导期窗体门面

- 代发选实例、启动提示卡、提示弹窗、插件面板、平台组件面板与启动结算各入口
"""

from ._launch import show_launch_wait as show_launch_wait
from ._panel import (
    MODE_AUTO as MODE_AUTO,
    open_panel as open_panel,
)
from ._picker import pick_profile as pick_profile
from ._platform import open_platform_dialog as open_platform_dialog
from ._popup import show_popup as show_popup
from ._startup import settle_runtime as settle_runtime
