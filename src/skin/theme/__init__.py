"""主题门面

- 汇总调色板、核心、弹窗与引导令牌并实例化
- 导出全局单例
"""

from ._buttons import (
    ButtonSize as ButtonSize,
    ButtonStyle as ButtonStyle,
    button_object_name as button_object_name,
)
from ._dialogs import (
    ChangeDialogTheme as _ChangeDialogTheme,
    CheckDialogTheme as _CheckDialogTheme,
    FiveStateDialogTheme as FiveStateDialogTheme,
    LinkDialogTheme as _LinkDialogTheme,
    NoticeDialogTheme as _NoticeDialogTheme,
    PlatformDialogTheme as _PlatformDialogTheme,
    ReleaseNotesDialogTheme as _ReleaseNotesDialogTheme,
    ShutdownDialogTheme as _ShutdownDialogTheme,
    WaitDialogTheme as _WaitDialogTheme,
)
from ._global import (
    BodyTheme as BodyTheme,
    FontTheme as FontTheme,
    GlobalTheme as _GlobalTheme,
    ScrollbarTheme as _ScrollbarTheme,
    ToolbarTheme as _ToolbarTheme,
    WindowTheme as WindowTheme,
)
from ._guide import (
    FormTheme as _FormTheme,
    GuideFieldTheme as _GuideFieldTheme,
    LaunchTheme as _LaunchTheme,
    PanelTheme as _PanelTheme,
    PickerTheme as _PickerTheme,
)
from ._names import ObjectName as ObjectName
from ._palette import PALETTE as PALETTE
from ._settings import (
    SettingsDialogTheme as _SettingsDialogTheme,
    SettingsListTheme as _SettingsListTheme,
)

# 核心令牌
WINDOW = WindowTheme()
FONT = FontTheme()
GLOBAL = _GlobalTheme()
BODY = BodyTheme()
TOOLBAR = _ToolbarTheme()
SCROLLBAR = _ScrollbarTheme()

# 弹窗令牌
SETTINGS_DIALOG = _SettingsDialogTheme()
LIST_DIALOG = _SettingsListTheme()
SHUTDOWN_DIALOG = _ShutdownDialogTheme()
CHANGE_DIALOG = _ChangeDialogTheme()
CHECK_DIALOG = _CheckDialogTheme()
WAIT_DIALOG = _WaitDialogTheme()
NOTICE_DIALOG = _NoticeDialogTheme()
PLATFORM_DIALOG = _PlatformDialogTheme()
RELEASE_NOTES_DIALOG = _ReleaseNotesDialogTheme()
LINK_DIALOG = _LinkDialogTheme()

# 引导令牌
PICKER = _PickerTheme()
FORM = _FormTheme()
PANEL = _PanelTheme()
GUIDE_FIELD = _GuideFieldTheme()
LAUNCH = _LaunchTheme()
