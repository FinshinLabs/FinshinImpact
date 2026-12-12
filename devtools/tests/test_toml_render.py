"""TOML 渲染单源测试

- 迁移渲染与配置写盘各自覆盖共享渲染
- 值类型取并集，tuple、嵌套 Mapping 与控制符转义都在
"""

import sys
import unittest
from datetime import UTC, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from system._migration_runner._toml import render
from system.toml_syntax import render_value
from utils.config._io import _render_config


class TestSharedRender(unittest.TestCase):
    """共享渲染经两条入口的行为"""

    def test_toml_side_covers_tuple_and_control(self) -> None:
        """迁移渲染输出 tuple、控制符与 UTC 时间尾"""
        text = render(
            {
                "items": (1, 2),
                "label": "a\x01b",
                "stamp": datetime(2026, 1, 2, 3, 4, tzinfo=UTC),
            }
        )
        self.assertIn("items = [1, 2]", text)
        self.assertIn('label = "a\\u0001b"', text)
        self.assertIn("stamp = 2026-01-02T03:04:00Z", text)

    def test_config_side_covers_nested_mapping_and_control(self) -> None:
        """配置写盘输出嵌套 Mapping 与控制符"""
        text = _render_config(
            {"plugin.ai.chat": {"nested": {"inner": "x\x01"}, "items": (1, 2)}},
            notes={},
        )
        self.assertIn('nested = { inner = "x\\u0001" }', text)
        self.assertIn("items = [1, 2]", text)

    def test_unsupported_type_message(self) -> None:
        """未支持类型走共享报错"""
        with self.assertRaisesRegex(TypeError, "配置值不支持 set"):
            render_value({1, 2})


if __name__ == "__main__":
    unittest.main()
