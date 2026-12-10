"""消息与媒体缓存清理

- 每小时按保留期压消息行并清媒体目录
- 孤儿与残留临时件按落盘满一小时删除，总量超限从最旧删起
"""

import asyncio
import time
from pathlib import Path

from data import SqliteMessageStore
from utils.logger import get_logger
from utils.paths import MEDIA_DIR

from ._message_host import message_store

# 两轮清理间隔，秒
_INTERVAL_S = 3600

# 消息行保留期，秒，即七天
_RETENTION_S = 7 * 86400

# 每容器纯文字行上限
_TEXT_CAP = 10_000

# 孤儿缓存最短在盘时间，秒，避开刚取回还没回写的路径
_ORPHAN_AGE_S = 3600

# 媒体目录总量上限，字节，即 512 MiB
_BUDGET_BYTES = 512 * 1024 * 1024

# 写入中的临时件前缀，与 SDK 的 write_media_cache 同值，满一小时后清掉
_TEMP_PREFIX = ".media."

_LOG = get_logger("Retention")


async def run_retention() -> None:
    """常驻清理循环

    - 第一轮也等满间隔，启动不扫盘
    - 单轮失败只记日志，下一轮照跑
    """
    store = message_store()
    while True:
        await asyncio.sleep(_INTERVAL_S)
        try:
            store.purge_rows(time.time(), _RETENTION_S, _TEXT_CAP)
            _sweep_media(store)
        except Exception as e:
            _LOG.send_error("定期清理失败", e)


def _sweep_media(store: SqliteMessageStore) -> None:
    """删孤儿缓存，再把总量从最旧删到预算内

    - 超限时被引用的旧缓存也删，用图时按需重取
    """
    if not MEDIA_DIR.is_dir():
        return
    referenced = store.referenced_media_names()
    now = time.time()
    kept: list[tuple[float, int, Path]] = []
    for path in MEDIA_DIR.iterdir():
        if not path.is_file():
            continue
        stat = path.stat()
        if path.name.startswith(_TEMP_PREFIX):
            if now - stat.st_mtime > _ORPHAN_AGE_S:
                path.unlink(missing_ok=True)
            continue
        if path.name not in referenced and now - stat.st_mtime > _ORPHAN_AGE_S:
            path.unlink(missing_ok=True)
            continue
        kept.append((stat.st_mtime, stat.st_size, path))
    total = sum(size for _, size, _ in kept)
    for _, size, path in sorted(kept, key=lambda item: item[0]):
        if total <= _BUDGET_BYTES:
            break
        path.unlink(missing_ok=True)
        total -= size
