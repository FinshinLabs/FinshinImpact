"""配置输入控件与字段装配

- 文本输入按单行和多行选控件并保持取值回填语义
- 下拉与列表输入遵守统一取值回填协议
- 文件入口行按字段建标题与预览、编辑、本地文件三钮
- 页签按声明顺序给每个文件字段各挂一行入口
- 主文件后缀按模板文件名派生
- 实例表单里主人 id 行排在备注名上方
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QWidget,
)

from finshin_sdk.contracts import ConnectionPlanSpec
from finshin_sdk.domain.config import ConfigRef
from skin.theme import (
    NOTICE_DIALOG,
    SETTINGS_DIALOG,
    ButtonSize,
    ButtonStyle,
    button_object_name,
)
from ui._dialogs import _file_row as file_row
from ui._dialogs import _settings as settings_mod
from ui._dialogs._file import _edit as file_edit
from ui._dialogs._settings import _list_widget as list_widget
from ui._dialogs._settings._field import FieldBuilder
from ui._dialogs._settings._inputs import (
    ComboInput,
    _TextInput,
)
from ui._dialogs._settings._list_widget import ConfigListRow
from ui._guide._form import _ProfileFormDialog
from utils.config import (
    FieldSchema,
    SectionTable,
    SourceEntry,
    SourceKind,
    TabSchema,
)
from utils.config._schema import _template_suffix
from utils.config_state import SourceConfigView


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

    def test_template_suffix_is_derived_from_filename(self) -> None:
        cases = [
            ("persona.md", ".md"),
            ("persona.example.md", ".md"),
            ("cfg.v2.json", ".json"),
            ("Dockerfile", ""),
            ("a.b/c.md", ".md"),
            ("a.b\\c.md", ".md"),
        ]
        for template, expected in cases:
            with self.subTest(template=template):
                self.assertEqual(_template_suffix(template), expected)

    def test_text_input_selects_editor_and_restores_values(self) -> None:
        single = _TextInput(_field("value", "", str), "abc")
        self.assertIsInstance(single.widget, QLineEdit)
        self.assertEqual(single.widget.cursorPosition(), 0)
        single.set_value(None)
        self.assertEqual(single.value(), "")
        self.assertEqual(single.widget.cursorPosition(), 0)
        single.set_value(" next ")
        self.assertEqual(single.value(), "next")

        multiline = _TextInput(_field("value", "", str), "a\nb")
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
                input_item = _TextInput(field, text)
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

    def test_file_row_builds_title_and_fixed_actions(self) -> None:
        field = _field("persona", "", str, template="persona.md")
        field.label = "对话"
        row = file_row.ConfigFileRow(field)
        layout = row.layout()
        margins = layout.contentsMargins()
        self.assertEqual(
            (margins.left(), margins.top(), margins.right(), margins.bottom()),
            (SETTINGS_DIALOG.margin,) * 4,
        )
        self.assertEqual(layout.spacing(), SETTINGS_DIALOG.desc_spacing)
        title = layout.itemAt(0).widget()
        self.assertIsInstance(title, QLabel)
        self.assertEqual(title.text(), "对话")
        self.assertEqual(
            title.alignment(),
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        )
        buttons = row.findChildren(QPushButton)
        self.assertEqual(
            [button.text() for button in buttons], ["预览", "编辑", "本地文件"]
        )
        for button in buttons:
            self.assertEqual(
                button.objectName(),
                button_object_name(ButtonStyle.PRIMARY, ButtonSize.SMALL),
            )

    def test_file_row_injects_owner_only_in_preview(self) -> None:
        view = SimpleNamespace(
            owner_id="owner-id", read_applied=lambda _item: "主人 {OWNER_ID}"
        )
        field = _field("persona", "", str, template="persona.md")
        row = file_row.ConfigFileRow(field)
        row.bind(view, ConfigRef("chat", "persona"))
        with patch.object(file_row, "FilePreviewDialog") as preview:
            row.findChildren(QPushButton)[0].click()
        preview.assert_called_once_with(
            "主人 owner-id", view, ConfigRef("chat", "persona"), parent=row.window()
        )
        preview.return_value.exec.assert_called_once_with()

    def test_empty_applied_text_stays_empty(self) -> None:
        view = SimpleNamespace(
            read_applied=lambda _item: "",
            read_text=MagicMock(return_value="盘上正文"),
            template_text=MagicMock(return_value="内置模板"),
        )
        row = file_row.ConfigFileRow(_field("persona", "", str, template="persona.md"))
        row.bind(view, ConfigRef("chat", "persona"))

        self.assertEqual(row._applied(), "")
        view.read_text.assert_not_called()
        view.template_text.assert_not_called()

    def test_unchanged_edit_only_notifies(self) -> None:
        view = SimpleNamespace(read_applied=lambda _item: "同一正文")
        item = ConfigRef("chat", "persona")
        row = file_row.ConfigFileRow(_field("persona", "", str, template="persona.md"))
        row.bind(view, item)
        with (
            patch.object(file_row.FileEditorDialog, "edit", return_value="同一正文"),
            patch.object(file_row.NoticeDialog, "notify") as notify,
            patch.object(file_row.FileResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[1].click()
        notify.assert_called_once_with(
            SETTINGS_DIALOG.file_no_change, parent=row.window()
        )
        resolve.assert_not_called()

    def test_changed_edit_opens_resolve(self) -> None:
        view = SimpleNamespace(read_applied=lambda _item: "旧正文")
        item = ConfigRef("chat", "persona")
        row = file_row.ConfigFileRow(_field("persona", "", str, template="persona.md"))
        row.bind(view, item)
        with (
            patch.object(file_row.FileEditorDialog, "edit", return_value="新正文"),
            patch.object(file_row.FileResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[1].click()
        resolve.assert_called_once_with(
            "旧正文",
            "新正文",
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_edited,
            parent=row.window(),
            view=view,
            item=item,
        )

    def test_file_open_reveals_dir_and_resolves_disk(self) -> None:
        target = MagicMock(spec=Path)
        target.name = "main.md"
        target.parent = MagicMock()
        target.is_file.return_value = True
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "盘上正文",
            read_applied=lambda _item: "上次生效",
        )
        item = ConfigRef("chat", "persona")
        field = _field("persona", "", str, template="persona.md")
        field.label = "对话"
        row = file_row.ConfigFileRow(field)
        row.bind(view, item)
        with (
            patch.object(file_row, "open_directory") as open_dir,
            patch.object(file_row.NoticeDialog, "require") as require,
            patch.object(file_row.FileResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()
        open_dir.assert_called_once_with(target.parent)
        require.assert_called_once_with(
            SETTINGS_DIALOG.file_open_file_tip.format(
                label="对话", name="main.md", button=NOTICE_DIALOG.ok_text
            ),
            parent=row.window(),
            on_top=True,
            activate=False,
        )
        resolve.assert_called_once_with(
            "上次生效",
            "盘上正文",
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_file,
            parent=row.window(),
            view=view,
            item=item,
        )

    def test_present_keeps_topmost_and_quiet(self) -> None:
        """present 走短暂置顶，activate 为假时不抢前台"""
        from PySide6.QtCore import QTimer

        from ui._primitives import BaseDialog

        dialog = BaseDialog(title="提示")
        self.addCleanup(dialog.deleteLater)
        QTimer.singleShot(0, dialog.reject)
        with patch("ui._primitives._dialog.drop_topmost"):
            dialog.present(on_top=True, activate=False)
        self.assertTrue(dialog.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
        self.assertTrue(
            dialog.testAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        )

    def test_topmost_drops_after_show(self) -> None:
        """短暂置顶到点走系统层摘旗，窗不关也不藏"""
        from PySide6.QtTest import QTest

        from ui._primitives import BaseDialog

        dialog = BaseDialog(title="提示")
        self.addCleanup(dialog.deleteLater)
        dialog._hold_on_top(50)
        self.assertTrue(dialog.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)

        dialog.show()
        with patch("ui._primitives._dialog.drop_topmost") as drop:
            QTest.qWait(150)

        drop.assert_called_once_with(int(dialog.winId()))
        self.assertTrue(dialog.isVisible())

    def test_file_open_missing_reports_and_stops(self) -> None:
        view = SimpleNamespace(text_path=lambda _item: None)
        field = _field("persona", "", str, template="persona.md")
        field.label = "对话"
        row = file_row.ConfigFileRow(field)
        row.bind(view, ConfigRef("chat", "persona"))
        with (
            patch.object(file_row.NoticeDialog, "notify") as notify,
            patch.object(file_row, "open_directory") as open_dir,
            patch.object(file_row.FileResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()
        notify.assert_called_once_with(
            SETTINGS_DIALOG.file_read_fail.format(label="对话"), parent=row.window()
        )
        open_dir.assert_not_called()
        resolve.assert_not_called()

    def test_file_open_deleted_meanwhile_reports(self) -> None:
        """确认后文件被删掉的，按读取失败收场"""
        stage = tempfile.TemporaryDirectory(prefix="finshin-open-")
        self.addCleanup(stage.cleanup)
        target = Path(stage.name) / "config" / "main.md"
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=MagicMock(),
        )
        row = file_row.ConfigFileRow(_field("persona", "", str, template="persona.md"))
        row.bind(view, ConfigRef("chat", "persona"))

        def confirm(*args: object, **kwargs: object) -> None:
            target.unlink()

        with (
            patch.object(file_row, "open_directory"),
            patch.object(file_row.NoticeDialog, "require", side_effect=confirm),
            patch.object(file_row.NoticeDialog, "notify") as notify,
            patch.object(file_row.FileResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()
        self.assertTrue(target.parent.is_dir())
        view.read_text.assert_not_called()
        notify.assert_called_once_with(
            SETTINGS_DIALOG.file_read_fail.format(label=""), parent=row.window()
        )
        resolve.assert_not_called()

    def test_file_open_creates_missing_dir_and_file(self) -> None:
        """没落过盘的项打开前先补齐目录与空文件"""
        stage = tempfile.TemporaryDirectory(prefix="finshin-open-")
        self.addCleanup(stage.cleanup)
        target = Path(stage.name) / "config" / "demo" / "main.md"
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "",
            read_applied=lambda _item: None,
        )
        row = file_row.ConfigFileRow(_field("demo", "", str, template="demo.md"))
        row.bind(view, ConfigRef("proxy", "demo"))
        with (
            patch.object(file_row, "open_directory") as open_dir,
            patch.object(file_row.NoticeDialog, "require"),
            patch.object(file_row.NoticeDialog, "notify") as notify,
            patch.object(
                file_row.FileResolveDialog,
                "resolve",
                wraps=file_row.FileResolveDialog.resolve,
            ) as resolve,
        ):
            row.findChildren(QPushButton)[2].click()
        self.assertTrue(target.is_file())
        open_dir.assert_called_once_with(target.parent)
        notify.assert_called_once_with(
            SETTINGS_DIALOG.file_resolve_same, parent=row.window()
        )
        resolve.assert_called_once_with(
            "",
            "",
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_file,
            parent=row.window(),
            view=view,
            item=ConfigRef("proxy", "demo"),
        )

    def test_file_open_directory_failure_reports(self) -> None:
        stage = tempfile.TemporaryDirectory(prefix="finshin-open-")
        self.addCleanup(stage.cleanup)
        target = Path(stage.name) / "config" / "main.md"
        view = SimpleNamespace(text_path=lambda _item: target)
        field = _field("persona", "", str, template="persona.md")
        field.label = "对话"
        row = file_row.ConfigFileRow(field)
        row.bind(view, ConfigRef("chat", "persona"))
        with (
            patch.object(file_row, "open_directory", side_effect=OSError("被占用")),
            patch.object(file_row.NoticeDialog, "require") as require,
            patch.object(file_row.NoticeDialog, "notify") as notify,
            patch.object(file_row.FileResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()
        notify.assert_called_once_with(
            SETTINGS_DIALOG.file_open_dir_fail.format(label="对话"), parent=row.window()
        )
        require.assert_not_called()
        resolve.assert_not_called()

    def test_file_open_confirmed_unchanged_resolves_as_same(self) -> None:
        target = MagicMock(spec=Path)
        target.name = "main.md"
        target.parent = MagicMock()
        target.is_file.return_value = True
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "上次生效",
            read_applied=lambda _item: "上次生效",
        )
        row = file_row.ConfigFileRow(_field("persona", "", str, template="persona.md"))
        row.bind(view, ConfigRef("chat", "persona"))
        with (
            patch.object(file_row, "open_directory"),
            patch.object(file_row.NoticeDialog, "require"),
            patch.object(file_row.NoticeDialog, "notify") as notify,
            patch.object(
                file_row.FileResolveDialog,
                "resolve",
                wraps=file_row.FileResolveDialog.resolve,
            ) as resolve,
        ):
            row.findChildren(QPushButton)[2].click()
        notify.assert_called_once_with(
            SETTINGS_DIALOG.file_resolve_same, parent=row.window()
        )
        resolve.assert_called_once_with(
            "上次生效",
            "上次生效",
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_file,
            parent=row.window(),
            view=view,
            item=ConfigRef("chat", "persona"),
        )

    def test_file_open_empty_disk_resolves_as_changed(self) -> None:
        target = MagicMock(spec=Path)
        target.name = "main.md"
        target.parent = MagicMock()
        target.is_file.return_value = True
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=lambda _item: "",
            read_applied=lambda _item: "上次生效",
        )
        row = file_row.ConfigFileRow(_field("persona", "", str, template="persona.md"))
        row.bind(view, ConfigRef("chat", "persona"))
        with (
            patch.object(file_row, "open_directory"),
            patch.object(file_row.NoticeDialog, "require"),
            patch.object(file_row.NoticeDialog, "notify") as notify,
            patch.object(file_row.FileResolveDialog, "resolve") as resolve,
        ):
            row.findChildren(QPushButton)[2].click()
        notify.assert_not_called()
        resolve.assert_called_once_with(
            "上次生效",
            "",
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_file,
            parent=row.window(),
            view=view,
            item=ConfigRef("chat", "persona"),
        )

    def test_file_open_rereads_after_confirmation(self) -> None:
        target = MagicMock(spec=Path)
        target.name = "main.md"
        target.parent = MagicMock()
        target.is_file.return_value = True
        view = SimpleNamespace(
            text_path=lambda _item: target,
            read_text=MagicMock(return_value="盘上正文"),
            read_applied=lambda _item: "上次生效",
        )
        row = file_row.ConfigFileRow(_field("persona", "", str, template="persona.md"))
        row.bind(view, ConfigRef("chat", "persona"))

        def confirm(*args: object, **kwargs: object) -> None:
            view.read_text.assert_not_called()

        with (
            patch.object(file_row, "open_directory"),
            patch.object(file_row.NoticeDialog, "require", side_effect=confirm),
            patch.object(file_row.NoticeDialog, "notify") as notify,
            patch.object(file_row.FileResolveDialog, "resolve") as resolve,
        ):
            row._on_open_file_clicked()
        self.assertEqual(view.read_text.call_count, 1)
        notify.assert_not_called()
        resolve.assert_called_once_with(
            "上次生效",
            "盘上正文",
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_file,
            parent=row.window(),
            view=view,
            item=ConfigRef("chat", "persona"),
        )

    def test_source_view_invalid_utf8_reads_as_empty(self) -> None:
        view = SourceConfigView(MagicMock(), "plugin.ai")
        with (
            patch.object(view, "text_path", return_value=Path("main.md")),
            patch.object(
                Path,
                "read_text",
                side_effect=UnicodeDecodeError("utf-8", b"\xff", 0, 1, "invalid"),
            ),
        ):
            self.assertEqual(view.read_text(ConfigRef("chat", "persona")), "")

    def test_file_template_uses_passed_baseline(self) -> None:
        view = SimpleNamespace(
            template_text=lambda _item: "内置模板",
            field_label=lambda _item: "对话",
            field_desc=lambda _item: "",
        )
        item = ConfigRef("chat", "persona")
        dialog = file_edit.FileEditorDialog("编辑中", "当前基准", view, item)
        self.addCleanup(dialog.deleteLater)
        with patch.object(file_edit.FileResolveDialog, "resolve") as resolve:
            dialog._on_use_template()
        resolve.assert_called_once_with(
            "当前基准",
            "内置模板",
            SETTINGS_DIALOG.file_label_active,
            SETTINGS_DIALOG.file_label_template,
            parent=None,
            view=view,
            item=item,
        )

    def test_tab_mounts_every_file_field_in_declaration_order(self) -> None:
        first = _field("first", "", str, template="first.md")
        first.label = "第一份"
        value = _field("value", "", str)
        second = _field("second", "", str, template="second.txt")
        second.label = "第二份"
        tab = TabSchema("字段", "data", "plugin.ai", "AI", (first, value, second))
        builder = settings_mod._chrome.ChromeBuilder.__new__(
            settings_mod._chrome.ChromeBuilder
        )
        builder._fields = MagicMock()
        builder._fields.build.return_value = QWidget()
        builder._errors = {}
        view = SimpleNamespace()
        with (
            patch.object(settings_mod._chrome, "current_plan", return_value=None),
            patch.object(
                settings_mod._chrome, "config_view", return_value=view
            ) as view_factory,
        ):
            page = builder._create_tab(tab)
        self.addCleanup(page.deleteLater)
        rows = page.findChildren(file_row.ConfigFileRow)
        self.assertEqual(
            [row.layout().itemAt(0).widget().text() for row in rows],
            ["第一份", "第二份"],
        )
        self.assertEqual(
            [row._item for row in rows],
            [ConfigRef("data", "first"), ConfigRef("data", "second")],
        )
        self.assertEqual(view_factory.call_count, 2)
        builder._fields.build.assert_called_once_with(tab, value, {})

    def test_probe_plans_receives_source_section_values(self) -> None:
        item = ConfigRef("api", "url")
        seen: list[object] = []
        spec = ConnectionPlanSpec(
            run=lambda ctx: seen.append(ctx) or "plan", covers=(item,)
        )
        plan = SectionTable(
            (SourceEntry(SourceKind.PLUGIN, "ai", "AI", (), plan_specs=(spec,)),)
        )
        values = {"plugin.ai.api": {"url": "endpoint"}}
        tab = TabSchema("接口", "api", "plugin.ai", "AI", ())
        dialog = SimpleNamespace(_schema=(tab,), get_modified_config=lambda: values)

        with (
            patch.object(settings_mod._dialog, "current_plan", return_value=plan),
            patch.object(settings_mod._dialog, "read_token", return_value="token"),
            patch.object(
                settings_mod._dialog, "detect_system_proxy", return_value="proxy"
            ),
        ):
            plans = settings_mod.SettingsDialog.probe_plans(
                dialog, "plugin.ai", frozenset((item,)), values
            )

        self.assertEqual(plans, ("plan",))
        self.assertEqual(seen[0].data, {"api": values["plugin.ai.api"]})
        self.assertEqual(str(seen[0].source), "plugin.ai")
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
            (fields[2], _TextInput, QLineEdit),
            (fields[3], _TextInput, QTextEdit),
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

    def test_profile_form_puts_owner_above_remark(self) -> None:
        """新建与编辑实例窗的主人 id 行在备注名上方"""
        dialog = _ProfileFormDialog("表单")
        self.addCleanup(dialog.deleteLater)
        layout = dialog._credential_box.layout()
        self.assertLess(layout.indexOf(dialog._owner), layout.indexOf(dialog._remark))
