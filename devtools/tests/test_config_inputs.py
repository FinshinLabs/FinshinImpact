"""配置输入控件与字段装配

- 文本输入按单行和多行选控件并保持取值回填语义
- 下拉与列表输入遵守统一取值回填协议
- 文件入口行按参数建标题和动作按钮
- 人设入口绑定来源视图，字段装配统一创建控件
"""

import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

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

from finshin_sdk.contracts import ProbeSpec  # noqa: E402
from finshin_sdk.domain.config import ConfigRef  # noqa: E402
from skin.theme import (  # noqa: E402
    NOTICE_DIALOG,
    SETTINGS_DIALOG,
    ButtonSize,
    ButtonStyle,
    button_object_name,
)
from ui._dialogs import _settings as settings_mod  # noqa: E402
from ui._dialogs._file_row import ConfigFileRow  # noqa: E402
from ui._dialogs._persona import PersonaPreviewRow  # noqa: E402
from ui._dialogs._persona import _edit as persona_edit  # noqa: E402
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
from utils.config.sources import SectionTable  # noqa: E402


def _field(
    key: str,
    default: object,
    value_type: type,
    *,
    options: tuple[tuple[str, str], ...] = (),
    required: bool = False,
    template: str = "",
) -> FieldSchema:
    """造最小字段声明"""
    return FieldSchema(
        key=key,
        label="",
        desc="",
        default=default,
        value_type=value_type,
        options=options,
        required=required,
        template=template,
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

    def test_persona_row_injects_owner_only_in_preview(self) -> None:
        view = SimpleNamespace(
            owner_id="owner-id", read_applied=lambda _item: "主人 {OWNER_ID}"
        )
        row = PersonaPreviewRow()
        self.assertIsInstance(row, ConfigFileRow)
        row.bind(view, ConfigRef("chat", "persona"))
        self.assertEqual(
            [button.text() for button in row.findChildren(QPushButton)],
            [
                SETTINGS_DIALOG.persona_preview_text,
                SETTINGS_DIALOG.persona_edit_text,
                SETTINGS_DIALOG.persona_open_file_text,
            ],
        )
        with patch.object(persona_panel, "_PersonaPreviewDialog") as preview:
            row.findChildren(QPushButton)[0].click()
        preview.assert_called_once_with("主人 owner-id", parent=row.window())
        preview.return_value.exec.assert_called_once_with()

    def test_persona_open_file_reveals_dir_and_resolves_disk(self) -> None:
        target = Path("config") / "plugin.ai.chat.persona" / "main.md"
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "盘上正文",
            read_applied=lambda _item: "上次生效",
            template_text=lambda _item: "内置模板",
        )
        item = ConfigRef("chat", "persona")
        row = PersonaPreviewRow()
        row.bind(view, item)

        with (
            patch.object(persona_panel, "open_directory") as open_dir,
            patch.object(persona_panel.NoticeDialog, "require") as require,
            patch.object(persona_panel.PersonaResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()

        open_dir.assert_called_once_with(target.parent)
        require.assert_called_once_with(
            SETTINGS_DIALOG.persona_open_file_tip.format(
                name="main.md", button=NOTICE_DIALOG.ok_text
            ),
            parent=row.window(),
        )
        resolve.assert_called_once_with(
            "上次生效",
            "盘上正文",
            SETTINGS_DIALOG.persona_label_active,
            SETTINGS_DIALOG.persona_label_file,
            parent=row.window(),
            view=view,
            item=item,
        )

    def test_persona_open_missing_file_reports_and_stops(self) -> None:
        target = Path("config") / "plugin.ai.chat.persona" / "main.md"
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "",
            read_applied=lambda _item: "上次生效",
            template_text=lambda _item: "内置模板",
        )
        row = PersonaPreviewRow()
        row.bind(view, ConfigRef("chat", "persona"))

        with (
            patch.object(persona_panel.NoticeDialog, "notify") as notify,
            patch.object(persona_panel, "open_directory") as open_dir,
            patch.object(persona_panel.PersonaResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()

        notify.assert_called_once_with(
            SETTINGS_DIALOG.persona_file_missing, parent=row.window()
        )
        open_dir.assert_not_called()
        resolve.assert_not_called()

    def test_persona_open_directory_failure_reports(self) -> None:
        target = Path("config") / "plugin.ai.chat.persona" / "main.md"
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "盘上正文",
            read_applied=lambda _item: "上次生效",
            template_text=lambda _item: "内置模板",
        )
        row = PersonaPreviewRow()
        row.bind(view, ConfigRef("chat", "persona"))

        with (
            patch.object(
                persona_panel, "open_directory", side_effect=OSError("被占用")
            ),
            patch.object(persona_panel.NoticeDialog, "require") as require,
            patch.object(persona_panel.NoticeDialog, "notify") as notify,
            patch.object(persona_panel.PersonaResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()

        notify.assert_called_once_with(
            SETTINGS_DIALOG.persona_open_dir_fail, parent=row.window()
        )
        require.assert_not_called()
        resolve.assert_not_called()

    def test_persona_open_confirmed_unchanged_skips_resolve(self) -> None:
        target = Path("config") / "plugin.ai.chat.persona" / "main.md"
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "上次生效",
            read_applied=lambda _item: "上次生效",
            template_text=lambda _item: "内置模板",
        )
        row = PersonaPreviewRow()
        row.bind(view, ConfigRef("chat", "persona"))

        with (
            patch.object(persona_panel, "open_directory"),
            patch.object(persona_panel.NoticeDialog, "require"),
            patch.object(persona_panel.NoticeDialog, "notify") as notify,
            patch.object(persona_panel.PersonaResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()

        notify.assert_called_once_with(
            SETTINGS_DIALOG.persona_resolve_same, parent=row.window()
        )
        resolve.assert_not_called()

    def test_persona_open_confirmed_unreadable_reports(self) -> None:
        target = Path("config") / "plugin.ai.chat.persona" / "main.md"
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "盘上正文",
            read_applied=lambda _item: "上次生效",
            template_text=lambda _item: "内置模板",
        )
        row = PersonaPreviewRow()
        row.bind(view, ConfigRef("chat", "persona"))
        view.read_text = MagicMock(side_effect=["盘上正文", ""])

        with (
            patch.object(persona_panel, "open_directory"),
            patch.object(persona_panel.NoticeDialog, "require"),
            patch.object(persona_panel.NoticeDialog, "notify") as notify,
            patch.object(persona_panel.PersonaResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()

        notify.assert_called_once_with(
            SETTINGS_DIALOG.persona_file_read_fail, parent=row.window()
        )
        resolve.assert_not_called()

    def test_persona_template_uses_passed_baseline(self) -> None:
        view = SimpleNamespace(template_text=lambda _item: "内置模板")
        item = ConfigRef("chat", "persona")
        dialog = persona_edit.PersonaEditorDialog("编辑中", "当前基准", view, item)
        self.addCleanup(dialog.deleteLater)

        with patch.object(persona_edit.PersonaResolveDialog, "resolve") as resolve:
            dialog._on_use_template()

        resolve.assert_called_once_with(
            "当前基准",
            "内置模板",
            SETTINGS_DIALOG.persona_label_active,
            SETTINGS_DIALOG.persona_label_template,
            parent=None,
            view=view,
            item=item,
        )

    def test_probe_plans_receives_source_section_values(self) -> None:
        item = ConfigRef("api", "url")
        seen: list[object] = []
        spec = ProbeSpec(run=lambda ctx: seen.append(ctx) or "plan", covers=(item,))
        plan = SectionTable((), {"plugin.ai": (spec,)})
        values = {"plugin.ai.api": {"url": "endpoint"}}
        tab = TabSchema("接口", "api", "plugin.ai", "AI", ())
        dialog = SimpleNamespace(_schema=(tab,), get_modified_config=lambda: values)

        with (
            patch.object(settings_mod, "current_plan", return_value=plan),
            patch.object(settings_mod, "read_token", return_value="token"),
            patch.object(settings_mod, "detect_system_proxy", return_value="proxy"),
        ):
            plans = settings_mod.SettingsDialog.probe_plans(
                dialog, "plugin.ai", frozenset((item,)), values
            )

        self.assertEqual(plans, ("plan",))
        self.assertEqual(seen[0].data, {"api": values["plugin.ai.api"]})
        self.assertEqual(str(seen[0].identity), "plugin.ai")
        self.assertEqual(seen[0].credential, "token")
        self.assertEqual(seen[0].system_proxy, "proxy")

    def test_field_builder_creates_each_input_kind(self) -> None:
        fields = [
            _field("items", ["a"], list),
            _field("mode", "auto", str, options=(("auto", "自动"),)),
            _field("text", "", str),
            _field("body", "", str),
        ]
        current_values = {"items": ["a"], "mode": "auto", "text": "abc", "body": "a\nb"}
        current = {"plugin.ai.test": current_values}
        tab = TabSchema("字段", "test", "plugin.ai", "AI", fields)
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
        builder.restore([tab], {"plugin.ai.test": restored})
        for field in fields:
            self.assertEqual(builder.value_of(tab.path_of(field)), restored[field.key])

    def test_field_builder_collect_skips_file_field(self) -> None:
        file_field = _field("persona", "", str, template="persona.md")
        value_field = _field("value", "default", str)
        tab = TabSchema("字段", "data", "plugin.ai", "AI", (file_field, value_field))
        builder = FieldBuilder(
            {"plugin.ai.data": {"persona": "old.md", "value": "changed"}}
        )
        block = builder.build(tab, value_field, {})
        self.addCleanup(block.deleteLater)

        self.assertEqual(
            builder.collect([tab]), {"plugin.ai.data": {"value": "changed"}}
        )

    def test_field_builder_reset_uses_input_protocol(self) -> None:
        field = _field("value", "default", str)
        tab = TabSchema("字段", "test", "plugin.ai", "AI", [field])
        builder = FieldBuilder({"plugin.ai.test": {"value": "default"}})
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
                tab = TabSchema("字段", "test", "plugin.ai", "AI", [field])
                builder = FieldBuilder({"plugin.ai.test": {field.key: field.default}})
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
        tab = TabSchema("字段", "test", "plugin.ai", "AI", [field])
        builder = FieldBuilder({"plugin.ai.test": {"mode": "auto"}})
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
