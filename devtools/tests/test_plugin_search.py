"""组件面板的搜索与安装刷新

- 名称与命令按列匹配，命令可带斜杠，隐藏行保留选择
- 安装刷新保留输入、勾选与滚动位置，在线行不参与冲突和保存
- 随包、源码、同名和拒载行不作为未装件
- 离线仍能保存，接口包只读，适配器可按版本查找
"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from system.profile_env import set_profile

set_profile("tg.000000")

from PySide6.QtWidgets import QApplication, QCheckBox, QPushButton

from finshin_sdk.contracts import (
    CommandHelp,
    PluginDeclaration,
    PluginManifestDTO,
    SectionHelp,
)
from services.catalog import Catalog, ReleaseRow
from services.env_setup.platform_rows import (
    ComponentBucket,
    ComponentRow,
    ComponentSource,
)
from skin.messages import PlatformMessage as M
from skin.messages import PluginMessage as P
from ui._guide import _panel, _platform, _platform_block
from ui._guide._catalog_dialog import CatalogTask
from ui._guide._conflict import _command_lines
from ui._primitives import MarqueeLabel, SearchRow


def _manifest(
    name: str, cmd: str = "", *, version: str = "1.0", bundled: bool = False
) -> PluginManifestDTO:
    commands = (CommandHelp(cmd=cmd, desc="回一声"),) if cmd else ()
    declaration = PluginDeclaration(
        title=name,
        summary="测试",
        help=(SectionHelp(section="样例", commands=commands),),
    )
    return PluginManifestDTO(name, (), declaration, bundled=bundled, version=version)


def _release(name: str, requires: str = ">=0.4") -> ReleaseRow:
    return ReleaseRow(f"finshin-plugin-{name}", "1.9", "", "1" * 64, requires)


class TestPanel(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self) -> None:
        self.local = [
            _manifest("甲", "Ping"),
            _manifest("乙", "Ping"),
            _manifest("源码", version=""),
            _manifest("help", bundled=True),
        ]
        self.sdk = ComponentRow(
            "",
            "finshin-sdk",
            ComponentSource.INSTALLED,
            "0.4.0",
            "",
            _release("sdk"),
            ComponentBucket.LOCAL,
        )
        self.catalog = Catalog(
            self.sdk.release,
            {},
            (),
            {
                "demo": _release("demo"),
                "bad": _release("bad", ""),
                "broken": _release("broken"),
            },
        )
        self.enterContext(
            patch.object(CatalogTask, "start", lambda task: task.finished.emit())
        )
        self.enterContext(
            patch.object(_panel, "component_rows", return_value=(self.sdk,))
        )
        self.enterContext(
            patch.object(_panel, "load_manifests", return_value=self.local)
        )
        self.enterContext(
            patch.object(_panel, "load_instance_enabled", return_value=frozenset())
        )
        self.enterContext(
            patch.object(_panel, "state_path_of", return_value=Path("unused"))
        )
        self.enterContext(
            patch.object(
                _panel,
                "installed_version",
                side_effect=lambda name: "1.0" if name.endswith("broken") else "",
            )
        )
        self.enterContext(
            patch.object(
                _panel, "take_rejections", return_value=[("broken", "声明不合法")]
            )
        )
        self.enterContext(
            patch.object(
                _panel, "shadowed_plugins", return_value=[(_manifest("甲"), "甲")]
            )
        )
        self.dialog = _panel._PluginPanelDialog("tg.000000")
        self.dialog.show()
        self.addCleanup(self.dialog.reject)
        self.search = self.dialog.search
        self.rows = self.search.rows
        self.assertFalse(self.dialog._save.isEnabled())

    def _read(self) -> None:
        self.dialog._task.reported.emit(self.catalog, "")
        self.app.processEvents()

    def _visible(self) -> list[str]:
        return [
            self.rows.item(i).text() or "*"
            for i in range(self.rows.count())
            if not self.rows.item(i).isHidden()
        ]

    def _check(self, name: str) -> QCheckBox:
        return self.rows.itemWidget(self.dialog._items[name]).findChild(QCheckBox)

    def test_minimum_row_height(self) -> None:
        self.dialog.resize(self.dialog.minimumSize())
        self._read()
        self.search._status.setCurrentText(M.ALL)
        self.app.processEvents()
        for row in self.rows.findChildren(SearchRow):
            for label in row.findChildren(MarqueeLabel):
                self.assertGreaterEqual(
                    label.height(), label.sizeHint().height(), label.toolTip()
                )

    def test_names_and_commands(self) -> None:
        self._read()
        self.assertEqual(self._visible(), [M.HEAD_LOCAL] + ["*"] * 6)
        self.search._scope.setCurrentText(P.SEARCH_SCOPE_CMD)
        for query in ("  PI  ", "/pin", "ping"):
            self.search._edit.setText(query)
            self.assertEqual(self._visible(), [M.HEAD_LOCAL, "*", "*"])
        self.search._scope.setCurrentText(M.NAME)
        self.assertTrue(self.search._tip.isVisible())
        self.assertEqual(self.search._tip.text(), P.SEARCH_EMPTY)
        self.search._edit.clear()
        self.assertFalse(self.search._tip.isVisible())
        self.search._status.setCurrentText(M.ALL)
        self.search._edit.setText("e")
        self.assertEqual(self._visible(), [M.HEAD_LOCAL, "*", "*", M.HEAD_ONLINE, "*"])
        self.search._status.setCurrentText(M.HEAD_ONLINE)
        self.assertEqual(self.search._scope.findText(P.SEARCH_SCOPE_CMD), -1)
        self.assertTrue(self.rows.itemWidget(self.dialog._items["甲"]).isHidden())

    def test_conflicts_and_save(self) -> None:
        self._read()
        self._check("甲").click()
        self.assertIsNone(self._check("乙"))
        self.assertIsNone(self._check("help"))
        self.assertEqual(self.dialog._checked_names(), ["甲"])
        self._check("甲").click()
        self.assertIsNotNone(self._check("乙"))
        self._check("乙").click()
        self.search._status.setCurrentText(M.HEAD_ONLINE)
        with (
            patch.object(_panel, "save_state") as save,
            patch.object(_panel, "settle_disabled"),
            patch.object(_panel, "dev_mode", return_value=True),
        ):
            self.dialog._save.click()
        self.assertEqual(save.call_args.args[1], ["乙"])
        self.assertEqual(save.call_args.args[2], _panel.catalog_digest(self.local))

    def test_install_and_refresh(self) -> None:
        self.local.extend(_manifest(f"demo{i}") for i in range(15))
        self._read()
        self._check("甲").click()
        self.search._status.setCurrentText(M.ALL)
        self.search._edit.setText("demo")
        self.app.processEvents()
        bar = self.rows.verticalScrollBar()
        bar.setValue(60)
        self.assertEqual(bar.value(), 60)

        def install(done, targets):
            self.assertEqual(targets, [self.catalog.plugins["demo"]])
            self.local.append(_manifest("demo", version="1.9"))
            done()

        with patch.object(_platform_block, "install_flow", side_effect=install) as flow:
            button = next(
                b
                for b in self.rows.findChildren(QPushButton)
                if b.text() == M.BTN_INSTALL and b.isVisible()
            )
            button.click()
            flow.assert_called_once()
        self.app.processEvents()
        self.assertEqual(bar.value(), 60)
        self.assertEqual(self.search._edit.text(), "demo")
        self.assertEqual(self.dialog._checked_names(), ["甲"])
        self.assertFalse(self._check("demo").isChecked())
        self.assertNotIn(M.HEAD_ONLINE, self._visible())

    def test_rejected_source_missing_requirement(self) -> None:
        self._read()
        labels = [
            w.toolTip()
            for row in self.rows.findChildren(SearchRow)
            for w in row.findChildren(MarqueeLabel)
        ]
        self.assertTrue(any("声明不合法" in label for label in labels))
        self.assertIn(M.INCOMPLETE, labels)
        self.assertTrue(any(M.SOURCE in label for label in labels))
        self.search._status.setCurrentText(M.HEAD_ONLINE)
        self.assertEqual(self._visible(), [M.HEAD_ONLINE, "*", "*"])
        self.assertEqual(
            sorted(
                b.isEnabled()
                for b in self.rows.findChildren(QPushButton)
                if b.isVisible() and b.text() == M.BTN_INSTALL
            ),
            [False, True],
        )

    def test_empty_local(self) -> None:
        self.local.clear()
        with (
            patch.object(_panel, "shadowed_plugins", return_value=[]),
            patch.object(_panel, "installed_version", return_value=""),
        ):
            self._read()
        self.assertTrue(self.search._tip.isVisible())
        self.assertEqual(self.search._tip.text(), P.EMPTY_LOCAL)

    def test_offline(self) -> None:
        self.dialog._task.reported.emit(None, "离线")
        self.assertTrue(self.dialog._save.isEnabled())
        self.assertNotIn(M.HEAD_ONLINE, self.search._groups)
        self.assertEqual(self.dialog._note.text(), "离线")

    def test_platform_filter(self) -> None:
        row = ComponentRow(
            "tg",
            "finshin-adapter-tg",
            ComponentSource.TREE_ONLY,
            "",
            "",
            _release("tg"),
            ComponentBucket.LOCAL,
        )
        with patch.object(_platform, "component_rows", return_value=(self.sdk, row)):
            dialog = _platform._PlatformDialog()
            dialog.show()
            self.addCleanup(dialog.reject)
            dialog._task.reported.emit(self.catalog, "")
            self.app.processEvents()
            self.assertEqual(
                [
                    b.text()
                    for b in dialog.search.rows.findChildren(QPushButton)
                    if b.isVisible()
                ],
                [M.BTN_OTHER_VERSIONS],
            )
            dialog.search._status.setCurrentText(M.HEAD_ONLINE)
            dialog.search._scope.setCurrentText(M.LABEL_VERSION)
            dialog.search._edit.setText("1.9")
            self.assertFalse(dialog.search._tip.isVisible())
            dialog.search._edit.setText(M.LOCAL_VERSION)
            self.assertTrue(dialog.search._tip.isVisible())
            dialog.search._edit.setText("tg")
            self.assertTrue(dialog.search._tip.isVisible())

    def test_commands(self) -> None:
        self.assertEqual(
            _command_lines(self.local[0]),
            [P.COMMAND_LINE.format(cmd="Ping", desc="回一声")],
        )
        self.assertEqual(_command_lines(self.local[2]), [P.COMMAND_NONE])
