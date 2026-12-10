"""消息库实装

- 消息表按「平台＋容器＋消息号」定位，每次调用单独开短连接
- 媒体条目按事件顺序存成 JSON，取图回写的本地路径留在原位
"""

import json
import sqlite3
import time
from contextlib import closing
from pathlib import Path

from finshin_sdk.domain import ContentKind
from finshin_sdk.domain.ids import ContainerCode, MessageId, PlatformCode, UserId
from finshin_sdk.dto import (
    InboundEventDTO,
    MediaEntryDTO,
    MessageRefDTO,
    StoredMessageDTO,
)

# 连接等待上限，秒，也是并发写的重试窗口
_CONNECT_TIMEOUT_S = 5

_EMPTY_MEDIA = "[]"

_COLUMNS = (
    "platform, container, message_id, sender_id, sender_name, created_at,"
    " text, media, reply_sender_id, reply_sender_name, reply_text,"
    " reply_kind, reply_to_bot"
)

# 重放不覆盖 media：已取回的本地路径不能因入站重复被清空
_UPSERT = f"""
INSERT INTO message({_COLUMNS})
VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
ON CONFLICT(platform, container, message_id) DO UPDATE SET
    sender_id = excluded.sender_id,
    sender_name = excluded.sender_name,
    created_at = excluded.created_at,
    text = excluded.text,
    reply_sender_id = excluded.reply_sender_id,
    reply_sender_name = excluded.reply_sender_name,
    reply_text = excluded.reply_text,
    reply_kind = excluded.reply_kind,
    reply_to_bot = excluded.reply_to_bot
"""

_WHERE_REF = "WHERE platform = ? AND container = ? AND message_id = ?"

# 纯文字按容器只留最新若干行，倒序取到上限后把余下的删掉
_TRIM_TEXT = f"""
DELETE FROM message WHERE rowid IN (
    SELECT rowid FROM message
    WHERE platform = ? AND container = ? AND media = '{_EMPTY_MEDIA}'
    ORDER BY created_at DESC, rowid DESC
    LIMIT -1 OFFSET ?
)
"""


