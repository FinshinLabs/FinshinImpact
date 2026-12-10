"""插件迁移执行用例

- 同步入口按登记版本跑库结构声明，动了才提交，先备份后改
- 配置迁移只读版本里的计划，由宿主按目录路径取实例
- 迁移源码里的宿主导入、登记表相对导入与坏版本都包成私有失败
- utils 侧每只插件每进程只跑一次，失败态再加载直接抛
- 迁移失败只记该只，不触发整体缺失
"""

import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

SRC_DIR = Path(__file__).resolve().parents[2] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from system.profile_env import set_profile

set_profile("tg.000000")

from plugin_sink import FakeSink

from exceptions import PluginMigrationError, describe_error
from finshin_sdk.contracts import PluginDeclaration, PluginManifestDTO
from system._migration_runner import (
    PluginMigrationFailure,
    run_plugin_config,
    run_plugin_database,
)
from system._migration_runner._runner import _CONFIG_FAILURES, _CONFIG_MIGRATED
from system.module_mount import mount_package
from utils.plugin import _register

_REGISTRATION = '"""登记表"""\n\nVERSIONS: tuple[str, ...] = ({versions},)\nDATABASE = "db/sessions.db"\n'
_VERSION = """from ._db_drop import DATABASE_MIGRATIONS as DATABASE_MIGRATIONS
"""
_DB_DROP = """from finshin_sdk.migration import DbChange, DbPlan, DbTarget

DATABASE_MIGRATIONS: DbPlan = (
    DbChange(DbTarget(kind="index", name="idx_old_note")),
    DbChange(DbTarget(kind="column", name="body", table="session")),
    DbChange(DbTarget(kind="table", name="old_note")),
)
"""

_CONFIG_REGISTRATION = '"""登记表"""\n\nVERSIONS: tuple[str, ...] = ({versions},)\n'
_CONFIG_VERSION = """from finshin_sdk.migration import ConfigAddress, ConfigChange, MigrationPlan

MIGRATIONS: MigrationPlan = (
    ConfigChange(
        ConfigAddress(source="demo", section="old"),
        ConfigAddress(source="demo", section="new"),
    ),
)
"""


def _write_config_migration(
    root: Path,
    versions: tuple[str, ...],
    version_text: str = "",
) -> Path:
    """造一份带配置计划的插件迁移目录"""
    root.mkdir(parents=True, exist_ok=True)
    declared = ", ".join(f'"{version}"' for version in versions)
    (root / "__init__.py").write_text(
        _CONFIG_REGISTRATION.format(versions=declared), encoding="utf-8"
    )
    for version in versions:
        folder = root / version
        folder.mkdir()
        (folder / "__init__.py").write_text(
            version_text or _CONFIG_VERSION, encoding="utf-8"
        )
    return root


def _write_migration(
    root: Path, versions: tuple[str, ...], db_drop_text: str = ""
) -> Path:
    """造一份带库结构声明的插件迁移目录"""
    root.mkdir(parents=True, exist_ok=True)
    declared = ", ".join(f'"{version}"' for version in versions)
    (root / "__init__.py").write_text(
        _REGISTRATION.format(versions=declared), encoding="utf-8"
    )
    for version in versions:
        folder = root / version
        folder.mkdir()
        (folder / "__init__.py").write_text(_VERSION, encoding="utf-8")
        (folder / "_db_drop.py").write_text(db_drop_text or _DB_DROP, encoding="utf-8")
    return root


def _manifest(name: str, entry: str, *, bundled: bool = False) -> PluginManifestDTO:
    """造一份迁移用例要读的加载记录"""
    return PluginManifestDTO(
        name=name,
        deps=(),
        declaration=PluginDeclaration(title=name, summary=name),
        entry=entry,
        bundled=bundled,
    )


def _forget_migration_packages() -> None:
    """清掉本进程缓存的插件迁移包，例与例不共享模块"""
    for key in list(sys.modules):
        if key.startswith("_plugin_migration_"):
            sys.modules.pop(key, None)


