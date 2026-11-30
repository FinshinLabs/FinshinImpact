"""系统层窗口操作

- 摘置顶走 SetWindowPos，并带不动属主 z 序的开关
- 非 Windows 与空句柄不对系统做任何调用
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system import shell  # noqa: E402

# 置顶层级与各道开关，测试按系统常量核对
_HWND_NOTOPMOST = -2
_SWP_NOMOVE = 0x0002
_SWP_NOSIZE = 0x0001
_SWP_NOACTIVATE = 0x0010
_SWP_NOOWNERZORDER = 0x0200


class DropTopmostTest(unittest.TestCase):
    """摘置顶的系统调用形状"""

    def test_demotes_without_moving_owner(self) -> None:
        """用 SetWindowPos 摘顶层，禁移动、禁激活、禁带动属主"""
        user32 = MagicMock()
        user32.SetWindowPos.return_value = 1
        with (
            patch.object(shell.sys, "platform", "win32"),
            patch.object(shell.ctypes, "windll", MagicMock(user32=user32)),
        ):
            self.assertTrue(shell.drop_topmost(123))

        args, _ = user32.SetWindowPos.call_args
        self.assertEqual(args[0].value, 123)
        self.assertEqual(args[1].value & 0xFFFFFFFF, 0xFFFFFFFE)  # HWND_NOTOPMOST
        self.assertEqual(
            args[6],
            _SWP_NOMOVE | _SWP_NOSIZE | _SWP_NOACTIVATE | _SWP_NOOWNERZORDER,
        )
        user32.SetWindowLongPtrW.assert_not_called()

    def test_missing_attribute_returns_false(self) -> None:
        """非 Windows 与空句柄一律回 False"""
        with patch.object(shell.sys, "platform", "linux"):
            self.assertFalse(shell.drop_topmost(123))
        self.assertFalse(shell.drop_topmost(0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
