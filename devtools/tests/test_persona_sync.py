"""文件型人设与内置模板对账测试

- 主文件缺失时先用生效存档补建，无存档才从模板铺底并记模板戳
- 写入只保存原文，主人占位符不替换
- 未改副本自动换新，改过的副本只提示
- 外部正文与生效存档不同才列为正文复核
- 发送模型才注入主人，存档保存原文，版本比较用填入主人的正文
"""

import asyncio
import sys
import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from typing import cast
from unittest.mock import AsyncMock, Mock, PropertyMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from bundled.ai._config import CONFIG_SOURCE, PERSONA_ITEM, AIConfig
from bundled.ai._utils import open_window
from bundled.ai.core import purge_stale
from finshin_sdk import inject_owner
from finshin_sdk.domain import ChatRole
from finshin_sdk.dto import MessageDTO
from skin.messages import DialogMessage
from system.digest import text_digest
from ui._dialogs._diff import split_diff, split_diff_aligned
from utils.config import (
    SourceEntry,
    SourceKind,
    _assemble,
    current_plan,
)
from utils.config._schema import build_schema
from utils.config_state import SourceConfigView, _ConfigManager

_V1 = "# 内置模板 v1\n"
_V2 = "# 内置模板 v2\n"
_V3 = "# 内置模板 v3\n"
_EDITED = "# 我自己改过的人设\n"


class _StageBase(unittest.TestCase):
    """把模板、配置视图与实例文件换成可控值"""

    def setUp(self) -> None:
        stage = tempfile.TemporaryDirectory(prefix="finshin-persona-")
        self.addCleanup(stage.cleanup)
        self.root = Path(stage.name)
        self.template = self.root / "plugin" / "persona.md"
        self.copy = self.root / "config" / "plugin.ai.chat.persona" / "main.md"
        self.stamp = self.copy.parent / "sha"
        self.applied = self.copy.parent / "cache"
        self.entry = SourceEntry(
            SourceKind.PLUGIN,
            "ai",
            "AI 设置",
            CONFIG_SOURCE.sections,
            template_root=self.template.parent,
        )
        self.manager = _ConfigManager()
        self.manager._schema = build_schema(_assemble((self.entry,)))
        self.manager._schema_plan = current_plan()
        self.manager.load({})
        self.view = SourceConfigView(self.manager, "plugin.ai", self.template.parent)
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(
            patch("utils.config._files.CONFIG_DIR", self.root / "config")
        )
        from bot._managers import _initialization

        self.initialization = _initialization
        self.stack.enter_context(
            patch.object(_initialization, "config_view", return_value=self.view)
        )
        self.initializer = _initialization.InitializationManager(lambda: (self.entry,))

    def write_template(self, text: str) -> None:
        """写内置模板"""
        self.template.parent.mkdir(parents=True, exist_ok=True)
        self.template.write_text(text, encoding="utf-8")

    def write_copy(self, text: str) -> None:
        """写实例人设主文件"""
        self.copy.parent.mkdir(parents=True, exist_ok=True)
        self.copy.write_text(text, encoding="utf-8")

    def seed(self, text: str = _V1) -> None:
        """从模板铺出主文件、存档与戳"""
        self.write_template(text)
        self.assertTrue(self.view.ensure_text(PERSONA_ITEM))

    def sync(self) -> tuple[tuple[object, ...], tuple[object, ...]]:
        """跑一次模板对账"""
        return self.initializer.scan_file_configs()


