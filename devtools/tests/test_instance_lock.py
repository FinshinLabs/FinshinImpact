"""实例锁探测的单元测试

- 有真实命名互斥体时探测为真，关掉句柄后为假
- 没有任何互斥体时探测为假
- 打开失败但锁不存在以外的错误按在跑处理
"""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SRC_DIR = Path(__file__).resolve().parents[2] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from system import instance_lock
from system.instance_lock import _mutex_name, is_instance_running

_CreateMutexW = instance_lock._CreateMutexW
_CloseHandle = instance_lock._CloseHandle

_RUN = os.getpid()


class InstanceRunningProbe(unittest.TestCase):
    """覆盖句柄在、句柄关掉、锁不存在、打开失败四种探测"""

    def test_live_handle_reads_running(self) -> None:
        """同身份锁活着即判在跑，关掉句柄后即停"""
        code = f"tg.probe-live-{_RUN}"
        handle = _CreateMutexW(None, False, _mutex_name(code))
        self.assertTrue(handle)
        try:
            self.assertTrue(is_instance_running(code))
        finally:
            _CloseHandle(handle)
        self.assertFalse(is_instance_running(code))

    def test_absent_mutex_reads_stopped(self) -> None:
        """无锁即放行"""
        self.assertFalse(is_instance_running(f"tg.probe-absent-{_RUN}"))

    def test_open_failure_reads_running(self) -> None:
        """打开失败又拿不到锁不存在错误码时按在跑处理"""
        with (
            patch.object(instance_lock, "_OpenMutexW", return_value=0),
            patch.object(instance_lock.ctypes, "GetLastError", return_value=5),
        ):
            self.assertTrue(is_instance_running(f"tg.probe-denied-{_RUN}"))


if __name__ == "__main__":
    unittest.main()
