"""配置输入控件与字段装配

- 文本输入按单行和多行选控件并保持取值回填语义
- 文件入口行预览注入主人，编辑未改仅通知，改动后进复核
- 打开本地文件按盘上态给出复核结果，缺文件时报错收手
- 文件模板以传入基线为准，探测计划收到来源段取值"""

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

from PySide6.QtWidgets import (
    QApplication,
    QLineEdit,
    QPushButton,
    QTextEdit,
)

from finshin_sdk.contracts import ConnectionPlanSpec
from finshin_sdk.domain.config import ConfigRef
from skin.theme import (
    NOTICE_DIALOG,
    SETTINGS_DIALOG,
)
from ui._dialogs import _file_row as file_row
from ui._dialogs import _settings as settings_mod
from ui._dialogs._file import _edit as file_edit
from ui._dialogs._settings._inputs import (
    _TextInput,
)
from utils.config import (
    FieldSchema,
    SectionTable,
    SourceEntry,
    SourceKind,
    TabSchema,
)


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