class TestEnsureText(_StageBase):
    """主文件补建与模板读取"""

    def test_missing_copy_created_with_pair_and_stamp(self) -> None:
        """副本缺失时三件一起建好"""
        self.write_template(_V1)

        self.assertTrue(self.view.ensure_text(PERSONA_ITEM))

        self.assertEqual(self.copy.read_text(encoding="utf-8"), _V1)
        self.assertEqual(self.applied.read_text(encoding="utf-8"), _V1)
        self.assertEqual(self.stamp.read_text(encoding="utf-8"), text_digest(_V1))

    def test_missing_copy_restored_from_applied_cache(self) -> None:
        """只有生效存档时按它补主文件，不读模板也不刷戳"""
        self.applied.parent.mkdir(parents=True)
        self.applied.write_text(_EDITED, encoding="utf-8")

        with patch.object(self.view, "template_text") as template:
            self.assertTrue(self.view.ensure_text(PERSONA_ITEM))

        template.assert_not_called()
        self.assertEqual(self.copy.read_text(encoding="utf-8"), _EDITED)
        self.assertEqual(self.applied.read_text(encoding="utf-8"), _EDITED)
        self.assertFalse(self.stamp.exists())

    def test_missing_copy_restored_from_empty_applied_cache(self) -> None:
        """生效正文为空时按空串补主文件，不退回模板"""
        self.write_template(_V1)
        self.applied.parent.mkdir(parents=True)
        self.applied.write_text("", encoding="utf-8")

        self.assertTrue(self.view.ensure_text(PERSONA_ITEM))

        self.assertEqual(self.copy.read_text(encoding="utf-8"), "")
        self.assertEqual(self.view.read_applied(PERSONA_ITEM), "")
        self.assertFalse(self.stamp.exists())

    def test_existing_copy_kept(self) -> None:
        """主文件已在即不覆盖，也不刷戳"""
        self.seed()
        self.write_copy(_EDITED)
        stamp = self.stamp.read_text(encoding="utf-8")

        self.assertTrue(self.view.ensure_text(PERSONA_ITEM))

        self.assertEqual(self.copy.read_text(encoding="utf-8"), _EDITED)
        self.assertEqual(self.stamp.read_text(encoding="utf-8"), stamp)

    def test_absent_template_returns_false(self) -> None:
        """模板缺失时不留半个主文件"""
        self.assertFalse(self.view.ensure_text(PERSONA_ITEM))
        self.assertFalse(self.copy.exists())

    def test_template_read_as_is(self) -> None:
        """模板按原文读出，不注入主人"""
        self.write_template("主人是 {OWNER_ID}\n")
        self.assertEqual(self.view.template_text(PERSONA_ITEM), "主人是 {OWNER_ID}\n")


class TestWriteText(_StageBase):
    """正文与生效存档成对写入"""

    def test_raw_text_written_to_both(self) -> None:
        """主人占位符保持字面，主文件与存档同批更新"""
        self.seed()
        text = "主人是 {OWNER_ID}\n"

        self.assertTrue(self.view.write_text(PERSONA_ITEM, text))

        self.assertEqual(self.copy.read_text(encoding="utf-8"), text)
        self.assertEqual(self.applied.read_text(encoding="utf-8"), text)

    def test_unwritable_pair_returns_false(self) -> None:
        """存档写不进即整次失败，主文件保持原样"""
        self.seed()
        self.applied.unlink()
        self.applied.mkdir()

        self.assertFalse(self.view.write_text(PERSONA_ITEM, _V2))

        self.assertEqual(self.copy.read_text(encoding="utf-8"), _V1)

    def test_stamp_only_changes_when_requested(self) -> None:
        """写正文不刷模板戳"""
        self.seed()
        stamp = self.stamp.read_text(encoding="utf-8")

        self.view.write_text(PERSONA_ITEM, _EDITED)

        self.assertEqual(self.stamp.read_text(encoding="utf-8"), stamp)


