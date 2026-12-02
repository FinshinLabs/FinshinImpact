"""旧配置迁移测试

- 裸段按对照表搬进来源块，键名与值不改
- core.data 搬进 plugin.AI.data，新位置已有值为准
- 新段已有键时旧值不采用
- 已是来源块的配置不写盘
- 旧插件状态并进实例自描述文件，旧文件改名留底
- 新位置已有值或读不出时不动旧文件
- 迁移目录里只许执行器、包入口与四位编号的脚本
"""

import json
import re
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.migrations import run_all
from system.migrations._0001_old_layout import apply, matches
from system.migrations._0002_ai_layout import apply as apply_current
from system.migrations._0002_ai_layout import matches as matches_current
from system.migrations._0003_data_layout import apply as apply_data
from system.migrations._0003_data_layout import matches as matches_data
from system.migrations._runner import MigrationInstance

_ROOT = Path("tg.000000")
_MIGRATIONS_DIR = (
    Path(__file__).resolve().parent.parent.parent / "src/system/migrations"
)
_INFRA_NAMES = {"__init__.py", "_runner.py", "_toml.py"}
_SCRIPT_NAME = re.compile(r"_(\d{4})_[a-z0-9_]+")


def _instance(document: dict[str, object]) -> MigrationInstance:
    """把一份配置表挂到固定实例目录上"""
    return MigrationInstance(root=_ROOT, document=document)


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
                ["adapter.tg", "plugin.ai"],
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
                [block["id"] for block in migrated["source"]], ["plugin.ai"]
            )
            self.assertEqual(
                migrated["source"][0]["data"],
                {"record_keep": 12.0, "check_interval": 2.0},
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
                ["adapter.tg", "plugin.ai"],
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


class TestCurrentLayout(unittest.TestCase):
    """0.4.0 配置与文件型人设迁移"""

    def test_renames_ai_and_moves_owner(self) -> None:
        """旧来源、段与键改齐，主人搬进实例身份"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.model]
base_url = "https://example.test/v1"
api_key = "sk-old"
context_k = "custom"
context_custom_k = 24.0

[source.chore]
owner = "123"
triggers = ["bot"]

[source.data]
waiting = 1.5
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile = root / "profile.json"
            profile.write_text(_PROFILE, encoding="utf-8")

            changed, _ = apply_current(MigrationInstance(root=root, document=document))

            self.assertTrue(changed)
            self.assertEqual(
                [block["id"] for block in document["source"]], ["plugin.ai"]
            )
            block = document["source"][0]
            self.assertNotIn("model", block)
            self.assertNotIn("chore", block)
            self.assertEqual(block["api"]["context"], "custom")
            self.assertEqual(block["api"]["context_custom"], 24.0)
            self.assertEqual(block["api"]["url"], "https://example.test/v1")
            self.assertEqual(block["api"]["key"], "sk-old")
            self.assertNotIn("owner", block["chat"])
            self.assertEqual(block["data"]["check_interval"], 1.5)
            self.assertEqual(
                json.loads(profile.read_text(encoding="utf-8"))["owner"], "123"
            )
            self.assertTrue((root / "profile.json.bak").is_file())

    def test_dev8_defaults_fill_the_gap(self) -> None:
        """dev8 只有密钥与温度时补回接口地址与模型名"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.model]
api_key = "sk-dev8"
temperature = 0.7

[source.chore]
owner = "123"

[source.chore.notes]
owner = "旧主人说明"
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profile.json").write_text(_PROFILE, encoding="utf-8")

            apply_current(MigrationInstance(root=root, document=document))

        api = document["source"][0]["api"]
        self.assertEqual(api["url"], "https://maas.qianwenaiapi.com/compatible-mode/v1")
        self.assertEqual(api["model"], "qwen3.7-flash")
        self.assertNotIn("temperature", api)
        chat = document["source"][0]["chat"]
        self.assertNotIn("owner", chat)
        self.assertNotIn("owner", chat.get("notes", {}))
        self.assertFalse(matches_current(_instance(document)))

    def test_dev8_defaults_leave_existing_values(self) -> None:
        """新来源已有接口地址时不覆盖，只补缺的那项"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.model]
api_key = "sk-dev8"

[[source]]
id = "plugin.ai"

[source.api]
url = "https://custom.test/v1"
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "profile.json").write_text(_PROFILE, encoding="utf-8")

            apply_current(MigrationInstance(root=root, document=document))

        api = document["source"][0]["api"]
        self.assertEqual(api["url"], "https://custom.test/v1")
        self.assertEqual(api["model"], "qwen3.7-flash")

    def test_new_values_win(self) -> None:
        """新来源已有段与键时保留新值"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.model]
model = "old"

[[source]]
id = "plugin.ai"

[source.api]
model = "new"
"""
        )

        changed, _ = apply_current(_instance(document))

        self.assertTrue(changed)
        self.assertEqual(document["source"][0]["api"]["model"], "new")
        self.assertEqual(len(document["source"]), 1)

    def test_missing_profile_keeps_owner(self) -> None:
        """自描述文件缺失时不删旧主人"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.chore]
owner = "123"
"""
        )
        with tempfile.TemporaryDirectory() as tmp:
            instance = MigrationInstance(root=Path(tmp), document=document)
            apply_current(instance)

        self.assertEqual(document["source"][0]["chat"]["owner"], "123")
        self.assertTrue(matches_current(instance))

    def test_moves_persona_files(self) -> None:
        """旧人设三件搬进配置项目录，主文件内容不变"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old_dir = root / "persona"
            old_dir.mkdir()
            (old_dir / "persona.md").write_text("{OWNER_ID} 原文", encoding="utf-8")
            (old_dir / "applied.cache").write_text("{OWNER_ID} 原文", encoding="utf-8")
            (old_dir / "template.sha256").write_text("digest", encoding="utf-8")

            changed, _ = apply_current(MigrationInstance(root=root, document={}))

            target = root / "config" / "plugin.ai.chat.persona"
            self.assertTrue(changed)
            self.assertFalse(old_dir.exists())
            self.assertEqual(
                (target / "main.md").read_text(encoding="utf-8"), "{OWNER_ID} 原文"
            )
            self.assertEqual(
                (target / "cache").read_text(encoding="utf-8"),
                "{OWNER_ID} 原文",
            )
            self.assertEqual((target / "sha").read_text(encoding="utf-8"), "digest")

    def test_merge_renames_notes_from_old_source(self) -> None:
        """旧来源段的说明子表键跟着字段键改名"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.AI"

[source.model]
base_url = "https://example.test/v1"

[source.model.notes]
base_url = "旧说明"
"""
        )

        changed, _ = apply_current(_instance(document))

        self.assertTrue(changed)
        api = document["source"][0]["api"]
        self.assertEqual(api["url"], "https://example.test/v1")
        self.assertEqual(api["notes"], {"url": "旧说明"})
        self.assertNotIn("base_url", api["notes"])

    def test_renames_notes_of_proxy(self) -> None:
        """代理说明子表的键跟着两键改名"""
        document = tomllib.loads(
            """[[source]]
id = "adapter.tg"

[source.proxy]
proxy_mode = "cfg"

[source.proxy.notes]
proxy_mode = "模式说明"
"""
        )

        changed, _ = apply_current(_instance(document))

        self.assertTrue(changed)
        values = document["source"][0]["proxy"]
        self.assertEqual(values["mode"], "cfg")
        self.assertEqual(values["notes"], {"mode": "模式说明"})
        self.assertFalse(matches_current(_instance(document)))

    def test_renames_proxy_keys(self) -> None:
        """代理两键在来源块里按新名落定"""
        document = tomllib.loads(
            """[[source]]
id = "adapter.tg"

[source.proxy]
proxy_mode = "cfg"
proxy = "http://proxy.test:1080"
"""
        )

        changed, _ = apply_current(_instance(document))

        self.assertTrue(changed)
        values = document["source"][0]["proxy"]
        self.assertEqual(values["mode"], "cfg")
        self.assertEqual(values["url"], "http://proxy.test:1080")
        self.assertNotIn("proxy_mode", values)
        self.assertNotIn("proxy", values)
        self.assertFalse(matches_current(_instance(document)))

    def test_proxy_new_values_win(self) -> None:
        """新键已有值时保留新值，旧键删除"""
        document = tomllib.loads(
            """[[source]]
id = "adapter.tg"

[source.proxy]
mode = "direct"
proxy_mode = "auto"
url = "http://new.test"
proxy = "http://old.test"
"""
        )

        changed, _ = apply_current(_instance(document))

        self.assertTrue(changed)
        values = document["source"][0]["proxy"]
        self.assertEqual(values["mode"], "direct")
        self.assertEqual(values["url"], "http://new.test")
        self.assertNotIn("proxy_mode", values)
        self.assertNotIn("proxy", values)

    def test_proxy_keys_left_on_other_sources(self) -> None:
        """别的来源块里的同名键不动"""
        document = tomllib.loads(
            """[[source]]
id = "plugin.ai"

[source.network]
proxy_mode = "auto"
"""
        )

        changed, _ = apply_current(_instance(document))

        self.assertFalse(changed)
        self.assertEqual(document["source"][0]["network"]["proxy_mode"], "auto")

    def test_conflicting_persona_files_do_not_repeat_migration(self) -> None:
        """新位置已有文件时保留两边，下次启动不再反复命中"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old_dir = root / "persona"
            target = root / "config" / "plugin.ai.chat.persona"
            old_dir.mkdir()
            target.mkdir(parents=True)
            (old_dir / "persona.md").write_text("旧正文", encoding="utf-8")
            (target / "main.md").write_text("新正文", encoding="utf-8")
            instance = MigrationInstance(root=root, document={})

            changed, _ = apply_current(instance)

            self.assertFalse(changed)
            self.assertFalse(matches_current(instance))
            self.assertEqual(
                (old_dir / "persona.md").read_text(encoding="utf-8"), "旧正文"
            )
            self.assertEqual((target / "main.md").read_text(encoding="utf-8"), "新正文")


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
            instance = MigrationInstance(root=root, document={})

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
            instance = MigrationInstance(root=root, document={})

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
            instance = MigrationInstance(root=root, document={})

            self.assertTrue(matches_data(instance))
            changed, _ = apply_data(instance)

            self.assertTrue(changed)
            self.assertFalse((root / "ai_no_reasoning.json").exists())
            self.assertEqual(target.read_bytes(), b"{}")
            self.assertFalse(matches_data(instance))


class TestScriptNames(unittest.TestCase):
    """迁移脚本文件名形状

    - 只许执行器、包入口与四位编号的脚本
    - 编号不重复，缺号不补
    """

    def test_only_numbered_scripts(self) -> None:
        """往目录扔一支没编号的脚本应当红"""
        numbered: list[str] = []
        bad: list[str] = []
        for path in _MIGRATIONS_DIR.glob("*.py"):
            if path.name in _INFRA_NAMES:
                continue
            found = _SCRIPT_NAME.fullmatch(path.stem)
            if found is None:
                bad.append(path.name)
            else:
                numbered.append(found.group(1))
        self.assertEqual(bad, [])
        self.assertEqual(len(numbered), len(set(numbered)))


if __name__ == "__main__":
    unittest.main()
