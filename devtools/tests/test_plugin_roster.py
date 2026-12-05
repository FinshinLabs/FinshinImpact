"""本体插件名册的单元测试

- 随包短名表三只恒在场
- 包内固定模块名与属性名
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
    PLUGIN_ENTRY_ATTR,
    is_plugin_enabled,
    resolve_claims,
)


class TestBundledRoster(unittest.TestCase):
    """随包名单与包内固定名字"""

    def test_bundled_plugins_include_grant(self) -> None:
        """随包名单三只，启用集为空也在场"""
        self.assertEqual(BUNDLED_PLUGINS, frozenset({"help", "grant", "ai"}))
        for name in BUNDLED_PLUGINS:
            self.assertTrue(is_plugin_enabled(name, None))

    def test_entry_markers_are_fixed(self) -> None:
        """包内代码模块名与两个属性名按约定字面"""
        self.assertEqual(PLUGIN_CODE_MODULE, "plugin")
        self.assertEqual(PLUGIN_ENTRY_ATTR, "Plugin")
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
