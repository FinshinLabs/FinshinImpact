"""旧配置迁移测试

- 裸段按对照表搬进来源块，键名与值不改
- core.data 搬进 plugin.AI.data，新位置已有值为准
- 新段已有键时旧值不采用
- 已是来源块的配置不写盘
- 旧插件状态并进实例自描述文件，旧文件改名留底
- 新位置已有值或读不出时不动旧文件
- 旧主人从新旧两种来源名搬进 profile.json.owner 后删旧键
- 迁移目录按版本分目录，版本内脚本按功能名起
"""

import ast
import json
import re
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from packaging.version import Version

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system._migration_runner import run_all
from system._migration_runner._runner import _Instance, load_versions

(_DEV10,) = load_versions()
_old_layout, _owner, _data_layout = _DEV10.ROOT_FILE_MIGRATIONS
apply = _old_layout.apply
matches = _old_layout.matches
apply_owner = _owner.apply
matches_owner = _owner.matches
apply_data = _data_layout.apply
matches_data = _data_layout.matches

_ROOT = Path("tg.000000")
_SYSTEM_MIGRATIONS_DIR = (
    Path(__file__).resolve().parent.parent.parent / "src/system/_migration_runner"
)
_MIGRATION_DIR = Path(__file__).resolve().parent.parent.parent / "src/migration"
_INFRA_NAMES = {"__init__.py", "_runner.py", "_toml.py"}
_FUNCTIONAL_NAME = re.compile(r"_[a-z0-9_]+")
_NUMBERED_PREFIX = re.compile(r"_\d{4}_")
_SAFE_VERSION = re.compile(r"[0-9A-Za-z._-]+")