class TestSyncPersona(_StageBase):
    """副本、模板与戳三方比对"""

    def test_matching_template_writes_stamp_only(self) -> None:
        """副本已是当前模板即只补戳，不提示"""
        self.write_template(_V1)
        self.write_copy(_V1)

        self.assertEqual(self.sync(), ((), ()))

        self.assertEqual(self.stamp.read_text(encoding="utf-8"), text_digest(_V1))

    def test_untouched_copy_auto_updated(self) -> None:
        """副本仍是旧模板原文即交回自动换新"""
        self.seed(_V1)
        self.write_template(_V2)

        updates, reviews = self.sync()

        self.assertEqual(reviews, ())
        self.assertEqual(len(updates), 1)
        self.assertEqual(updates[0].text, _V2)
        self.assertEqual(updates[0].root, self.template.parent)

    def test_edited_copy_requests_review_without_stamp_change(self) -> None:
        """改过的副本不覆盖，只交回复核项"""
        self.seed(_V1)
        self.write_copy(_EDITED)
        self.write_template(_V2)
        stamp = self.stamp.read_text(encoding="utf-8")

        updates, reviews = self.sync()

        self.assertEqual(updates, ())
        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0].source, "plugin.ai")
        self.assertEqual(reviews[0].item, PERSONA_ITEM)
        self.assertEqual(self.copy.read_text(encoding="utf-8"), _EDITED)
        self.assertEqual(self.stamp.read_text(encoding="utf-8"), stamp)

    def test_current_stamp_does_not_repeat_prompt(self) -> None:
        """同一版模板已提示过即不再打扰"""
        self.seed(_V1)
        self.view.write_text(PERSONA_ITEM, _EDITED)
        self.write_template(_V2)
        self.view.stamp_template(PERSONA_ITEM)

        self.assertEqual(self.sync(), ((), ()))

    def test_next_template_notifies_again(self) -> None:
        """模板再换版，改过的副本重新提示"""
        self.seed(_V1)
        self.write_copy(_EDITED)
        self.write_template(_V2)
        self.sync()
        self.view.stamp_template(PERSONA_ITEM)
        self.write_template(_V3)

        _, reviews = self.sync()

        self.assertEqual(len(reviews), 1)

    def test_legacy_copy_without_stamp_only_notifies(self) -> None:
        """无戳副本无从证明未改动，只提示"""
        self.write_template(_V2)
        self.write_copy(_V1)

        updates, reviews = self.sync()

        self.assertEqual(updates, ())
        self.assertEqual(len(reviews), 1)
        self.assertEqual(self.copy.read_text(encoding="utf-8"), _V1)
        self.assertFalse(self.stamp.exists())

    def test_crlf_counts_as_untouched(self) -> None:
        """只换 CRLF 行尾仍按未改动自动更新"""
        self.seed(_V1)
        self.copy.write_bytes(_V1.encode("utf-8").replace(b"\n", b"\r\n"))
        self.write_template(_V2)

        updates, reviews = self.sync()

        self.assertEqual(reviews, ())
        self.assertEqual([row.text for row in updates], [_V2])

    def test_external_edit_wins_over_template_review(self) -> None:
        """同项外部正文变化只交一次正文复核"""
        self.seed(_V1)
        self.write_template(_V2)
        self.write_copy(_EDITED)

        updates, reviews = self.sync()

        self.assertEqual(updates, ())
        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0].old, _V1)
        self.assertEqual(reviews[0].new, _EDITED)


class TestExternalDetection(_StageBase):
    """启动比对主文件与生效存档"""

    def test_edited_copy_requests_resolve(self) -> None:
        """外部正文变化即带两栏名字发复核项"""
        self.seed(_V1)
        self.write_copy(_EDITED)

        _, reviews = self.sync()

        self.assertEqual(len(reviews), 1)
        self.assertEqual(reviews[0].old, _V1)
        self.assertEqual(reviews[0].new, _EDITED)
        self.assertEqual(reviews[0].old_label, DialogMessage.SETUP_FILE_LABEL_SAVED)
        self.assertEqual(reviews[0].new_label, DialogMessage.SETUP_FILE_LABEL_FILE)
        self.assertEqual(reviews[0].source, "plugin.ai")
        self.assertEqual(reviews[0].item, PERSONA_ITEM)
        self.assertEqual(reviews[0].root, self.template.parent)

    def test_same_text_stays_silent(self) -> None:
        """主文件与存档一致不打扰"""
        self.seed()

        self.assertEqual(self.sync(), ((), ()))

    def test_empty_applied_body_stays_silent(self) -> None:
        """空正文已生效时按空串比对"""
        self.seed(_V1)
        self.view.write_text(PERSONA_ITEM, "")

        self.assertEqual(self.sync(), ((), ()))

        self.assertEqual(self.copy.read_text(encoding="utf-8"), "")

    def test_missing_file_stays_silent(self) -> None:
        """主文件缺失不拿空串开拍板窗"""
        self.seed()
        self.copy.unlink()

        self.assertEqual(self.sync(), ((), ()))


