"""字段渲染

- 按 schema 渲染表单控件与标签
- 持有输入表与标签表
"""

from collections.abc import Callable
from copy import deepcopy

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QLabel,
    QVBoxLayout,
    QWidget,
)

from finshin_sdk.contracts import FieldErrors
from finshin_sdk.domain.config import ConfigPath, ConfigValue
from skin.qss import build_error_label_qss
from skin.theme import SETTINGS_DIALOG
from utils.config import (
    AppConfigData,
    AppSchema,
    FieldSchema,
    TabData,
    TabSchema,
    is_filled,
)

from ..._primitives import set_margins
from ._inputs import Input, Inputs, make_input
from ._reset import ResetRegistry

# 必填项空态渲染值：按默认值类型呈现"未填写"的样子
_BLANK_BY_TYPE: dict[type, ConfigValue] = {
    str: "",
    list: [],
}


def refresh_label(label: QLabel, title: str, err: str | None) -> None:
    """按校验结果刷新一个字段标签

    - 本项有错即标红，无错即清样式
    """
    if err:
        label.setText(title)
        label.setStyleSheet(build_error_label_qss())
    else:
        label.setText(title)
        label.setStyleSheet("")
    label.setToolTip(err or "")


class FieldBuilder:
    """字段渲染器

    - 持有输入表与标签表，供弹窗跨方法共享
    """

    def __init__(self, current: AppConfigData) -> None:
        self._current = current
        self.inputs: Inputs = {}

        # {配置项身份: (标签控件, 原标题)}，复验结果原地刷新用
        self.labels: dict[ConfigPath, tuple[QLabel, str]] = {}
        self._resets = ResetRegistry(self.inputs, self.value_of)

    def build(self, tab: TabSchema, field: FieldSchema, errors: FieldErrors) -> QWidget:
        """渲染表单控件

        - 标题、输入区与说明自上而下排
        - 必填键缺失或留空时，默认值非空先按默认值上屏，否则空态上屏
        - 非必填键缺失回退默认值
        """
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setSpacing(SETTINGS_DIALOG.desc_spacing)
        set_margins(layout, SETTINGS_DIALOG.margin, bottom=SETTINGS_DIALOG.tab_spacing)
        current_value, restore_target, required = self._resolve_value(
            field, tab.full_section
        )
        item = tab.path_of(field)
        layout.addWidget(self._build_label(item, field, errors))

        input_item = make_input(field, current_value)
        self.inputs[item] = input_item
        layout.addWidget(
            self._build_input_block(item, field, input_item, restore_target, required)
        )
        return container

    def value_of(self, item: ConfigPath) -> ConfigValue:
        """从输入提取当前值"""
        input_item = self.inputs.get(item)
        if input_item is None:
            return None
        return input_item.value()

    def collect(self, schema: AppSchema) -> AppConfigData:
        """从输入提取配置字典"""
        modified: AppConfigData = {}
        for tab in schema:
            tab_data: TabData = {}
            for field in tab.fields:
                if field.template:
                    continue
                tab_data[field.key] = self.value_of(tab.path_of(field))
            modified[tab.full_section] = tab_data
        return modified

    def watch(self, on_change: Callable[[], None]) -> None:
        """把所有输入的变化交给同一个回调"""
        for input_item in self.inputs.values():
            input_item.changed.connect(on_change)

    def restore(self, schema: AppSchema, data: AppConfigData) -> None:
        """把整表输入退回给定值"""
        for tab in schema:
            section_data = data.get(tab.full_section) or {}
            for field in tab.fields:
                item = tab.path_of(field)
                input_item = self.inputs.get(item)
                if input_item is None:
                    continue
                value = section_data.get(field.key, field.default)
                if field.required and not is_filled(value):
                    value = _BLANK_BY_TYPE.get(type(field.default), "")
                input_item.set_value(value)
        self.refresh_resets()

    def refresh_resets(self) -> None:
        """重估全部恢复按钮显隐"""
        self._resets.refresh()

    def _resolve_value(
        self, field: FieldSchema, section: str
    ) -> tuple[ConfigValue, ConfigValue, bool]:
        """取上屏值、恢复目标与是否必填

        - 必填项缺键且默认值非空时按默认值上屏，留空才空态
        - 非必填项恢复目标是默认值
        """
        # 禁默认值假值冒充用户配置，用户不改即用默认值
        section_data = self._current.get(section) or {}
        present = field.key in section_data
        current_value: ConfigValue = (
            section_data[field.key] if present else field.default
        )
        if not field.required:
            restore_target: ConfigValue = (
                deepcopy(field.default)
                if isinstance(field.default, list)
                else field.default
            )
            return current_value, restore_target, False

        if not present and is_filled(field.default):
            return field.default, None, True
        if not present or not is_filled(current_value):
            current_value = _BLANK_BY_TYPE.get(type(field.default), "")
        return current_value, None, True

    def _build_label(
        self,
        item: ConfigPath,
        field: FieldSchema,
        errors: FieldErrors,
    ) -> QLabel:
        """构造字段标签

        - 出错字段标红
        """
        label_widget = QLabel(field.label)
        label_widget.setWordWrap(True)
        label_widget.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        refresh_label(label_widget, field.label, errors.get(item))
        self.labels[item] = (label_widget, field.label)
        return label_widget

    def _build_input_block(
        self,
        item: ConfigPath,
        field: FieldSchema,
        input_item: Input,
        restore_target: ConfigValue,
        required: bool,
    ) -> QWidget:
        """构造输入区

        - 输入框与可选恢复按钮，外加说明文字
        - 必填项与空默认项都不挂恢复按钮
        """
        block = QWidget()
        v_layout = QVBoxLayout(block)
        set_margins(v_layout, SETTINGS_DIALOG.margin)
        v_layout.setSpacing(SETTINGS_DIALOG.desc_spacing)
        if required or not is_filled(restore_target):
            v_layout.addWidget(input_item.widget)
        else:
            row, _ = self._resets.wrap(input_item, item, restore_target)
            v_layout.addWidget(row)
        if field.desc:
            desc_label = QLabel(field.desc)
            desc_label.setWordWrap(True)
            v_layout.addWidget(desc_label)
        return block
