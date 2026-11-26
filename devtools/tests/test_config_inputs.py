"""配置输入控件与字段装配

- 文本输入按单行和多行选控件并保持取值回填语义
- 下拉与列表输入遵守统一取值回填协议
- 文件入口行按参数建标题和动作按钮
- 人设入口绑定文本输入，字段装配统一创建控件
"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile  # noqa: E402

set_profile("tg.000000")

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import (  # noqa: E402
    QApplication,
    QComboBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
)

from skin.theme import (  # noqa: E402
    SETTINGS_DIALOG,
    ButtonSize,
    ButtonStyle,
    button_object_name,
)
from ui._dialogs._file_row import ConfigFileRow  # noqa: E402
from ui._dialogs._persona import PersonaPreviewRow  # noqa: E402
from ui._dialogs._persona import _panel as persona_panel  # noqa: E402
from ui._dialogs._settings import _list_widget as list_widget  # noqa: E402
from ui._dialogs._settings._field import FieldBuilder  # noqa: E402
from ui._dialogs._settings._inputs import (  # noqa: E402
    ComboInput,
    TextInput,
)
from ui._dialogs._settings._list_widget import ConfigListRow  # noqa: E402
from ui._primitives import ButtonSpec  # noqa: E402
from utils.config.models import FieldSchema, TabSchema  # noqa: E402


def _field(
    key: str,
    default: object,
    value_type: type,
    *,
    options: tuple[tuple[str, str], ...] = (),
    required: bool = False,
) -> FieldSchema:
    """造最小字段声明"""
    return FieldSchema(
        key, "字段", "", default, value_type, options=options, required=required
    )


class ConfigInputsTest(unittest.TestCase):
    """输入协议、文件入口行与字段装配"""

    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def test_text_input_selects_editor_and_restores_values(self) -> None:
        single = TextInput(_field("value", "", str), "abc")
        self.assertIsInstance(single.widget, QLineEdit)
        self.assertEqual(single.widget.cursorPosition(), 0)
        single.set_value(None)
        self.assertEqual(single.value(), "")
        self.assertEqual(single.widget.cursorPosition(), 0)
        single.set_value(" next ")
        self.assertEqual(single.value(), "next")

        multiline = TextInput(_field("value", "", str), "a\nb")
        self.assertIsInstance(multiline.widget, QTextEdit)
        multiline.set_value(" c\nd ")
        self.assertEqual(multiline.value(), "c\nd")
        multiline.set_value(None)
        self.assertEqual(multiline.value(), "")

    def test_text_input_normalizes_numbers_and_text(self) -> None:
        cases = [
            (_field("value", 0.7, float), " 0.25 ", 0.25),
            (_field("value", 0.7, float), " 0.2x ", "0.2x"),
            (_field("value", "", str), " a\nb ", "a\nb"),
        ]
        for field, text, expected in cases:
            with self.subTest(field=field.default, text=text):
                input_item = TextInput(field, text)
                self.assertEqual(input_item.value(), expected)

    def test_combo_input_keeps_unknown_value_and_restores_options(self) -> None:
        options = (("auto", "自动"), ("manual", "手动"))
        input_item = ComboInput(_field("value", "auto", str, options=options), "custom")
        self.assertIsInstance(input_item.widget, QComboBox)
        self.assertEqual(input_item.widget.count(), 3)
        self.assertEqual(input_item.widget.itemText(2), "custom")
        self.assertEqual(input_item.value(), "custom")

        input_item.set_value("manual")
        self.assertEqual(input_item.value(), "manual")
        input_item.set_value("other")
        self.assertEqual(input_item.value(), "other")
        self.assertEqual(input_item.widget.itemText(3), "other")

        changes: list[object] = []
        input_item.changed.connect(lambda _index: changes.append(input_item.value()))
        input_item.set_value("manual")
        input_item.set_value("other")
        self.assertEqual(changes, ["manual", "other"])

    def test_list_row_exposes_input_protocol_without_wrapper(self) -> None:
        row = ConfigListRow("清单", ["a"])
        self.assertIs(row.widget, row)
        self.assertEqual(row.value(), ["a"])

        changes: list[list[str]] = []
        row.changed.connect(lambda: changes.append(row.value()))
        row.set_value(["b"])
        self.assertEqual(changes, [["b"]])
        row.set_value([" c ", "d"])
        self.assertEqual(row.value(), [" c ", "d"])
        self.assertEqual(changes, [["b"], [" c ", "d"]])
        row.set_value("not-a-list")
        self.assertEqual(row.value(), [])
        self.assertEqual(changes, [["b"], [" c ", "d"], []])

    def test_list_row_edit_emits_once(self) -> None:
        row = ConfigListRow("清单", ["a"])
        changes: list[list[str]] = []
        row.changed.connect(lambda: changes.append(row.value()))
        with patch.object(
            list_widget._ConfigListDialog, "edit", return_value=["b"]
        ) as edit:
            row.findChildren(QPushButton)[0].click()
        edit.assert_called_once_with("清单", ["a"], parent=row.window())
        self.assertEqual(row.value(), ["b"])
        self.assertEqual(changes, [["b"]])

    def test_file_row_builds_title_and_parameterized_actions(self) -> None:
        calls: list[str] = []
        row = ConfigFileRow(
            "文件入口",
            (
                ButtonSpec(
                    "预览",
                    ButtonStyle.PRIMARY,
                    size=ButtonSize.SMALL,
                    on_click=lambda: calls.append("预览"),
                ),
                ButtonSpec(
                    "编辑",
                    ButtonStyle.OUTLINE,
                    size=ButtonSize.LARGE,
                    on_click=lambda: calls.append("编辑"),
                ),
            ),
        )
        layout = row.layout()
        margins = layout.contentsMargins()
        self.assertEqual(
            (margins.left(), margins.top(), margins.right(), margins.bottom()),
            (SETTINGS_DIALOG.margin,) * 4,
        )
        self.assertEqual(layout.spacing(), SETTINGS_DIALOG.desc_spacing)
        title = layout.itemAt(0).widget()
        self.assertIsInstance(title, QLabel)
        self.assertEqual(title.text(), "文件入口")
        self.assertEqual(
            title.alignment(),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        )
        buttons = row.findChildren(QPushButton)
        self.assertEqual([button.text() for button in buttons], ["预览", "编辑"])
        self.assertEqual(
            buttons[0].objectName(),
            button_object_name(ButtonStyle.PRIMARY, ButtonSize.SMALL),
        )
        self.assertEqual(
            buttons[1].objectName(),
            button_object_name(ButtonStyle.OUTLINE, ButtonSize.LARGE),
        )
        buttons[0].click()
        buttons[1].click()
        self.assertEqual(calls, ["预览", "编辑"])

    def test_persona_row_uses_owner_input_value(self) -> None:
        owner = TextInput(_field("value", "", str), " owner-id ")
        row = PersonaPreviewRow()
        self.assertIsInstance(row, ConfigFileRow)
        row.bind(owner)
        with patch.object(persona_panel, "_PersonaPreviewDialog") as preview:
            row.findChildren(QPushButton)[0].click()
        preview.assert_called_once_with("owner-id", parent=row.window())
        preview.return_value.exec.assert_called_once_with()

    def test_field_builder_creates_each_input_kind(self) -> None:
        fields = [
            _field("items", ["a"], list),
            _field("mode", "auto", str, options=(("auto", "自动"),)),
            _field("text", "", str),
            _field("body", "", str),
        ]
        current_values = {"items": ["a"], "mode": "auto", "text": "abc", "body": "a\nb"}
        current = {"plugin.AI.test": current_values}
        tab = TabSchema("字段", "plugin.AI.test", "plugin.AI", "AI", "test", fields)
        builder = FieldBuilder(current)
        blocks = []
        for field in fields:
            blocks.append(builder.build(tab, field, {}))
        cases = [
            (fields[0], ConfigListRow, ConfigListRow),
            (fields[1], ComboInput, QComboBox),
            (fields[2], TextInput, QLineEdit),
            (fields[3], TextInput, QTextEdit),
        ]
        for field, input_type, widget_type in cases:
            with self.subTest(key=field.key):
                input_item = builder.inputs[tab.path_of(field)]
                self.assertIsInstance(input_item, input_type)
                self.assertIsInstance(input_item.widget, widget_type)

        restored = {"items": ["b"], "mode": "manual", "text": "plain", "body": "x\ny"}
        builder.restore([tab], {"plugin.AI.test": restored})
        for field in fields:
            self.assertEqual(builder.value_of(tab.path_of(field)), restored[field.key])

    def test_field_builder_reset_uses_input_protocol(self) -> None:
        field = _field("value", "default", str)
        tab = TabSchema("字段", "plugin.AI.test", "plugin.AI", "AI", "test", [field])
        builder = FieldBuilder({"plugin.AI.test": {"value": "default"}})
        block = builder.build(tab, field, {})
        button = block.findChild(QPushButton)
        self.assertIsNotNone(button)
        self.assertTrue(button.isHidden())
        builder.inputs[tab.path_of(field)].set_value("changed")
        self.assertFalse(button.isHidden())
        button.click()
        self.assertEqual(builder.value_of(tab.path_of(field)), "default")
        self.assertTrue(button.isHidden())

    def test_field_builder_skips_reset_for_blank_default(self) -> None:
        cases = [
            (_field("value", "", str), "changed"),
            (_field("items", [], list), ["changed"]),
        ]
        for field, value in cases:
            with self.subTest(key=field.key):
                tab = TabSchema(
                    "字段", "plugin.AI.test", "plugin.AI", "AI", "test", [field]
                )
                builder = FieldBuilder({"plugin.AI.test": {field.key: field.default}})
                block = builder.build(tab, field, {})
                input_item = builder.inputs[tab.path_of(field)]
                input_item.set_value(value)
                reset_texts = [
                    button.text()
                    for button in block.findChildren(QPushButton)
                    if button.text() == SETTINGS_DIALOG.reset_icon
                ]
                self.assertEqual(reset_texts, [])

    def test_field_builder_resets_optional_combo(self) -> None:
        field = _field(
            "mode",
            "auto",
            str,
            options=(("auto", "自动"), ("manual", "手动")),
        )
        tab = TabSchema("字段", "plugin.AI.test", "plugin.AI", "AI", "test", [field])
        builder = FieldBuilder({"plugin.AI.test": {"mode": "auto"}})
        block = builder.build(tab, field, {})
        button = block.findChild(QPushButton)
        self.assertIsNotNone(button)
        self.assertTrue(button.isHidden())
        input_item = builder.inputs[tab.path_of(field)]
        input_item.set_value("manual")
        self.assertFalse(button.isHidden())
        button.click()
        self.assertEqual(builder.value_of(tab.path_of(field)), "auto")
        self.assertTrue(button.isHidden())