def _registry_versions() -> tuple[str, ...]:
    """从登记表读版本串"""
    tree = ast.parse((_MIGRATION_DIR / "__init__.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "VERSIONS":
                    return tuple(ast.literal_eval(node.value))
        if (
            isinstance(node, ast.AnnAssign)
            and isinstance(node.target, ast.Name)
            and node.target.id == "VERSIONS"
        ):
            return tuple(ast.literal_eval(node.value))
    return ()


def _instance(document: dict[str, object]) -> _Instance:
    """把一份配置表挂到固定实例目录上"""
    return _Instance(root=_ROOT, document=document)


_OLD = """[proxy]
proxy_mode = "auto"

[model]
api_key = "sk-test"

[data]
record_keep = 30.0
waiting = 4.0
"""

_NEW = """[[source]]
id = "plugin.AI"

[source.model]
api_key = "sk-new"
"""

_CORE_DATA = """[[source]]
id = "core"

[source.data]
record_keep = 12.0
waiting = 2.0
"""

_AI_DATA = """[[source]]
id = "plugin.AI"

[source.data]
record_keep = 99.0
"""


class TestBareSections(unittest.TestCase):
    """裸段搬进来源块的条件与结果"""

    def test_moves_bare_sections(self) -> None:
        """旧写法搬成两类来源，值跟着走"""
        document = tomllib.loads(_OLD)

        self.assertTrue(matches(_instance(document)))
        changed, notes = apply(_instance(document))
        self.assertTrue(changed)

        self.assertNotIn("proxy", document)
        self.assertNotIn("model", document)
        self.assertNotIn("data", document)
        blocks = {block["id"]: block for block in document["source"]}
        self.assertEqual(sorted(blocks), ["adapter.tg", "plugin.AI"])
        self.assertEqual(blocks["plugin.AI"]["model"]["api_key"], "sk-test")
        self.assertEqual(
            blocks["plugin.AI"]["data"], {"record_keep": 30.0, "waiting": 4.0}
        )
        self.assertTrue(any("取旧值" in line for line in notes))

    def test_moves_core_data_to_ai(self) -> None:
        """dev8 的 core.data 搬进 AI 数据段，旧来源块撤掉"""
        document = tomllib.loads(_CORE_DATA)

        self.assertTrue(matches(_instance(document)))
        changed, notes = apply(_instance(document))
        self.assertTrue(changed)

        self.assertEqual([block["id"] for block in document["source"]], ["plugin.AI"])
        self.assertEqual(
            document["source"][0]["data"], {"record_keep": 12.0, "waiting": 2.0}
        )
        self.assertTrue(any("core.data -> plugin.AI.data" in line for line in notes))

    def test_ai_data_wins_over_both_legacy_shapes(self) -> None:
        """AI 新值先保留，core.data 次之，裸 data 只补缺"""
        document = tomllib.loads(_OLD + _CORE_DATA + _AI_DATA)

        changed, notes = apply(_instance(document))
        self.assertTrue(changed)

        blocks = {block["id"]: block for block in document["source"]}
        self.assertNotIn("core", blocks)
        self.assertEqual(
            blocks["plugin.AI"]["data"], {"record_keep": 99.0, "waiting": 2.0}
        )
        self.assertTrue(any("旧值不采用" in line for line in notes))

    def test_existing_value_wins(self) -> None:
        """新段已有的键保留新值"""
        document = tomllib.loads(_OLD + _NEW)

        changed, notes = apply(_instance(document))
        self.assertTrue(changed)

        blocks = {block["id"]: block for block in document["source"]}
        self.assertEqual(blocks["plugin.AI"]["model"]["api_key"], "sk-new")
        self.assertTrue(any("旧值不采用" in line for line in notes))

    def test_new_shape_not_matched(self) -> None:
        """已是当前来源块的配置不命中"""
        self.assertFalse(matches(_instance(tomllib.loads(_NEW))))
        self.assertFalse(matches(_instance(tomllib.loads(_AI_DATA))))


class TestRunner(unittest.TestCase):
    """执行器写盘与重复执行"""

    def test_writes_once_with_backup(self) -> None:
        """旧配置写回一次，留备份，再跑不动"""
        with tempfile.TemporaryDirectory() as tmp:
            instance = Path(tmp) / "tg.000001"
            instance.mkdir()
            config = instance / "config.toml"
            config.write_text(_OLD, encoding="utf-8")

            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 1)
            migrated = tomllib.loads(
                (instance / "config" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertEqual(
                [block["id"] for block in migrated["source"]],
                ["adapter.tg", "plugin.AI"],
            )
            self.assertTrue((instance / "config" / "config.toml.bak").is_file())
            self.assertFalse((instance / "config.toml").exists())
            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 0)

    def test_core_data_writes_once_with_backup(self) -> None:
        """core.data 写回一次并留备份，再跑不动"""
        with tempfile.TemporaryDirectory() as tmp:
            instance = Path(tmp) / "tg.000001"
            instance.mkdir()
            config = instance / "config.toml"
            config.write_text(_CORE_DATA, encoding="utf-8")

            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 1)
            migrated = tomllib.loads(
                (instance / "config" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertEqual(
                [block["id"] for block in migrated["source"]], ["plugin.AI"]
            )
            self.assertEqual(
                migrated["source"][0]["data"],
                {"record_keep": 12.0, "waiting": 2.0},
            )
            self.assertEqual(
                (instance / "config" / "config.toml.bak").read_text(encoding="utf-8"),
                _CORE_DATA,
            )
            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 0)

    def test_backup_keeps_first_original(self) -> None:
        """连着两次迁移不动第一份备份"""
        with tempfile.TemporaryDirectory() as tmp:
            instance = Path(tmp) / "tg.000001"
            instance.mkdir()
            config = instance / "config.toml"
            config.write_text(_OLD, encoding="utf-8")
            run_all(Path(tmp), report=lambda _: None)

            (instance / "config" / "config.toml").unlink()
            config.write_text(_OLD.replace("sk-test", "sk-second"), encoding="utf-8")
            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 1)

            backup = (instance / "config" / "config.toml.bak").read_text(
                encoding="utf-8"
            )
            self.assertEqual(backup, _OLD)

    def test_config_and_state_in_one_pass(self) -> None:
        """配置与旧插件状态同一遍处理，配置只写回一次"""
        with tempfile.TemporaryDirectory() as tmp:
            instance = Path(tmp) / "tg.000001"
            instance.mkdir()
            config = instance / "config.toml"
            config.write_text(_OLD, encoding="utf-8")
            (instance / "plugins.toml").write_text(_OLD_STATE, encoding="utf-8")
            (instance / "profile.json").write_text(_PROFILE, encoding="utf-8")

            lines: list[str] = []
            self.assertEqual(run_all(Path(tmp), report=lines.append), 1)

            migrated = tomllib.loads(
                (instance / "config" / "config.toml").read_text(encoding="utf-8")
            )
            self.assertEqual(
                [block["id"] for block in migrated["source"]][:2],
                ["adapter.tg", "plugin.AI"],
            )
            self.assertFalse((instance / "plugins.toml").exists())
            self.assertTrue(any("插件状态" in line for line in lines))
            self.assertEqual(
                (instance / "config" / "config.toml.bak").read_text(encoding="utf-8"),
                _OLD,
            )


_OLD_STATE = 'enabled = ["webshot"]\ncatalog = "dig"\n'
_PROFILE = '{"token": "abc", "remark": "小号"}'
_ENABLED_BLOCK = '{"plugins": {"enabled": ["help"], "catalog": "old"}}'


class TestPluginState(unittest.TestCase):
    """旧插件状态并进自描述文件"""

    def _instance(self, tmp: str) -> Path:
        instance = Path(tmp) / "tg.000001"
        instance.mkdir()
        return instance

    def test_moves_state_and_retires_file(self) -> None:
        """启用集与指纹搬进状态块，凭证照留，旧文件改名留底"""
        with tempfile.TemporaryDirectory() as tmp:
            instance = self._instance(tmp)
            (instance / "plugins.toml").write_text(_OLD_STATE, encoding="utf-8")
            profile = instance / "profile.json"
            profile.write_text(_PROFILE, encoding="utf-8")

            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 1)

            data = json.loads(profile.read_text(encoding="utf-8"))
            self.assertEqual(data["token"], "abc")
            self.assertEqual(data["remark"], "小号")
            self.assertEqual(data["plugins"]["enabled"], ["webshot"])
            self.assertEqual(data["plugins"]["catalog"], "dig")
            self.assertFalse((instance / "plugins.toml").exists())
            self.assertTrue((instance / "plugins.toml.bak").is_file())
            self.assertEqual(
                (instance / "profile.json.bak").read_text(encoding="utf-8"), _PROFILE
            )
            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 0)

    def test_existing_block_wins(self) -> None:
        """新位置已有状态块时只把旧文件改名，块里的值不动"""
        with tempfile.TemporaryDirectory() as tmp:
            instance = self._instance(tmp)
            (instance / "plugins.toml").write_text(_OLD_STATE, encoding="utf-8")
            profile = instance / "profile.json"
            profile.write_text(_ENABLED_BLOCK, encoding="utf-8")

            lines: list[str] = []
            self.assertEqual(run_all(Path(tmp), report=lines.append), 1)

            data = json.loads(profile.read_text(encoding="utf-8"))
            self.assertEqual(data["plugins"]["enabled"], ["help"])
            self.assertFalse((instance / "plugins.toml").exists())
            self.assertTrue(any("新位置已有值" in line for line in lines))

    def test_broken_old_file_untouched(self) -> None:
        """旧文件读不出时两边都不动"""
        with tempfile.TemporaryDirectory() as tmp:
            instance = self._instance(tmp)
            (instance / "plugins.toml").write_text("enabled = [", encoding="utf-8")
            profile = instance / "profile.json"
            profile.write_text(_PROFILE, encoding="utf-8")

            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 0)
            self.assertTrue((instance / "plugins.toml").is_file())
            self.assertFalse((instance / "profile.json.bak").exists())
            self.assertEqual(profile.read_text(encoding="utf-8"), _PROFILE)

    def test_missing_profile_keeps_old_file(self) -> None:
        """自描述文件读不出时不动旧文件"""
        with tempfile.TemporaryDirectory() as tmp:
            instance = self._instance(tmp)
            (instance / "plugins.toml").write_text(_OLD_STATE, encoding="utf-8")

            lines: list[str] = []
            self.assertEqual(run_all(Path(tmp), report=lines.append), 0)
            self.assertTrue((instance / "plugins.toml").is_file())
            self.assertTrue(any("读不出" in line for line in lines))


