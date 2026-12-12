"""引导窗 QSS 拼装

- 拼出引导各窗共用的 QSS
"""

from ..theme import (
    GUIDE_FIELD,
    PALETTE,
    PANEL,
    SCROLLBAR,
    ObjectName,
)
from ._base import Qss
from ._buttons import build_button_qss
from ._combo import build_combo_qss

# 引导期控件统一描边宽度（像素）
_BORDER_PX = 1

# 窗口与标签
_DARK_QSS = f"""\
QDialog {{
    background-color: {PALETTE.bg};
}}

QLabel {{
    color: {PALETTE.color};
    background-color: transparent;
}}"""

# 输入控件
_INPUT_QSS = f"""\
QLineEdit {{
    background-color: {PALETTE.input_bg};
    color: {PALETTE.color};
    border: 1px solid {PALETTE.border_color};
    border-radius: {PALETTE.radius}px;
    padding: {GUIDE_FIELD.padding_v}px {GUIDE_FIELD.padding_h // 2}px;
    selection-background-color: {PALETTE.sel_bg};
    selection-color: {PALETTE.sel_color};
}}

QLineEdit:focus {{
    border: 1px solid {PALETTE.sel_bg};
}}"""

# 下拉选择框
_COMBO_QSS = build_combo_qss(
    bg=PALETTE.input_bg,
    fg=PALETTE.color,
    border_color=PALETTE.border_color,
    border_width=_BORDER_PX,
    radius=PALETTE.radius,
    pad_v=GUIDE_FIELD.padding_v,
    pad_h=GUIDE_FIELD.padding_h // 2,
    accent_border=PALETTE.hover_bg,
    sel_bg=PALETTE.sel_bg,
    sel_color=PALETTE.sel_color,
)

# 下拉菜单
_MENU_QSS = f"""\
QMenu {{
    background-color: {PALETTE.input_bg};
    color: {PALETTE.color};
    border: 1px solid {PALETTE.border_color};
    padding: 4px;
}}

QMenu::item {{
    padding: {GUIDE_FIELD.padding_v}px {GUIDE_FIELD.padding_h}px;
    border-radius: {PALETTE.radius}px;
}}

QMenu::item:selected {{
    background-color: {PALETTE.hover_bg};
    color: {PALETTE.hover_color};
}}

QMenu::item:disabled {{
    color: {PALETTE.disabled_color};
}}"""

# 列表
_LIST_QSS = f"""\
QListWidget {{
    background-color: {PALETTE.list_bg};
    color: {PALETTE.color};
    border: 1px solid {PALETTE.border_color};
    border-radius: {PALETTE.radius}px;
    outline: none;
}}

QListWidget::item {{
    background-color: {PALETTE.item_bg};
    color: {PALETTE.color};
    margin-bottom: 1px;
    padding: {PANEL.row_pad_v}px {PANEL.row_pad_h}px;
}}

QListWidget::item:selected {{
    background-color: {PALETTE.sel_bg};
    color: {PALETTE.sel_color};
}}

QListWidget::item:hover {{
    background-color: {PALETTE.hover_bg};
    color: {PALETTE.hover_color};
}}

QLabel#{ObjectName.ROW_BUNDLED_MARK} {{
    color: {PALETTE.disabled_color};
    background-color: transparent;
}}"""

# 滚动条
_SCROLL_QSS = f"""\
QScrollBar:vertical {{
    background: {PALETTE.bg};
    width: {SCROLLBAR.width}px;
    border: none;
}}

QScrollBar::handle:vertical {{
    background: {PALETTE.hover_bg};
    border-radius: {SCROLLBAR.width // 2}px;
    min-height: {SCROLLBAR.min_handle_height}px;
}}

QScrollBar::handle:vertical:hover {{
    background: {PALETTE.border_color};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: {SCROLLBAR.arrow_height}px;
}}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
    background: none;
}}"""

# 进度日志区
_PROGRESS_QSS = f"""\
QPlainTextEdit#{ObjectName.PROGRESS_LOG} {{
    background-color: {PALETTE.list_bg};
    color: {PALETTE.color};
    border: 1px solid {PALETTE.border_color};
    border-radius: {PALETTE.radius}px;
}}"""

# 启动等待窗
_LAUNCH_QSS = f"""\
QLabel#{ObjectName.LAUNCH_TEXT} {{
    color: {PALETTE.color};
    font-weight: bold;
    background-color: transparent;
}}

QLabel#{ObjectName.LAUNCH_NOTE} {{
    color: {PALETTE.disabled_color};
    background-color: transparent;
}}"""

_BOOTSTRAP_QSS = "\n".join(  # 引导期各窗共用皮肤
    [
        _DARK_QSS,
        _INPUT_QSS,
        _COMBO_QSS,
        build_button_qss(),
        _MENU_QSS,
        _LIST_QSS,
        _SCROLL_QSS,
        _PROGRESS_QSS,
        _LAUNCH_QSS,
    ]
)


def build_bootstrap_qss() -> Qss:
    """构建引导期窗口 QSS"""
    return Qss(_BOOTSTRAP_QSS)