class TestAIConfigPersona(_StageBase):
    """运行期注入与版本比较"""

    def test_owner_change_changes_prompt_and_version(self) -> None:
        """换主人即换发模型正文与生效基准，原文不动"""
        self.seed("主人是 {OWNER_ID}\n")
        with patch.object(
            SourceConfigView, "owner_id", new_callable=PropertyMock
        ) as owner:
            owner.return_value = "456"
            config = AIConfig(self.view)
            self.assertEqual(config.persona, "主人是 {OWNER_ID}\n")
            self.assertEqual(config.prompt, "主人是 456\n")
            config.mark_prompt_applied()
            self.assertFalse(config.prompt_changed())

            owner.return_value = "789"
            self.assertTrue(config.prompt_changed())

    def test_owner_change_drops_window_history(self) -> None:
        """提示词版本不符时窗口只留当前提示词"""
        history = (
            MessageDTO(role=ChatRole.SYSTEM, content="主人是 456\n"),
            MessageDTO(role=ChatRole.USER, content="你好"),
            MessageDTO(role=ChatRole.ASSISTANT, content="你好，旅行者"),
        )
        window = open_window("主人是 789\n", history)

        self.assertEqual(window[0].content, "主人是 789\n")
        self.assertEqual(len(window), 1)

    def test_stale_prompt_clears_history_and_records(self) -> None:
        """库里提示词不符即清全部历史并记下新基准"""
        mark = Mock()
        config = cast(
            AIConfig,
            SimpleNamespace(prompt="主人是 789\n", mark_prompt_applied=mark),
        )
        snapshot = SimpleNamespace(
            messages=(MessageDTO(role=ChatRole.SYSTEM, content="主人是 456\n"),)
        )
        with (
            patch(
                "bundled.ai.core._store._read_session",
                new=AsyncMock(return_value=snapshot),
            ),
            patch("bundled.ai.core._store._purge_history", new=AsyncMock()) as purge,
        ):
            asyncio.run(purge_stale(config, "s"))

        purge.assert_awaited_once()
        mark.assert_called_once()

    def test_inject_owner_keeps_missing_placeholder(self) -> None:
        """没有占位符的正文不追加主人"""
        self.assertEqual(inject_owner(_V1, "456"), _V1)

    def test_persona_reads_applied_not_disk_copy(self) -> None:
        """只改主文件时仍读上次生效，成对写后才读新正文"""
        self.seed(_V1)
        self.write_copy(_EDITED)
        config = AIConfig(self.view)
        self.assertEqual(config.persona, _V1)

        self.view.write_text(PERSONA_ITEM, _V2)

        self.assertEqual(config.persona, _V2)

    def test_empty_body_reads_as_empty_not_template(self) -> None:
        """生效正文为空时读出空串，不退回内置模板"""
        self.seed(_V1)
        self.view.write_text(PERSONA_ITEM, "")

        self.assertEqual(AIConfig(self.view).persona, "")

    def test_body_change_detected(self) -> None:
        """正文变化才判需要清历史"""
        self.seed(_V1)
        config = AIConfig(self.view)
        config.mark_prompt_applied()
        self.view.write_text(PERSONA_ITEM, _V2)

        self.assertTrue(config.prompt_changed())

    def test_first_prompt_dispatch_stays_pending_until_applied(self) -> None:
        """首次比对按变化处理，清理成功后才记基准"""
        self.seed(_V1)
        config = AIConfig(self.view)

        self.assertTrue(config.prompt_changed())
        self.assertTrue(config.prompt_changed())
        config.mark_prompt_applied()
        self.assertFalse(config.prompt_changed())

    def test_pending_persona_change_after_start_clears_history(self) -> None:
        """启动不预记基准，随后补派发仍能清掉旧历史"""
        from bundled.ai import AIPlugin

        self.seed(_V1)
        plugin = AIPlugin()
        plugin.bind_config(self.view)
        subscriptions = plugin.contract().subscriptions
        event = SimpleNamespace()
        with (
            patch("bundled.ai._report_lost_tasks", new=AsyncMock()),
            patch("bundled.ai.core._store._purge_history", new=AsyncMock()) as purge,
        ):
            asyncio.run(subscriptions[0].run(event))
            self.view.write_text(PERSONA_ITEM, _V2)
            asyncio.run(subscriptions[1].run(event))

        purge.assert_awaited_once()
        self.assertFalse(plugin._config.prompt_changed())


