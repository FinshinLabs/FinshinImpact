"""本体插件名册的单元测试

- 随包短名表三只恒在场
- 入口点键名与值字面固定
- 表外插件抢随包命令名记冲突
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from finshin_sdk.domain import CommandTaken, PluginClaim
from system.plugin_roster import (
    BUNDLED_PLUGINS,
    PLUGIN_CODE_MODULE,
    PLUGIN_DECLARATION_ATTR,
    is_plugin_enabled,
    resolve_claims,
)


class TestBundledRoster(unittest.TestCase):
    """随包名单与入口点记号"""

    def test_bundled_plugins_include_grant(self) -> None:
        """随包名单三只，启用集为空也在场"""
        self.assertEqual(BUNDLED_PLUGINS, frozenset({"help", "grant", "ai"}))
        for name in BUNDLED_PLUGINS:
            self.assertTrue(is_plugin_enabled(name, None))

    def test_entry_markers_are_fixed(self) -> None:
        """入口点里代码模块名与声明属性名按约定字面"""
        self.assertEqual(PLUGIN_CODE_MODULE, "plugin")
        self.assertEqual(PLUGIN_DECLARATION_ATTR, "DECLARATION")


class TestClaimResolution(unittest.TestCase):
    """命令名抢占判定"""

    def test_resolve_claims_prefers_bundled_plugin(self) -> None:
        """随包插件拿走同名命令，表外插件记冲突"""
        allowed, conflicts = resolve_claims(
            (
                PluginClaim("help", ("ping",), bundled=True),
                PluginClaim("demo", ("ping",)),
            ),
            frozenset({"demo"}),
        )

        self.assertEqual(allowed, frozenset({"help"}))
        self.assertEqual(conflicts, {"demo": (CommandTaken("ping", claimant="help"),)})


if __name__ == "__main__":
    unittest.main()
