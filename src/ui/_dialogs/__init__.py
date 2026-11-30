"""弹窗子包门面

- 代发提示、等待、关闭确认与配置、检查、断连、版本变化、文件对账各类业务弹窗
- 代发自家两窗之间的常驻浮顶件
- 代发常驻检查窗的取用与判空
"""

from ._check import (
    CheckDialog as CheckDialog,
    Round as Round,
    current_check_window as current_check_window,
    open_check_window as open_check_window,
)
from ._file import (
    FileResolveDialog as FileResolveDialog,
    FileSyncDialog as FileSyncDialog,
)
from ._link import LinkDialog as LinkDialog
from ._notice import NoticeDialog as NoticeDialog
from ._release_notes import ReleaseNotesDialog as ReleaseNotesDialog
from ._restart import (
    close_restart_wait as close_restart_wait,
    finish_restart_wait as finish_restart_wait,
    show_restart_wait as show_restart_wait,
)
from ._settings import (
    ChangeConfirmDialog as ChangeConfirmDialog,
    ConfigMode as ConfigMode,
    SettingsDialog as SettingsDialog,
)
from ._shutdown import ShutdownDialog as ShutdownDialog
from ._wait import WaitDialog as WaitDialog