class TestRunPluginDatabase(unittest.TestCase):
    """同步入口执行插件库结构声明"""

    def setUp(self) -> None:
        _CONFIG_MIGRATED.clear()
        self.addCleanup(_CONFIG_MIGRATED.clear)
        _CONFIG_FAILURES.clear()
        self.addCleanup(_CONFIG_FAILURES.clear)
        _forget_migration_packages()
        self.addCleanup(_forget_migration_packages)

    def test_drops_declared_targets_and_backs_up(self) -> None:
        """目标还在即先备份整库，再按声明顺序删"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = _write_migration(base / "migration", ("0.0.1",))
            data_dir = base / "data"
            (data_dir / "db").mkdir(parents=True)
            database = data_dir / "db" / "sessions.db"
            with closing(sqlite3.connect(database)) as conn:
                conn.execute("CREATE TABLE old_note (id INTEGER)")
                conn.execute("CREATE INDEX idx_old_note ON old_note(id)")
                conn.execute("CREATE TABLE session (id INTEGER, body TEXT)")

            run_plugin_database("probe", root, data_dir)

            with closing(sqlite3.connect(database)) as conn:
                names = {
                    row[0]
                    for row in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type = 'table'"
                    )
                }
                columns = {row[1] for row in conn.execute("PRAGMA table_info(session)")}
            self.assertNotIn("old_note", names)
            self.assertNotIn("body", columns)
            backups = list((data_dir / "backups").glob("sessions-*.db"))
            self.assertEqual(len(backups), 1)

    def test_absent_targets_skip_backup(self) -> None:
        """声明的目标一个都不在即不建备份目录"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = _write_migration(base / "migration", ("0.0.1",))
            data_dir = base / "data"
            (data_dir / "db").mkdir(parents=True)
            database = data_dir / "db" / "sessions.db"
            with closing(sqlite3.connect(database)) as conn:
                conn.execute("CREATE TABLE keep (id INTEGER)")

            run_plugin_database("probe", root, data_dir)

            self.assertFalse((data_dir / "backups").exists())

    def test_missing_database_is_skipped(self) -> None:
        """库文件不在即不动盘，也不建目录"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = _write_migration(base / "migration", ("0.0.1",))
            data_dir = base / "data"
            run_plugin_database("probe", root, data_dir)
            self.assertFalse((data_dir / "db").exists())

    def test_host_import_is_rejected_before_load(self) -> None:
        """迁移脚本伸手宿主即在加载前拦下"""
        with tempfile.TemporaryDirectory() as tmp:
            root = _write_migration(
                Path(tmp) / "migration",
                ("0.0.1",),
                db_drop_text="from utils.paths import DB_FILE\n",
            )
            with self.assertRaises(PluginMigrationFailure):
                run_plugin_database("probe", root, Path(tmp) / "data")

    def test_relative_import_in_registration_is_rejected(self) -> None:
        """登记表用相对导入即拒"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "migration"
            root.mkdir()
            (root / "__init__.py").write_text(
                "from . import _db_drop\n\nVERSIONS = ()\n", encoding="utf-8"
            )
            (root / "_db_drop.py").write_text("VALUE = 1\n", encoding="utf-8")
            with self.assertRaises(PluginMigrationFailure):
                run_plugin_database("probe", root, Path(tmp) / "data")

    def test_missing_registered_version_is_rejected(self) -> None:
        """登记的版本目录缺失即拒"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "migration"
            root.mkdir()
            (root / "__init__.py").write_text(
                'VERSIONS = ("0.0.2",)\n', encoding="utf-8"
            )
            with self.assertRaises(PluginMigrationFailure):
                run_plugin_database("probe", root, Path(tmp) / "data")


class TestRunPluginConfig(unittest.TestCase):
    """同步入口执行插件配置计划"""

    def setUp(self) -> None:
        _CONFIG_MIGRATED.clear()
        self.addCleanup(_CONFIG_MIGRATED.clear)
        _CONFIG_FAILURES.clear()
        self.addCleanup(_CONFIG_FAILURES.clear)
        _forget_migration_packages()
        self.addCleanup(_forget_migration_packages)

    def test_applies_plan_and_backs_up(self) -> None:
        """配置先备份再改，记账成功后同进程不再跑"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = _write_config_migration(base / "migration", ("0.0.1",))
            config = base / "config" / "config.toml"
            config.parent.mkdir()
            config.write_text(
                '[[source]]\nid = "demo"\n\n[source.old]\nkey = "v"\n',
                encoding="utf-8",
            )

            run_plugin_config("probe", root, base)

            text = config.read_text(encoding="utf-8")
            self.assertIn("[source.new]", text)
            self.assertNotIn("[source.old]", text)
            backups = list((base / "config" / "backups").glob("config-*.bak"))
            self.assertEqual(len(backups), 1)
            self.assertTrue(_CONFIG_MIGRATED["probe"])
            run_plugin_config("probe", root, base)

    def test_missing_registration_is_skipped(self) -> None:
        """没有迁移登记表的插件记为成功，不动配置"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            config = base / "config" / "config.toml"
            config.parent.mkdir()
            config.write_text('[demo]\nold = "v"\n', encoding="utf-8")

            run_plugin_config("probe", base / "migration", base)

            self.assertEqual(config.read_text(encoding="utf-8"), '[demo]\nold = "v"\n')
            self.assertTrue(_CONFIG_MIGRATED["probe"])

    def test_failure_blocks_database(self) -> None:
        """配置计划炸了记失败，后续库迁移直接抛"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = _write_config_migration(
                base / "migration",
                ("0.0.1",),
                version_text="MIGRATIONS = []\n",
            )
            (base / "config").mkdir()
            (base / "config" / "config.toml").write_text(
                '[demo]\nold = "v"\n', encoding="utf-8"
            )

            with self.assertRaises(PluginMigrationFailure):
                run_plugin_config("probe", root, base)
            self.assertFalse(_CONFIG_MIGRATED["probe"])
            with self.assertRaises(PluginMigrationFailure):
                run_plugin_database("probe", root, base / "data")

    def test_malformed_declaration_is_rejected(self) -> None:
        """登记表里的迁移计划不是元组即拒"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "migration"
            root.mkdir()
            (root / "__init__.py").write_text(
                'VERSIONS = ("0.0.1",)\n', encoding="utf-8"
            )
            folder = root / "0.0.1"
            folder.mkdir()
            (folder / "__init__.py").write_text("MIGRATIONS = []\n", encoding="utf-8")
            with self.assertRaises(PluginMigrationFailure):
                run_plugin_config("probe", root, base)

    def test_entry_without_known_fields_is_rejected(self) -> None:
        """计划里的条目不是配置或文件声明即拒"""
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = _write_config_migration(
                base / "migration",
                ("0.0.1",),
                version_text="MIGRATIONS = (object(),)\n",
            )
            with self.assertRaises(PluginMigrationFailure):
                run_plugin_config("probe", root, base)


class TestOncePerProcess(unittest.TestCase):
    """utils 侧记账：成功跳过、失败不放行"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name)
        _register._MIGRATED.clear()
        self.addCleanup(_register._MIGRATED.clear)
        _register._MIGRATION_FAILURES.clear()
        self.addCleanup(_register._MIGRATION_FAILURES.clear)
        self.addCleanup(_register._LOADED.clear)
        _CONFIG_MIGRATED.clear()
        self.addCleanup(_CONFIG_MIGRATED.clear)
        _CONFIG_FAILURES.clear()
        self.addCleanup(_CONFIG_FAILURES.clear)
        _forget_migration_packages()
        self.addCleanup(_forget_migration_packages)

    def _mount(self, package: str, root: Path) -> None:
        code = root / "src"
        code.mkdir(parents=True, exist_ok=True)
        mount_package(package, code)
        self.addCleanup(sys.modules.pop, package, None)
        self.addCleanup(
            lambda: [
                sys.modules.pop(key, None)
                for key in list(sys.modules)
                if key.split(".", 1)[0] == package
            ]
        )

    def test_bad_registry_fails_twice_without_rerun(self) -> None:
        """坏登记表第一次抛错并记账，第二次直接抛不再加载"""
        package = "finshin_bundled_probe_ml"
        root = self.base / "probe"
        migration = root / "src" / "migration"
        migration.mkdir(parents=True)
        (migration / "__init__.py").write_text(
            'VERSIONS = ("0.0.2",)\n', encoding="utf-8"
        )
        self._mount(package, root)
        manifest = _manifest("probe", package)

        with self.assertRaises(PluginMigrationError):
            _register._run_migration(manifest)
        self.assertFalse(_register._MIGRATED["probe"])
        with self.assertLogs("Bot.Plugin", level="DEBUG") as logs:
            with self.assertRaises(PluginMigrationError):
                _register._run_migration(manifest)
        self.assertIn("ImportError", "\n".join(logs.output))

    def test_config_failure_wraps_for_registration(self) -> None:
        """配置失败后加载该只包成公开错误，调试日志留下具体原因"""
        package = "finshin_bundled_probe_cfg"
        root = self.base / "cfg"
        migration = _write_config_migration(
            root / "src" / "migration",
            ("0.0.1",),
            version_text="MIGRATIONS = []\n",
        )
        self._mount(package, root)
        manifest = _manifest("probe", package)

        with self.assertRaises(PluginMigrationFailure):
            run_plugin_config("probe", migration, root)
        with self.assertLogs("Bot.Plugin", level="DEBUG") as logs:
            with self.assertRaises(PluginMigrationError):
                _register._run_migration(manifest)
        self.assertIn("ValueError", "\n".join(logs.output))

    def test_registered_version_runs_once(self) -> None:
        """成功记账后同进程再加载直接跳过"""
        package = "finshin_bundled_probe_ok"
        root = self.base / "ok"
        _write_migration(root / "src" / "migration", ("0.0.1",))
        self._mount(package, root)
        manifest = _manifest("ok", package)

        _register._run_migration(manifest)
        self.assertTrue(_register._MIGRATED["ok"])
        _register._run_migration(manifest)


