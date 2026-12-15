"""AI 迁移计划用例

- 缺省地址与模型只在旧段有非空密钥且两项都缺时补
- 键改名 api 四项 + data 一项，chat 段不新增键，temperature 只从旧 model 段删
- 来源合并目标已有键保留，说明子表随目标保留
- 人设三件搬进新目录，目标已有不同内容按问人结果覆盖或保留
- 主人不在本计划处理范围
"""

import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

from finshin_bundled_ai import migration
from finshin_sdk.migration import (
    ConfigAddress,
    ConfigChange,
    MigrationInstance,
    PathChange,
    load_version_modules,
)
from system import ConflictDecision, MigrationAborted, apply_plan
from system._migration_runner._runner import _Instance

(_VERSION,) = load_version_modules(migration, migration.VERSIONS)
_PLAN = _VERSION.MIGRATIONS

_DEFAULT_URL = "https://maas.qianwenaiapi.com/compatible-mode/v1"
_DEFAULT_MODEL = "qwen3.7-flash"

_Resolve = Callable[[str, str, str, str], ConflictDecision | str]


def _instance(root: Path, document: dict[str, Any]) -> MigrationInstance:
    """把配置表挂到实例目录"""
    return cast(MigrationInstance, _Instance(root=root, document=document))


def _apply(
    root: Path,
    document: dict[str, Any],
    resolve_conflict: _Resolve | None = None,
) -> tuple[bool, list[str]]:
    """跑整份计划并收集报告行"""
    lines: list[str] = []
    changed = apply_plan(
        _instance(root, document), _PLAN, lines.append, resolve_conflict
    )
    return changed, lines


