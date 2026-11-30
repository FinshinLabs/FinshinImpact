"""配置面板弹窗令牌

- 定义配置编辑弹窗与列表项的尺寸、文案与配色
- 弹窗话术字段一律代理引用文案表
"""

from dataclasses import dataclass

from ..messages import DialogMessage
from ._palette import PALETTE


@dataclass(frozen=True)
class SettingsDialogTheme:
    """配置编辑弹窗专属配置"""

    # 主体
    min_width: int = 800  # 最小宽度
    min_height: int = 560  # 最小高度
    margin: int = 0  # 通用间距
    desc_spacing: int = 4  # 控件与提示语间距

    # 标签页
    tab_min_width: int = 80  # 标签页标题最小宽度
    tab_padding_v: int = 6  # 标签页垂直内边距
    tab_padding_h: int = 16  # 标签页水平内边距
    tab_spacing: int = 12  # 标签页内部控件间距
    tab_bg: str = "#2D2D2D"  # 标签页背景色

    # 左侧大类
    category_width: int = 132  # 大类列表固定宽度
    category_padding_v: int = 8  # 大类项垂直内边距
    category_padding_h: int = 12  # 大类项水平内边距
    category_spacing: int = 8  # 大类列表与页签区间距

    # 输入框
    input_padding_v: int = 6  # 输入框垂直内边距
    input_padding_h: int = 8  # 输入框水平内边距

    # 边框
    border_width: int = 1  # 边框宽度
    border_color: str = PALETTE.border_color  # 边框色

    # 按钮
    reset_btn_size: int = 26  # 恢复默认图标按钮边长
    reset_btn_font: int = 15  # 恢复默认图标字号

    # 文件预览
    file_preview_height: int = 420  # 预览弹窗正文最小高度
    file_preview_width: int = 520  # 预览与编辑弹窗正文固定宽度
    file_editor_height: int = 420  # 编辑弹窗正文最小高度
    file_resolve_width: int = 900  # 拍板弹窗最小宽度，两栏并排
    file_resolve_height: int = 460  # 拍板弹窗最小高度
    file_resolve_context: int = 3  # 折叠未改动时每侧保留的上下文行数

    # 提示文案
    verified_ok: str = DialogMessage.SETUP_VERIFIED_OK
    setup_all_passed: str = DialogMessage.SETUP_ALL_PASSED
    recheck_ok: str = DialogMessage.SETUP_RECHECK_OK

    # 按钮文案
    cancel_text: str = DialogMessage.BTN_CANCEL
    confirm_text: str = DialogMessage.BTN_CONFIRM
    exit_text: str = DialogMessage.BTN_EXIT
    finish_text: str = DialogMessage.BTN_CLOSE_PANEL
    discard_text: str = DialogMessage.SETUP_DISCARD
    validating_text: str = DialogMessage.BTN_VALIDATING
    reset_text: str = DialogMessage.SETUP_RESET
    reset_icon: str = DialogMessage.SETUP_RESET_ICON
    save_source_text: str = DialogMessage.SETUP_SAVE_SOURCE
    source_saved: str = DialogMessage.SETUP_SOURCE_SAVED

    # 文件正文文案
    file_preview_title: str = DialogMessage.SETUP_FILE_PREVIEW_TITLE
    file_preview_text: str = DialogMessage.SETUP_FILE_PREVIEW
    file_edit_text: str = DialogMessage.SETUP_FILE_EDIT
    file_open_file_text: str = DialogMessage.SETUP_FILE_OPEN_FILE
    file_open_file_tip: str = DialogMessage.SETUP_FILE_OPEN_FILE_TIP
    file_open_dir_fail: str = DialogMessage.SETUP_FILE_OPEN_DIR_FAIL
    file_read_fail: str = DialogMessage.SETUP_FILE_READ_FAIL
    file_close_text: str = DialogMessage.BTN_CLOSE
    file_editor_title: str = DialogMessage.SETUP_FILE_EDITOR_TITLE
    file_editor_tip: str = DialogMessage.SETUP_FILE_EDITOR_TIP
    file_use_template: str = DialogMessage.SETUP_FILE_USE_TEMPLATE
    file_no_template: str = DialogMessage.SETUP_FILE_NO_TEMPLATE
    file_no_change: str = DialogMessage.SETUP_FILE_NO_CHANGE

    # 文件拍板弹窗
    file_resolve_title: str = DialogMessage.SETUP_FILE_RESOLVE_TITLE
    file_resolve_text: str = DialogMessage.SETUP_FILE_RESOLVE_TEXT
    file_resolve_use: str = DialogMessage.SETUP_FILE_RESOLVE_USE
    file_resolve_back: str = DialogMessage.SETUP_FILE_RESOLVE_BACK
    file_resolve_confirm_text: str = DialogMessage.SETUP_FILE_RESOLVE_CONFIRM_TEXT
    file_resolve_same: str = DialogMessage.SETUP_FILE_RESOLVE_SAME
    file_resolve_skip: str = DialogMessage.SETUP_FILE_RESOLVE_SKIP
    file_resolve_expand: str = DialogMessage.SETUP_FILE_RESOLVE_EXPAND
    file_resolve_collapse: str = DialogMessage.SETUP_FILE_RESOLVE_COLLAPSE

    # 文件栏名，兼作「已生效」提示里的来源词
    file_label_active: str = DialogMessage.SETUP_FILE_LABEL_ACTIVE
    file_label_file: str = DialogMessage.SETUP_FILE_LABEL_FILE
    file_label_edited: str = DialogMessage.SETUP_FILE_LABEL_EDITED
    file_label_template: str = DialogMessage.SETUP_FILE_LABEL_TEMPLATE

    # SETUP 提示文案
    setup_tip: str = DialogMessage.SETUP_TIP

    # 窗口标题
    title: str = DialogMessage.SETUP_TITLE

    # 错误标注
    error_color: str = "#E06C75"
    pending_color: str = "#D7BA7D"  # 待检字段/标签页的标注色
    error_font_size: int = 10  # SETUP 提示语字号
    error_font_family: str = "Microsoft YaHei"  # SETUP 提示语字体


@dataclass(frozen=True)
class SettingsListTheme:
    """配置编辑列表项配置"""

    # 次按钮
    secondary_color = "#AAAAAA"  # 文字色
    secondary_border_color = "#555555"  # 边框色
    secondary_hover_border_color = "#FF4D4F"  # 悬停边框色
    secondary_hover_color = "#FF4D4F"  # 悬停文字色
    secondary_hover_bg = "#2A0F10"  # 悬停背景色

    # 列表项
    item_padding_v: int = 4  # 垂直内边距
    item_padding_h: int = 8  # 水平内边距
    item_border_width: int = 1  # 底部分割线宽度
    item_border_color: str = "#3C3C3C"  # 底部分割线颜色

    # 列表容器
    container_inner_margin = 2  # 内边距
    height: int = 180  # 列表区高度，可见约八行
