"""清理循环用例

- 覆盖孤儿按年龄与引用判定、残留临时件按年龄删、总量从最旧删
"""

import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import cast
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from bot import _retention as retention_mod
from data import SqliteMessageStore


class _FakeStore:
    """只回收引用文件名的消息库替身"""

    def __init__(self, names: set[str]) -> None:
        self._names = names

    def referenced_media_names(self) -> set[str]:
        return set(self._names)


class TestSweepMedia(unittest.TestCase):
    """媒体目录清理"""

    def setUp(self) -> None:
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.media_dir = Path(holder.name)

    def _write(self, name: str, size: int, age: float) -> Path:
        """写一件并回拨落盘时间"""
        path = self.media_dir / name
        path.write_bytes(b"x" * size)
        stamp = time.time() - age
        os.utime(path, (stamp, stamp))
        return path

    def _sweep(self, names: set[str], budget: int) -> None:
        """按指定引用集与预算跑一轮"""
        store = cast(SqliteMessageStore, _FakeStore(names))
        with (
            patch.object(retention_mod, "MEDIA_DIR", self.media_dir),
            patch.object(retention_mod, "_BUDGET_BYTES", budget),
        ):
            retention_mod._sweep_media(store)

    def test_old_orphans_and_stale_temps_go(self) -> None:
        """旧孤儿与残留临时件删掉，未满一小时的留着"""
        referenced = self._write("ref", 1, 7200)
        orphan = self._write("old", 1, 7200)
        young = self._write("young", 1, 0)
        young_temp = self._write(".media.young.tmp", 1, 0)
        old_temp = self._write(".media.old.tmp", 1, 7200)

        self._sweep({"ref"}, 512 * 1024 * 1024)

        self.assertTrue(referenced.exists())
        self.assertFalse(orphan.exists())
        self.assertTrue(young.exists())
        self.assertTrue(young_temp.exists())
        self.assertFalse(old_temp.exists())

    def test_budget_evicts_oldest_even_if_referenced(self) -> None:
        """总量超预算时从最旧删，引用中的旧件也删"""
        old = self._write("old", 4, 7200)
        mid = self._write("mid", 4, 1800)
        new = self._write("new", 4, 0)

        self._sweep({"old"}, 8)

        self.assertFalse(old.exists())
        self.assertTrue(mid.exists())
        self.assertTrue(new.exists())

    def test_missing_directory_is_a_noop(self) -> None:
        """目录不在时直接回，不抛错"""
        missing = self.media_dir / "gone"
        store = cast(SqliteMessageStore, _FakeStore(set()))
        with patch.object(retention_mod, "MEDIA_DIR", missing):
            retention_mod._sweep_media(store)


if __name__ == "__main__":
    unittest.main()
