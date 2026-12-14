"""本机指纹索引读写

- 索引是一份 JSON，记录件名到 sha256 的对应，文件名固定 `downloaded.json`
- 下载件与 wheel 各自在自己目录放一份，形状与读写只此一套
"""

import json
from pathlib import Path

_INDEX_NAME = "downloaded.json"


def recorded_digests(target_dir: Path) -> dict[str, str]:
    """读本机索引，索引不在场或读不出即空"""
    index = target_dir / _INDEX_NAME
    try:
        data = json.loads(index.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    if not isinstance(data, dict):
        return {}
    return {
        name: digest
        for name, digest in data.items()
        if isinstance(name, str) and isinstance(digest, str)
    }


def record_digest(target_dir: Path, name: str, digest: str) -> bool:
    """把一件的指纹记进本机索引，写不进即不记"""
    records = recorded_digests(target_dir)
    records[name] = digest
    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / _INDEX_NAME).write_text(
            json.dumps(records, sort_keys=True, indent=1) + "\n", encoding="utf-8"
        )
    except OSError:
        return False
    return True