class TestOwner(unittest.TestCase):
    """旧主人搬进自描述文件"""

    def test_moves_owner_and_drops_old_keys(self) -> None:
        """旧来源的主人写进 profile.json，并从配置与说明删除"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.chore]
owner = "123"
triggers = ["bot"]

[source.chore.notes]
owner = "旧主人说明"
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile = root / "profile.json"
            profile.write_text(_PROFILE, encoding="utf-8")

            changed, _ = apply_owner(_Instance(root=root, document=document))

            self.assertTrue(changed)
            self.assertEqual(
                json.loads(profile.read_text(encoding="utf-8"))["owner"], "123"
            )
            chat = document["source"][0]["chore"]
            self.assertNotIn("owner", chat)
            self.assertNotIn("notes", chat)
            self.assertFalse(matches_owner(_Instance(root=root, document=document)))
            self.assertTrue((root / "profile.json.bak").is_file())

    def test_new_source_owner_is_recognized(self) -> None:
        """新来源名下的主人同样搬走"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.ai"

[source.chat]
owner = "456"
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profile.json").write_text(_PROFILE, encoding="utf-8")

            changed, _ = apply_owner(_Instance(root=root, document=document))

            self.assertTrue(changed)
            self.assertEqual(
                json.loads((root / "profile.json").read_text(encoding="utf-8"))[
                    "owner"
                ],
                "456",
            )
            self.assertNotIn("owner", document["source"][0]["chat"])

    def test_new_source_name_wins_when_both_present(self) -> None:
        """新旧来源都有主人时取新名那份，两处旧键都删"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.chore]
owner = "123"

[[source]]
id = "plugin.ai"

[source.chat]
owner = "456"
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profile.json").write_text(_PROFILE, encoding="utf-8")

            changed, _ = apply_owner(_Instance(root=root, document=document))

            self.assertTrue(changed)
            self.assertEqual(
                json.loads((root / "profile.json").read_text(encoding="utf-8"))[
                    "owner"
                ],
                "456",
            )
            for block in document["source"]:
                for section in ("chore", "chat"):
                    values = block.get(section)
                    if isinstance(values, dict):
                        self.assertNotIn("owner", values)

    def test_existing_owner_wins(self) -> None:
        """自描述文件已有主人时保留新值，旧键照样删除"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.chore]
