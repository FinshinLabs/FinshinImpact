"""配置输入控件

- 输入控件统一取值、回填与变化信号
- 按字段形态创建文本、下拉与列表输入
"""

from typing import Protocol, TypeAlias

from PySide6.QtCore import SignalInstance
from PySide6.QtWidgets import QLineEdit, QTextEdit, QWidget

from finshin_sdk.domain.config import ConfigPath, ConfigValue
from utils.config.models import FieldSchema

from ..._primitives import make_combo
from ._list_widget import ConfigListRow


class Input(Protocol):
    """配置输入协议"""

    @property
    def widget(self) -> QWidget:
        """承载输入的控件"""
        ...

    @property
    def changed(self) -> SignalInstance:
        """输入值变化信号"""
        ...

    def value(self) -> ConfigValue:
        """取当前输入值"""
        ...

    def set_value(self, value: ConfigValue) -> None:
        """回填值，控件自身的变化信号照常发出"""
        ...


Inputs: TypeAlias = dict[ConfigPath, Input]


class TextInput:
    """文本输入"""

    def __init__(self, field: FieldSchema, current_value: ConfigValue) -> None:
        self._field = field
        if isinstance(current_value, str) and "\n" in current_value:
            self._editor: QTextEdit | QLineEdit = QTextEdit()
        else:
            self._editor = QLineEdit()
        self._write_text(current_value)

    @property
    def widget(self) -> QWidget:
        """文本输入控件"""
        return self._editor

    @property
    def changed(self) -> SignalInstance:
        """文本变化信号"""
        return self._editor.textChanged

    def value(self) -> ConfigValue:
        """取当前值，文本去首尾空白，默认值为 float 且可解析时转成 float"""
        if isinstance(self._editor, QTextEdit):
            return self._editor.toPlainText().strip()
        text = self._editor.text().strip()
        if isinstance(self._field.default, float):
            try:
                return float(text)
            except ValueError:
                # 交回原文：比较必判改过，保存前校验会报错
                return text
        return text

    def set_value(self, value: ConfigValue) -> None:
        """回填文本，光标回到开头"""
        self._write_text(value)

    def _write_text(self, value: ConfigValue) -> None:
        """写入值，空值写空串，单行光标回到开头"""
        text = "" if value is None else str(value)
        if isinstance(self._editor, QTextEdit):
            self._editor.setPlainText(text)
        else:
            self._editor.setText(text)
            self._editor.setCursorPosition(0)


class ComboInput:
    """下拉输入"""

    def __init__(self, field: FieldSchema, current_value: ConfigValue) -> None:
        self._combo = make_combo(field.options)
        self._select(current_value)

    @property
    def widget(self) -> QWidget:
        """下拉输入控件"""
        return self._combo

    @property
    def changed(self) -> SignalInstance:
        """当前选项变化信号"""
        return self._combo.currentIndexChanged

    def value(self) -> ConfigValue:
        """取当前选项保存的值"""
        return self._combo.currentData()

    def set_value(self, value: ConfigValue) -> None:
        """回填选项，未知值补入后再选"""
        self._select(value)

    def _select(self, value: ConfigValue) -> None:
        """选中给定值，未知值补入"""
        index = self._combo.findData(value)
        if index < 0:
            # 手改的非法枚举值原样入列，标红引导改回而非吞值
            self._combo.addItem(str(value), value)
            index = self._combo.count() - 1
        self._combo.setCurrentIndex(index)


def make_input(field: FieldSchema, current_value: ConfigValue) -> Input:
    """按字段形态创建输入控件"""
    if isinstance(field.default, list):
        items = current_value if isinstance(current_value, list) else []
        return ConfigListRow(field.label, items)
    if field.options:
        return ComboInput(field, current_value)
    return TextInput(field, current_value)