class TestDefaults(unittest.TestCase):
    """默认值只补在旧段"""

    def test_fills_when_key_present_and_both_absent(self) -> None:
        """旧段有非空密钥且 url/model 都缺即补两项"""
        document: dict[str, Any] = {
            "source": [{"id": "plugin.AI", "model": {"api_key": "sk-test"}}]
        }
        with tempfile.TemporaryDirectory() as tmp:
            changed, lines = _apply(Path(tmp), document)

        self.assertTrue(changed)
        api = document["source"][0]["api"]
        self.assertEqual(api["url"], _DEFAULT_URL)
        self.assertEqual(api["model"], _DEFAULT_MODEL)
        self.assertEqual(api["key"], "sk-test")
        self.assertTrue(any("补默认值" in line for line in lines))

    def test_skips_without_key(self) -> None:
        """密钥空着不补默认值"""
        document: dict[str, Any] = {
            "source": [{"id": "plugin.AI", "model": {"api_key": "  "}}]
        }
        with tempfile.TemporaryDirectory() as tmp:
            _, lines = _apply(Path(tmp), document)

        self.assertFalse(any("补默认值" in line for line in lines))
        api = document["source"][0]["api"]
        self.assertNotIn("url", api)
        self.assertNotIn("model", api)

    def test_skips_when_any_default_present(self) -> None:
        """url 与 model 只要有一项在场就都不补"""
        document: dict[str, Any] = {
            "source": [
                {
                    "id": "plugin.AI",
                    "model": {"api_key": "sk-test", "base_url": "https://x/v1"},
                }
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            _, lines = _apply(Path(tmp), document)

        api = document["source"][0]["api"]
        self.assertEqual(api["url"], "https://x/v1")
        self.assertNotIn("model", api)
        self.assertFalse(any("补默认值" in line for line in lines))


class TestRename(unittest.TestCase):
    """旧来源与键名搬运"""

    def test_renames_source_sections_and_keys(self) -> None:
        """段名、键名与说明子表一起搬，旧 model 值表里的 temperature 删除"""
        document: dict[str, Any] = {
            "source": [
                {
                    "id": "plugin.AI",
                    "model": {
                        "base_url": "https://old/v1",
                        "api_key": "sk-old",
                        "context_k": 20,
                        "context_custom_k": 6,
                        "temperature": 0.3,
                        "notes": {"base_url": "旧地址", "temperature": "旧温度"},
                    },
                    "chore": {
                        "triggers": ["bot"],
                        "waiting": 7,
                        "temperature": 0.2,
                    },
                    "data": {"waiting": 9, "temperature": 0.4},
                }
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            changed, _ = _apply(Path(tmp), document)

        self.assertTrue(changed)
        target = document["source"][0]
        self.assertEqual(target["id"], "plugin.ai")
        api = target["api"]
        self.assertEqual(api["url"], "https://old/v1")
        self.assertEqual(api["key"], "sk-old")
        self.assertEqual(api["context"], 20)
        self.assertEqual(api["context_custom"], 6)
        self.assertEqual(api["notes"], {"base_url": "旧地址", "temperature": "旧温度"})
        self.assertNotIn("temperature", api)
        chat = target["chat"]
        self.assertEqual(chat["triggers"], ["bot"])
        self.assertEqual(chat["waiting"], 7)
        self.assertEqual(chat["temperature"], 0.2)
        self.assertNotIn("check_interval", chat)
        self.assertEqual(target["data"]["check_interval"], 9)
        self.assertEqual(target["data"]["temperature"], 0.4)
        self.assertNotIn("waiting", target["data"])

    def test_new_values_win(self) -> None:
        """新来源已有同名键时保留新值，旧来源并入即删"""
        document: dict[str, Any] = {
            "source": [
                {
                    "id": "plugin.AI",
                    "model": {"base_url": "https://old/v1", "api_key": "sk-old"},
                },
                {"id": "plugin.ai", "api": {"url": "https://new/v1"}},
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            _, lines = _apply(Path(tmp), document)

        sources = {block["id"]: block for block in document["source"]}
        self.assertEqual(sources["plugin.ai"]["api"]["url"], "https://new/v1")
        self.assertEqual(sources["plugin.ai"]["api"]["key"], "sk-old")
        self.assertNotIn("plugin.AI", sources)
        self.assertTrue(any("并入" in line for line in lines))

    def test_notes_new_value_wins(self) -> None:
        """说明子表目标已有时保留目标表"""
        document: dict[str, Any] = {
            "source": [
                {
                    "id": "plugin.AI",
                    "model": {
                        "base_url": "https://old/v1",
                        "notes": {"base_url": "旧"},
                    },
                },
                {"id": "plugin.ai", "api": {"notes": {"url": "新"}}},
            ]
        }
        with tempfile.TemporaryDirectory() as tmp:
            _, lines = _apply(Path(tmp), document)

        sources = {block["id"]: block for block in document["source"]}
        self.assertEqual(sources["plugin.ai"]["api"]["notes"], {"url": "新"})
        self.assertTrue(any("并入" in line for line in lines))

    def test_owner_is_left_alone(self) -> None:
        """新来源名下的主人原样留在原段"""
        document: dict[str, Any] = {
            "source": [{"id": "plugin.ai", "chat": {"owner": "999"}}]
        }
        expected = {"source": [{"id": "plugin.ai", "chat": {"owner": "999"}}]}
        with tempfile.TemporaryDirectory() as tmp:
            changed, lines = _apply(Path(tmp), document)

        self.assertEqual((changed, lines), (False, []))
        self.assertEqual(document, expected)


class TestPersona(unittest.TestCase):
    """旧人设三件搬进新目录"""

    def test_moves_files_and_removes_empty_dir(self) -> None:
        """三件按新名搬走，旧空目录收尾删掉"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = root / "persona"
            old.mkdir()
            (old / "persona.md").write_text("人设", encoding="utf-8")
            (old / "applied.cache").write_text("缓存", encoding="utf-8")
            (old / "template.sha256").write_text("摘要", encoding="utf-8")

            changed, lines = _apply(root, {})

            self.assertTrue(changed)
            new = root / "config" / "plugin.ai.chat.persona"
            self.assertEqual((new / "main.md").read_text(encoding="utf-8"), "人设")
            self.assertEqual((new / "cache").read_text(encoding="utf-8"), "缓存")
            self.assertEqual((new / "sha").read_text(encoding="utf-8"), "摘要")
            self.assertFalse(old.exists())
            self.assertTrue(any("persona.md" in line for line in lines))

    def test_conflict_keep_new_deletes_old(self) -> None:
        """目标已有不同内容时按问人结果保留新件并删旧件"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = root / "persona"
            old.mkdir()
            (old / "persona.md").write_text("旧人设", encoding="utf-8")
            new = root / "config" / "plugin.ai.chat.persona"
            new.mkdir(parents=True)
            (new / "main.md").write_text("新人设", encoding="utf-8")

            changed, lines = _apply(root, {}, lambda *_: ConflictDecision.KEEP_NEW)

            self.assertTrue(changed)
            self.assertFalse((old / "persona.md").exists())
            self.assertEqual((new / "main.md").read_text(encoding="utf-8"), "新人设")
            self.assertTrue(any("保留新内容" in line for line in lines))

    def test_conflict_overwrite_replaces_target(self) -> None:
        """目标已有不同内容时按问人结果覆盖，原目标先留备份"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = root / "persona"
            old.mkdir()
            (old / "persona.md").write_text("旧人设", encoding="utf-8")
            new = root / "config" / "plugin.ai.chat.persona"
            new.mkdir(parents=True)
            (new / "main.md").write_text("新人设", encoding="utf-8")

            changed, lines = _apply(root, {}, lambda *_: ConflictDecision.OVERWRITE)

            self.assertTrue(changed)
            self.assertEqual((new / "main.md").read_text(encoding="utf-8"), "旧人设")
            self.assertEqual(
                (new / "main.md.bak").read_text(encoding="utf-8"), "新人设"
            )
            self.assertFalse((old / "persona.md").exists())
            self.assertTrue(any("备份" in line or "覆盖" in line for line in lines))

    def test_conflict_abort_keeps_old(self) -> None:
        """目标已有不同内容而问人取消时整份停下，旧件与配置仍在"""
        document: dict[str, Any] = {
            "source": [{"id": "plugin.AI", "model": {"base_url": "https://old/v1"}}]
        }
        expected = {
            "source": [{"id": "plugin.AI", "model": {"base_url": "https://old/v1"}}]
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            old = root / "persona"
            old.mkdir()
            (old / "persona.md").write_text("旧人设", encoding="utf-8")
            new = root / "config" / "plugin.ai.chat.persona"
            new.mkdir(parents=True)
            (new / "main.md").write_text("新人设", encoding="utf-8")

            with self.assertRaises(MigrationAborted):
                _apply(root, document, lambda *_: ConflictDecision.ABORT)

            self.assertEqual(document, expected)
            self.assertEqual((old / "persona.md").read_text(encoding="utf-8"), "旧人设")
            self.assertEqual((new / "main.md").read_text(encoding="utf-8"), "新人设")


class TestShape(unittest.TestCase):
    """计划条数与首末条形状"""

    def test_plan_entries_and_addresses(self) -> None:
        """十四条里配置十条、文件四条，首条补默认值，末条删空目录"""
        self.assertEqual(len(_PLAN), 14)
        config_changes = [
            change for change in _PLAN if isinstance(change, ConfigChange)
        ]
        path_changes = [change for change in _PLAN if isinstance(change, PathChange)]
        self.assertEqual(len(config_changes), 10)
        self.assertEqual(len(path_changes), 4)

        first = _PLAN[0]
        assert isinstance(first, ConfigChange)
        self.assertIsNone(first.before)
        self.assertEqual(first.after, ConfigAddress("plugin.AI", "model"))
        self.assertEqual(first.requires_present, ("api_key",))
        self.assertEqual(first.requires_absent, ("base_url", "model"))
        self.assertEqual(_PLAN[-1], PathChange("persona", None))

        for change in config_changes:
            for address in (change.before, change.after):
                if address is not None:
                    self.assertNotEqual(address.key, "owner")


if __name__ == "__main__":
    unittest.main()