owner = "123"
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profile.json").write_text('{"owner": "999"}', encoding="utf-8")

            changed, notes = apply_owner(_Instance(root=root, document=document))

            self.assertTrue(changed)
            self.assertEqual(
                json.loads((root / "profile.json").read_text(encoding="utf-8"))[
                    "owner"
                ],
                "999",
            )
            self.assertNotIn("owner", document["source"][0]["chore"])
            self.assertTrue(any("已有同键" in line for line in notes))

    def test_missing_profile_keeps_owner(self) -> None:
        """自描述文件读不出时不动旧主人"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.chore]
owner = "123"
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            instance = _Instance(root=Path(tmp), document=document)
            changed, notes = apply_owner(instance)

        self.assertFalse(changed)
        self.assertEqual(document["source"][0]["chore"]["owner"], "123")
        self.assertTrue(matches_owner(instance))
        self.assertTrue(any("读不出" in line for line in notes))


class TestDataLayout(unittest.TestCase):
    """插件数据区与旧文件搬家"""

    def test_moves_old_files_byte_for_byte(self) -> None:
        """旧记录、缓存与帮助图搬进数据区，旧件与空旧目录消失"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            records = root / "records"
            records.mkdir()
            (records / "g1.md").write_bytes(b"record-g1")
            (records / "p1.md").write_bytes("私聊记录".encode())
            (records / ".pending-clear").write_bytes(b"")
            help_dir = root / "help"
            help_dir.mkdir()
            (help_dir / "help.png").write_bytes(b"\x89PNG-bytes")
            (help_dir / "help.digest").write_text("digest-text", encoding="utf-8")
            (root / "ai_no_reasoning.json").write_bytes(b'{"no_reasoning_effort": []}')
            # 新位置先放一份同内容缓存，重复件只删旧
            cache = root / "data" / "ai" / "cache"
            cache.mkdir(parents=True)
            (cache / "ai_no_reasoning.json").write_bytes(b'{"no_reasoning_effort": []}')
            instance = _Instance(root=root, document={})

            self.assertTrue(matches_data(instance))
            changed, notes = apply_data(instance)

            self.assertTrue(changed)
            self.assertEqual(
                (root / "data/ai/records/g1.md").read_bytes(), b"record-g1"
            )
            self.assertEqual(
                (root / "data/ai/records/p1.md").read_bytes(), "私聊记录".encode()
            )
            self.assertTrue((root / "data/ai/records/.pending-clear").is_file())
            self.assertEqual(
                (root / "data/help/help.png").read_bytes(), b"\x89PNG-bytes"
            )
            self.assertEqual(
                (root / "data/help/help.digest").read_text(encoding="utf-8"),
                "digest-text",
            )
            self.assertTrue((root / "data/ai/cache/ai_no_reasoning.json").is_file())
            self.assertFalse(records.exists())
            self.assertFalse(help_dir.exists())
            self.assertFalse((root / "ai_no_reasoning.json").exists())
            self.assertFalse(matches_data(instance))
            self.assertTrue(any("旧重复件已删" in line for line in notes))

    def test_repeated_start_moves_nothing(self) -> None:
        """第一次启动搬完，第二次启动零改动"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "tg.000001"
            root.mkdir()
            (root / "records").mkdir()
            (root / "records" / "g1.md").write_text("记录", encoding="utf-8")

            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 1)
            self.assertEqual(run_all(Path(tmp), report=lambda _: None), 0)
            self.assertTrue((root / "data/ai/records/g1.md").is_file())

    def test_conflict_keeps_old_file(self) -> None:
        """新位置同名的内容不同即不覆盖，旧件留着并报一句"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "records").mkdir()
            (root / "records" / "g1.md").write_bytes("旧记录".encode())
            target = root / "data" / "ai" / "records" / "g1.md"
            target.parent.mkdir(parents=True)
            target.write_bytes("新记录".encode())
            instance = _Instance(root=root, document={})

            changed, notes = apply_data(instance)

            self.assertFalse(changed)
            self.assertEqual(
                (root / "records" / "g1.md").read_bytes(), "旧记录".encode()
            )
            self.assertEqual(target.read_bytes(), "新记录".encode())
            self.assertTrue(any("旧件保留" in line for line in notes))
            self.assertTrue((root / "records").is_dir())
            self.assertFalse(matches_data(instance))

    def test_same_content_target_counts_as_movable(self) -> None:
        """新位置已有同内容件算可搬，搬完删旧重复件"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ai_no_reasoning.json").write_bytes(b"{}")
            target = root / "data" / "ai" / "cache" / "ai_no_reasoning.json"
            target.parent.mkdir(parents=True)
            target.write_bytes(b"{}")
            instance = _Instance(root=root, document={})

            self.assertTrue(matches_data(instance))
            changed, _ = apply_data(instance)

            self.assertTrue(changed)
            self.assertFalse((root / "ai_no_reasoning.json").exists())
            self.assertEqual(target.read_bytes(), b"{}")
            self.assertFalse(matches_data(instance))


class TestScriptNames(unittest.TestCase):
    """迁移目录形状

    - 基建目录顶层只放执行器、TOML 渲染与本包入口
    - 迁移根顶层只放登记表与版本目录
    - 版本目录名过安全字符判据，脚本按功能名起
    """

    def test_top_level_is_infrastructure_only(self) -> None:
        """顶层混进脚本即红"""
        bad = [
            entry.name
            for entry in _SYSTEM_MIGRATIONS_DIR.iterdir()
            if entry.is_file()
            and entry.suffix == ".py"
            and entry.name not in _INFRA_NAMES
        ]
        self.assertEqual(bad, [])

    def test_migration_root_holds_registry_and_versions(self) -> None:
        """迁移根顶层只有登记表与版本目录"""
        files = [entry.name for entry in _MIGRATION_DIR.iterdir() if entry.is_file()]
        self.assertEqual(files, ["__init__.py"])
        self.assertTrue(any(entry.is_dir() for entry in _MIGRATION_DIR.iterdir()))

    def test_registered_versions_have_dirs_in_order(self) -> None:
        """登记版本都有目录，且版本序非降"""
        versions = _registry_versions()
        self.assertTrue(versions)
        self.assertEqual(len(set(versions)), len(versions))
        order = [Version(version) for version in versions]
        self.assertEqual(order, sorted(order))
        dirs = {entry.name for entry in _MIGRATION_DIR.iterdir() if entry.is_dir()}
        for version in versions:
            self.assertIn(version, dirs)

    def test_version_dirs_hold_functional_scripts(self) -> None:
        """每个版本目录名安全、脚本名不带编号"""
        version_dirs = [
            entry
            for entry in _MIGRATION_DIR.iterdir()
            if entry.is_dir() and not entry.name.startswith(("_", "."))
        ]
        self.assertTrue(version_dirs)
        for folder in version_dirs:
            self.assertIsNotNone(_SAFE_VERSION.fullmatch(folder.name), folder.name)
            self.assertNotIn(folder.name, (".", ".."))
            scripts = [
                path for path in folder.glob("*.py") if path.name != "__init__.py"
            ]
            self.assertTrue(scripts, folder.name)
            for path in scripts:
                self.assertIsNotNone(_FUNCTIONAL_NAME.fullmatch(path.stem), path.name)
                self.assertIsNone(_NUMBERED_PREFIX.match(path.stem), path.name)


if __name__ == "__main__":
    unittest.main()