class SqliteMessageStore:
    """宿主消息库的 SQLite 实装"""

    def __init__(self, db_path: Path) -> None:
        self._db_path = db_path

    def fetch_message(self, ref: MessageRefDTO) -> StoredMessageDTO | None:
        """按定位取一行，缺行即空"""
        with closing(self._connect()) as conn:
            row = conn.execute(
                f"SELECT {_COLUMNS} FROM message {_WHERE_REF}",
                (ref.platform, ref.container, ref.message_id),
            ).fetchone()
        if row is None:
            return None
        return StoredMessageDTO(
            ref=ref,
            sender_id=UserId(row["sender_id"]),
            sender_name=row["sender_name"],
            created_at=row["created_at"],
            text=row["text"],
            media=_decode_media(row["media"]),
            reply_sender_id=UserId(row["reply_sender_id"]),
            reply_sender_name=row["reply_sender_name"],
            reply_text=row["reply_text"],
            reply_kind=ContentKind(row["reply_kind"]),
            reply_to_bot=bool(row["reply_to_bot"]),
        )

    def record(self, event: InboundEventDTO) -> None:
        """写入一条入站事件

        - 同一定位重放时保留已有媒体列，其余字段以最新为准
        """
        ref = event.ref
        with closing(self._connect()) as conn:
            conn.execute(
                _UPSERT,
                (
                    ref.platform,
                    ref.container,
                    ref.message_id,
                    event.principal.user,
                    event.display_name,
                    time.time(),
                    event.content.text,
                    _encode_media(event.content.media),
                    event.reply_sender_id,
                    event.reply_sender_name,
                    event.reply_text,
                    event.reply_kind,
                    int(event.reply_to_bot),
                ),
            )
            conn.commit()

    def remember_media_paths(self, ref: MessageRefDTO, paths: tuple[str, ...]) -> None:
        """把取回的本地路径按位置写回该行媒体

        - 多出的路径忽略，空串不覆盖旧值
        """
        if not paths:
            return
        with closing(self._connect()) as conn:
            row = conn.execute(
                f"SELECT media FROM message {_WHERE_REF}",
                (ref.platform, ref.container, ref.message_id),
            ).fetchone()
            if row is None:
                return
            entries = json.loads(row["media"] or _EMPTY_MEDIA)
            if not _apply_paths(entries, paths):
                return
            conn.execute(
                f"UPDATE message SET media = ? {_WHERE_REF}",
                (
                    _dump_media(entries),
                    ref.platform,
                    ref.container,
                    ref.message_id,
                ),
            )
            conn.commit()

    def clear_container(self, platform: PlatformCode, container: ContainerCode) -> int:
        """按平台＋容器删行，回删掉的行数"""
        with closing(self._connect()) as conn:
            cursor = conn.execute(
                "DELETE FROM message WHERE platform = ? AND container = ?",
                (platform, container),
            )
            conn.commit()
            return cursor.rowcount

    def purge_rows(self, now: float, retention_seconds: float, text_cap: int) -> None:
        """先按保留期删旧行，再按容器压纯文字行上限"""
        cutoff = now - retention_seconds
        with closing(self._connect()) as conn:
            conn.execute("DELETE FROM message WHERE created_at < ?", (cutoff,))
            containers = conn.execute(
                "SELECT DISTINCT platform, container FROM message"
            ).fetchall()
            for row in containers:
                conn.execute(_TRIM_TEXT, (row["platform"], row["container"], text_cap))
            conn.commit()

    def referenced_media_names(self) -> set[str]:
        """收集全部行里已取回的缓存文件名"""
        names: set[str] = set()
        with closing(self._connect()) as conn:
            rows = conn.execute("SELECT media FROM message").fetchall()
        for row in rows:
            for entry in json.loads(row["media"] or _EMPTY_MEDIA):
                path = entry.get("local_path") or ""
                if path:
                    names.add(Path(path).name)
        return names

    def _connect(self) -> sqlite3.Connection:
        """按库文件开一条短连接"""
        conn = sqlite3.connect(self._db_path, timeout=_CONNECT_TIMEOUT_S)
        conn.row_factory = sqlite3.Row
        return conn


def _apply_paths(entries: list[dict[str, object]], paths: tuple[str, ...]) -> bool:
    """按位置写入非空路径，交出是否动过"""
    changed = False
    for index, path in enumerate(paths):
        if index >= len(entries) or not path:
            continue
        if entries[index].get("local_path") != path:
            entries[index]["local_path"] = path
            changed = True
    return changed


def _encode_media(media: tuple[MediaEntryDTO, ...]) -> str:
    """媒体条目编码为紧凑 JSON，空元组即空表"""
    if not media:
        return _EMPTY_MEDIA
    return _dump_media(
        [
            {
                "kind": entry.kind,
                "local_path": entry.local_path,
                "size_bytes": entry.size_bytes,
                "message_id": entry.message_id,
                "caption": entry.caption,
            }
            for entry in media
        ]
    )


def _decode_media(raw: str) -> tuple[MediaEntryDTO, ...]:
    """JSON 还原为媒体条目元组"""
    if not raw:
        return ()
    return tuple(
        MediaEntryDTO(
            kind=ContentKind(item["kind"]),
            local_path=item.get("local_path", ""),
            size_bytes=int(item.get("size_bytes", 0)),
            message_id=MessageId(item.get("message_id", "")),
            caption=item.get("caption", ""),
        )
        for item in json.loads(raw)
    )


def _dump_media(entries: list[dict[str, object]]) -> str:
    """条目表转紧凑 JSON"""
    return json.dumps(entries, ensure_ascii=False, separators=(",", ":"))