class TestStartupOrder(unittest.TestCase):
    """启动先收齐文件更新与复核，再起服务"""

    def test_order_and_commits(self) -> None:
        """自动更新静默落盘，复核清空后才应用配置"""
        from bot._managers import BotManager

        order: list[str] = []
        commits: list[tuple[str, bool, bool]] = []
        review = SimpleNamespace(
            source="plugin.ai", item=PERSONA_ITEM, root=Path("templates")
        )
        update = SimpleNamespace(
            source="plugin.ai", item=PERSONA_ITEM, root=Path("templates"), text=_V2
        )

        async def execute() -> None:
            order.append("init")

        async def load_config() -> None:
            order.append("settings")

        async def apply_config() -> None:
            order.append("apply")

        async def commit(
            text: str,
            label: str,
            source: str,
            item: object,
            root: object,
            *,
            dispatch: bool,
            notify: bool,
        ) -> None:
            commits.append((text, dispatch, notify))

        manager = BotManager.__new__(BotManager)
        manager._shutdown = False
        manager._initializer = SimpleNamespace(
            execute=execute,
            scan_file_configs=lambda: order.append("scan") or ((update,), (review,)),
        )
        manager._applier = SimpleNamespace(apply_config=apply_config)
        manager._file_applier = SimpleNamespace(commit_file_config=commit)
        manager._settings_manager = SimpleNamespace(execute=load_config)

        def finish_review(*args: object) -> None:
            order.append("review")
            future = manager._file_reviews_done
            if future is not None:
                future.set_result(None)

        with (
            patch("bot._managers._manager.gui_bridge.request_file_update") as request,
            patch("bot._managers._manager.gui_bridge.startup_ready") as ready,
        ):
            request.emit.side_effect = finish_review
            asyncio.run(manager.start())

        self.assertEqual(order, ["init", "settings", "scan", "review", "apply"])
        self.assertEqual(commits, [(_V2, False, False)])
        request.emit.assert_called_once_with(
            "plugin.ai", PERSONA_ITEM, Path("templates")
        )
        ready.emit.assert_called_once()


class TestDiffFold(unittest.TestCase):
    """两栏比对的补位与未改动折叠"""

    def setUp(self) -> None:
        self.old = [f"第 {i} 行" for i in range(1, 41)]

    def _kinds(self, rows: list[list[tuple[str, str]]]) -> list[str]:
        return [kind for line in rows for kind, _ in line]

    def test_long_equal_run_folds(self) -> None:
        new = self.old[:]
        new[2] = "第 2 行改过"
        left, right = split_diff_aligned(
            self.old, new, DialogMessage.SETUP_FILE_RESOLVE_SKIP, context=3
        )
        self.assertEqual(len(left), len(right))
        hints = [text for line in left for kind, text in line if kind == "skip"]
        self.assertEqual(hints, [DialogMessage.SETUP_FILE_RESOLVE_SKIP.format(n=31)])

    def test_short_equal_run_stays(self) -> None:
        old = [f"第 {i} 行" for i in range(1, 9)]
        new = old[:]
        new[2] = "第 3 行改过"
        new[5] = "第 6 行改过"
        left, _ = split_diff_aligned(
            old, new, DialogMessage.SETUP_FILE_RESOLVE_SKIP, context=3
        )
        self.assertNotIn("skip", self._kinds(left))
        self.assertEqual(len(left), 8)

    def test_no_context_shows_every_line(self) -> None:
        new = self.old[:]
        new[2] = "第 2 行改过"
        left, right = split_diff_aligned(
            self.old, new, DialogMessage.SETUP_FILE_RESOLVE_SKIP, context=None
        )
        self.assertEqual([len(left), len(right)], [40, 40])
        self.assertNotIn("skip", self._kinds(left))

    def test_delete_pads_the_other_side(self) -> None:
        new = self.old[:2] + self.old[5:]
        left, right = split_diff_aligned(
            self.old, new, DialogMessage.SETUP_FILE_RESOLVE_SKIP, context=None
        )
        self.assertEqual(len(left), len(right))
        self.assertEqual(self._kinds(right).count("blank"), 3)
        self.assertEqual(self._kinds(left).count("del"), 3)

    def test_split_diff_stays_ragged(self) -> None:
        new = self.old[:2] + self.old[5:]
        left, right = split_diff(self.old, new)
        self.assertEqual([len(left), len(right)], [40, 37])
        self.assertNotIn("blank", self._kinds(right))


if __name__ == "__main__":
    unittest.main(verbosity=2)