class TestReportOnly(unittest.TestCase):
    """迁移失败只写进逐项报告"""

    def _run(self, manifest: PluginManifestDTO) -> list:
        with (
            patch.object(_register, "_resolve_plugins", lambda: [manifest]),
            patch.object(_register, "_load_plugin", side_effect=PluginMigrationError),
        ):
            report, *_ = _register.register_plugins(FakeSink(), lambda spec: spec)
        return report

    def test_failure_is_not_upgraded(self) -> None:
        """失败项保持 PluginMigrationError 类型"""
        report = self._run(_manifest("probe", "finshin_bundled_probe"))
        pairs = [(item.name, type(error)) for item, error in report]
        self.assertEqual(pairs, [("probe", PluginMigrationError)])

    def test_public_text_says_migration(self) -> None:
        """公开文案统一为「迁移失败」"""
        self.assertEqual(describe_error(PluginMigrationError()), "迁移失败")

    def test_bundled_failure_does_not_raise(self) -> None:
        """随包插件迁移失败同样只记报告，不整场上抛"""
        report = self._run(_manifest("probe", "finshin_bundled_probe", bundled=True))
        self.assertEqual(len(report), 1)


class TestSettle(unittest.TestCase):
    """落账只动该只"""

    def test_disable_one_keeps_others(self) -> None:
        """只删该只，其余保持原顺序"""
        from services.env_setup import deps_startup

        rows = [
            _manifest(name, f"finshin_bundled_{name}") for name in ("ai", "web", "keep")
        ]
        with (
            patch.object(deps_startup, "load_manifests", return_value=rows),
            patch.object(
                deps_startup,
                "load_instance_enabled",
                return_value=frozenset({"ai", "web", "keep"}),
            ),
            patch.object(deps_startup, "state_path_of", return_value=Path("state")),
            patch.object(deps_startup, "catalog_digest", return_value="cat"),
            patch.object(deps_startup, "save_state") as save,
        ):
            self.assertTrue(deps_startup.disable_one("tg.000000", "web"))
        save.assert_called_once_with(Path("state"), ["ai", "keep"], "cat")

    def test_disable_one_absent_name_untouched(self) -> None:
        """启用集里没有该只即不动盘"""
        from services.env_setup import deps_startup

        with (
            patch.object(
                deps_startup,
                "load_manifests",
                return_value=[_manifest("ai", "finshin_bundled_ai")],
            ),
            patch.object(
                deps_startup,
                "load_instance_enabled",
                return_value=frozenset({"ai"}),
            ),
            patch.object(deps_startup, "state_path_of", return_value=Path("state")),
            patch.object(deps_startup, "save_state") as save,
        ):
            self.assertFalse(deps_startup.disable_one("tg.000000", "web"))
        save.assert_not_called()

    def test_bundled_manifest_only_reports(self) -> None:
        """随包插件只记报告，不碰启用集"""
        from services.env_setup import deps_startup

        with (
            patch.object(deps_startup, "disable_one") as disable,
            patch.object(deps_startup, "settle_disabled") as settle,
        ):
            deps_startup.settle_migration_failure(
                "tg.000000",
                _manifest("probe", "finshin_bundled_probe", bundled=True),
            )
        disable.assert_not_called()
        settle.assert_not_called()

    def test_external_manifest_is_dropped_alone(self) -> None:
        """外部插件只移出该只并判死该只任务"""
        from services.env_setup import deps_startup

        with (
            patch.object(deps_startup, "disable_one", return_value=True) as disable,
            patch.object(deps_startup, "settle_disabled") as settle,
        ):
            deps_startup.settle_migration_failure(
                "tg.000000", _manifest("probe", "finshin_plugin_probe")
            )
        disable.assert_called_once_with("tg.000000", "probe")
        settle.assert_called_once_with(["probe"])


if __name__ == "__main__":
    unittest.main()
