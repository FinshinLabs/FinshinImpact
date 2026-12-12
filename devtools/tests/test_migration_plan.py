"""迁移计划执行用例

- 配置计划按前后地址做改名、删除与补值，目标已有非空值优先，键名目标为空时由旧值补
- 文件计划先整份预检，冲突三态各自落盘或按停
- 计划形状不合规即跳过该实例
- 宿主库结构只交删除声明，先账本表与索引，再列，最后子表与主表
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from finshin_sdk.migration import (
    ConfigAddress,
    ConfigChange,
    DbChange,
    DbTarget,
    PathChange,
)
from system._migration_runner import ConflictDecision, MigrationAborted, apply_plan
from system._migration_runner._runner import _Instance, load_versions

_ADDRESS = ConfigAddress


class _Base(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def apply(
        self,
        document: dict,
        plan: tuple,
        resolver=None,
    ) -> bool:
        instance = _Instance(root=self.root, document=document)
        return apply_plan(instance, plan, lambda line: None, resolver)


class TestConfigPlan(_Base):
    """配置声明的改名、删除与补值"""

    def test_key_rename_target_wins_and_keeps_notes(self) -> None:
        """键改名遇同名新键保留新值，段说明不动"""
        document = {
            "source": [
                {
                    "id": "demo",
                    "proxy": {
                        "old": "a",
                        "new": "b",
                        "notes": {"k": "v"},
                    },
                }
            ]
        }
        plan = (
            ConfigChange(
                _ADDRESS("demo", "proxy", "old"), _ADDRESS("demo", "proxy", "new")
            ),
        )
        self.assertTrue(self.apply(document, plan))
        values = document["source"][0]["proxy"]
        self.assertEqual(values["new"], "b")
        self.assertNotIn("old", values)
        self.assertEqual(values["notes"], {"k": "v"})

    def test_key_rename_fills_empty_string_target(self) -> None:
        """键改名遇空串目标时用旧值填入"""
        document = {
            "source": [
                {
                    "id": "demo",
                    "proxy": {
                        "old": "a",
                        "new": "",
                    },
                }
            ]
        }
        plan = (
            ConfigChange(
                _ADDRESS("demo", "proxy", "old"), _ADDRESS("demo", "proxy", "new")
            ),
        )
        self.assertTrue(self.apply(document, plan))
        values = document["source"][0]["proxy"]
        self.assertEqual(values["new"], "a")
        self.assertNotIn("old", values)

    def test_section_rename_merges_with_target_wins(self) -> None:
        """段改名整段并入，同名键与说明以目标为准"""
        document = {
            "source": [
                {
                    "id": "demo",
                    "old": {"a": 1, "notes": {"from": "old"}},
                    "new": {"a": 2, "notes": {"from": "new"}},
                }
            ]
        }
        plan = (ConfigChange(_ADDRESS("demo", "old"), _ADDRESS("demo", "new")),)
        self.assertTrue(self.apply(document, plan))
        block = document["source"][0]
        self.assertNotIn("old", block)
        self.assertEqual(block["new"]["a"], 2)
        self.assertEqual(block["new"]["notes"], {"from": "new"})

    def test_source_rename_merges_and_cleans_empty_notes(self) -> None:
        """来源改名整块并入，目标空说明合并后清掉"""
        document = {
            "source": [
                {"id": "old", "s": {"a": 1}, "notes": {"x": 1}},
                {"id": "new", "s": {"a": 2}, "notes": {}},
            ]
        }
        plan = (ConfigChange(_ADDRESS("old"), _ADDRESS("new")),)
        self.assertTrue(self.apply(document, plan))
        blocks = document["source"]
        self.assertEqual([block["id"] for block in blocks], ["new"])
        self.assertEqual(blocks[0]["s"]["a"], 2)
        self.assertNotIn("notes", blocks[0])

    def test_delete_only_key(self) -> None:
        """删除只动点名的那把钥匙"""
        document = {
            "source": [{"id": "demo", "s": {"gone": 1, "keep": 2, "notes": {"k": "v"}}}]
        }
        plan = (ConfigChange(_ADDRESS("demo", "s", "gone"), None),)
        self.assertTrue(self.apply(document, plan))
        values = document["source"][0]["s"]
        self.assertNotIn("gone", values)
        self.assertEqual(values["keep"], 2)
        self.assertEqual(values["notes"], {"k": "v"})

    def test_fill_key_only_when_missing_or_empty(self) -> None:
        """缺键、空白串与空容器补值，零与假保持原样"""
        document = {
            "source": [
                {
                    "id": "demo",
                    "s": {
                        "blank": "",
                        "none": None,
                        "items": [],
                        "zero": 0,
                        "flag": False,
                    },
                }
            ]
        }
        plan = (
            ConfigChange(None, _ADDRESS("demo", "s", "blank"), "d"),
            ConfigChange(None, _ADDRESS("demo", "s", "none"), "d"),
            ConfigChange(None, _ADDRESS("demo", "s", "items"), ["d"]),
            ConfigChange(None, _ADDRESS("demo", "s", "missing"), "d"),
            ConfigChange(None, _ADDRESS("demo", "s", "zero"), "d"),
            ConfigChange(None, _ADDRESS("demo", "s", "flag"), "d"),
        )
        self.assertTrue(self.apply(document, plan))
        values = document["source"][0]["s"]
        self.assertEqual(values["blank"], "d")
        self.assertEqual(values["none"], "d")
        self.assertEqual(values["items"], ["d"])
        self.assertEqual(values["missing"], "d")
        self.assertEqual(values["zero"], 0)
        self.assertEqual(values["flag"], False)

    def test_fill_section_only_missing_or_empty(self) -> None:
        """整段补默认只碰缺键与空值"""
        document = {"source": [{"id": "demo", "s": {"a": "x", "b": "", "c": None}}]}
        plan = (
            ConfigChange(
                None,
                _ADDRESS("demo", "s"),
                {"a": "d", "b": "d", "c": "d", "d": "d"},
            ),
        )
        self.assertTrue(self.apply(document, plan))
        values = document["source"][0]["s"]
        self.assertEqual(values, {"a": "x", "b": "d", "c": "d", "d": "d"})

    def test_fill_conditions_gate(self) -> None:
        """条件全部成立才补值，键相对目标段算"""
        document = {"source": [{"id": "demo", "s": {"a": "x", "b": ""}}]}
        plan = (
            ConfigChange(
                None,
                _ADDRESS("demo", "s", "c"),
                "d",
                requires_present=("a",),
                requires_absent=("b",),
            ),
        )
        self.assertTrue(self.apply(document, plan))
        self.assertEqual(document["source"][0]["s"]["c"], "d")

        document["source"][0]["s"]["a"] = ""
        self.assertFalse(self.apply(document, plan))

    def test_fill_does_not_create_source_or_section(self) -> None:
        """来源或段不在即不补，也不新建"""
        document = {"source": [{"id": "demo"}]}
        plan = (ConfigChange(None, _ADDRESS("demo", "s", "a"), "d"),)
        self.assertFalse(self.apply(document, plan))
        self.assertEqual(document, {"source": [{"id": "demo"}]})

    def test_report_lines_are_generic(self) -> None:
        """补值说明不复制字段内容"""
        document = {"source": [{"id": "demo", "s": {}}]}
        lines: list[str] = []
        instance = _Instance(root=self.root, document=document)
        plan = (ConfigChange(None, _ADDRESS("demo", "s"), {"a": "secret"}),)
        self.assertTrue(apply_plan(instance, plan, lines.append))
        self.assertEqual(lines, ["demo.s 补默认值"])
        self.assertNotIn("secret", "\n".join(lines))


class TestPathPlan(_Base):
    """文件搬移的预检、三态与删除"""

    def _write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _resolver(self, choice: ConflictDecision):
        return lambda name, ledger, old, new: choice

    def test_keep_new_deletes_old(self) -> None:
        """否＝保留新件并删旧件"""
        old = self._write("old/a.txt", "old")
        new = self._write("new/a.txt", "new")
        plan = (PathChange("old/a.txt", "new/a.txt"),)
        self.assertTrue(self.apply({}, plan, self._resolver(ConflictDecision.KEEP_NEW)))
        self.assertFalse(old.exists())
        self.assertEqual(new.read_text(encoding="utf-8"), "new")

    def test_overwrite_backs_up_new_location(self) -> None:
        """是＝先备份新件再覆盖，旧件删掉"""
        old = self._write("old/a.txt", "old")
        new = self._write("new/a.txt", "new")
        plan = (PathChange("old/a.txt", "new/a.txt"),)
        self.assertTrue(
            self.apply({}, plan, self._resolver(ConflictDecision.OVERWRITE))
        )
        self.assertFalse(old.exists())
        self.assertEqual(new.read_text(encoding="utf-8"), "old")
        backup = self.root / "new" / "a.txt.bak"
        self.assertEqual(backup.read_text(encoding="utf-8"), "new")

    def test_overwrite_uses_next_backup_name(self) -> None:
        """已有 .bak 时备份顺延到 .bak.1"""
        self._write("old/a.txt", "old")
        self._write("new/a.txt", "new")
        self._write("new/a.txt.bak", "first")
        plan = (PathChange("old/a.txt", "new/a.txt"),)
        self.assertTrue(
            self.apply({}, plan, self._resolver(ConflictDecision.OVERWRITE))
        )
        self.assertEqual(
            (self.root / "new" / "a.txt.bak.1").read_text(encoding="utf-8"), "new"
        )
        self.assertEqual(
            (self.root / "new" / "a.txt.bak").read_text(encoding="utf-8"), "first"
        )

    def test_abort_leaves_both_files(self) -> None:
        """取消＝整份停下，两边都原样"""
        old = self._write("old/a.txt", "old")
        new = self._write("new/a.txt", "new")
        plan = (PathChange("old/a.txt", "new/a.txt"),)
        with self.assertRaises(MigrationAborted):
            self.apply({}, plan, self._resolver(ConflictDecision.ABORT))
        self.assertEqual(old.read_text(encoding="utf-8"), "old")
        self.assertEqual(new.read_text(encoding="utf-8"), "new")
        self.assertFalse((self.root / "new" / "a.txt.bak").exists())

    def test_conflict_without_resolver_aborts(self) -> None:
        """没人拍板的冲突按停"""
        self._write("old/a.txt", "old")
        self._write("new/a.txt", "new")
        plan = (PathChange("old/a.txt", "new/a.txt"),)
        with self.assertRaises(MigrationAborted):
            self.apply({}, plan)

    def test_preflight_abort_lands_nothing(self) -> None:
        """后一步冲突按停，前一步也不落地"""
        self._write("m1.txt", "one")
        self._write("m2.txt", "two")
        self._write("n2.txt", "other")
        plan = (
            PathChange("m1.txt", "n1.txt"),
            PathChange("m2.txt", "n2.txt"),
        )

        def resolver(name, ledger, old, new):
            return ConflictDecision.ABORT

        with self.assertRaises(MigrationAborted):
            self.apply({}, plan, resolver)
        self.assertTrue((self.root / "m1.txt").exists())
        self.assertFalse((self.root / "n1.txt").exists())
        self.assertTrue((self.root / "m2.txt").exists())

    def test_same_content_deletes_duplicate(self) -> None:
        """两处同内容即删旧件，不问人"""
        self._write("old/a.txt", "same")
        self._write("new/a.txt", "same")
        plan = (PathChange("old/a.txt", "new/a.txt"),)
        self.assertTrue(self.apply({}, plan))
        self.assertFalse((self.root / "old" / "a.txt").exists())
        self.assertEqual(
            (self.root / "new" / "a.txt").read_text(encoding="utf-8"), "same"
        )

    def test_missing_old_is_skipped(self) -> None:
        """旧件不在即跳过，目标不动"""
        self._write("new/a.txt", "new")
        plan = (PathChange("old/a.txt", "new/a.txt"),)
        self.assertFalse(self.apply({}, plan, self._resolver(ConflictDecision.ABORT)))
        self.assertEqual(
            (self.root / "new" / "a.txt").read_text(encoding="utf-8"), "new"
        )

    def test_move_creates_parent(self) -> None:
        """目标父目录缺时先建再搬"""
        self._write("old/a.txt", "old")
        plan = (PathChange("old/a.txt", "new/deep/a.txt"),)
        self.assertTrue(self.apply({}, plan))
        self.assertFalse((self.root / "old" / "a.txt").exists())
        self.assertEqual(
            (self.root / "new" / "deep" / "a.txt").read_text(encoding="utf-8"), "old"
        )

    def test_delete_file_and_empty_dir(self) -> None:
        """删文件与空目录，非空目录跳过"""
        self._write("gone.txt", "x")
        self._write("empty/keep.txt", "")
        (self.root / "empty" / "keep.txt").unlink()
        plan = (PathChange("gone.txt", None), PathChange("empty", None))
        self.assertTrue(self.apply({}, plan))
        self.assertFalse((self.root / "gone.txt").exists())
        self.assertFalse((self.root / "empty").exists())

    def test_non_empty_dir_is_kept(self) -> None:
        """目录里还有东西即不动"""
        self._write("full/a.txt", "x")
        plan = (PathChange("full", None),)
        self.assertFalse(self.apply({}, plan))
        self.assertTrue((self.root / "full" / "a.txt").exists())

    def test_invalid_paths_stop_whole_plan(self) -> None:
        """绝对路径、盘符、反斜杠、上级与空串都在校验拦下"""
        for bad in ("/abs.txt", "C:/abs.txt", "a\\b.txt", "../up.txt", ""):
            with self.subTest(path=bad):
                plan = (
                    PathChange("good.txt", "new.txt"),
                    PathChange(bad, None),
                )
                with self.assertRaises(ValueError):
                    self.apply({}, plan)


class TestPlanValidation(_Base):
    """配置声明与库声明的形状校验"""

    def test_reserved_names_are_rejected(self) -> None:
        """说明与身份名不能当段名或键名"""
        for name in ("notes", "id"):
            with self.subTest(name=name):
                plan = (ConfigChange(None, _ADDRESS("demo", name, "x"), "v"),)
                with self.assertRaises(ValueError):
                    self.apply({"source": [{"id": "demo", name: {}}]}, plan)

    def test_cross_level_rename_is_rejected(self) -> None:
        """段级与键级不能互改"""
        plan = (ConfigChange(_ADDRESS("demo", "s"), _ADDRESS("demo", "s", "k")),)
        with self.assertRaises(ValueError):
            self.apply({}, plan)

    def test_section_delete_is_rejected(self) -> None:
        """删除只许点名到键"""
        plan = (ConfigChange(_ADDRESS("demo", "s"), None),)
        with self.assertRaises(ValueError):
            self.apply({}, plan)

    def test_empty_fill_value_is_rejected(self) -> None:
        """补值本身不能为空"""
        for value in (None, "", [], {}, "   "):
            with self.subTest(value=value):
                plan = (ConfigChange(None, _ADDRESS("demo", "s", "k"), value),)
                with self.assertRaises(ValueError):
                    self.apply({}, plan)


class TestDatabaseDeclaration(unittest.TestCase):
    """宿主库结构声明的形状与顺序"""

    def test_dev10_has_twenty_one_delete_only_entries(self) -> None:
        """21 条声明，先账本与索引，再列，最后子表与主表"""
        (_dev10,) = load_versions()
        plan = _dev10.DATABASE_MIGRATIONS
        self.assertEqual(len(plan), 21)
        self.assertTrue(all(isinstance(change, DbChange) for change in plan))
        kinds = [change.target.kind for change in plan]
        self.assertEqual(kinds.count("table"), 5)
        self.assertEqual(kinds.count("index"), 3)
        self.assertEqual(kinds.count("column"), 13)
        self.assertEqual(plan[0].target.name, "schema_version")
        self.assertEqual(
            [change.target.name for change in plan[1:4]],
            ["idx_task_pending", "idx_task_dedupe", "idx_principal_stale"],
        )
        self.assertEqual(
            [(change.target.table, change.target.name) for change in plan[4:17]],
            [
                ("task", "priority"),
                ("task", "dedupe_key"),
                ("task", "created_at"),
                ("task", "started_at"),
                ("task", "finished_at"),
                ("task", "error"),
                ("principal", "last_active_at"),
                ("principal", "is_active"),
                ("principal", "display_name"),
                ("session", "container_name"),
                ("session", "last_active_at"),
                ("session", "is_active"),
                ("session", "summary"),
            ],
        )

        tail = [change.target for change in plan[-4:]]
        self.assertEqual(
            [(target.kind, target.name) for target in tail],
            [
                ("table", "session_message"),
                ("table", "group_message"),
                ("table", "media_asset"),
                ("table", "session"),
            ],
        )

    def test_database_target_shape(self) -> None:
        """列目标带表名，表与索引不带"""
        (_dev10,) = load_versions()
        for change in _dev10.DATABASE_MIGRATIONS:
            target: DbTarget = change.target
            if target.kind == "column":
                self.assertIsInstance(target.table, str)
            else:
                self.assertIsNone(target.table)


if __name__ == "__main__":
    unittest.main()
