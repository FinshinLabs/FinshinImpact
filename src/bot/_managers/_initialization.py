"""初始化管理器

- 文件检查、文件型配置模板对账与库结构迁移
"""

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from data import (
    SUPPORTED_SCHEMA,
    check_schema_compatible,
    close_all,
    get_connection,
    run_migrations,
)
from finshin_sdk.domain.config import ConfigRef
from skin.messages import DialogMessage
from system.digest import text_digest
from utils.config import SourceEntry, read_template_stamp, source_identity
from utils.config_state import SourceConfigView, config_view
from utils.init_files import init_project_files
from utils.lifecycle import register_lifecycle
from utils.paths import AI_SESSION_DB, DB_BACKUP_DIR, DB_FILE

from ._base import BaseManager
from ._session_carry import carry_sessions


@dataclass(frozen=True)
class _FileUpdate:
    """未改副本的自动更新"""

    source: str
    item: ConfigRef
    root: Path | None
    text: str


@dataclass(frozen=True)
class _FileTemplateReview:
    """模板更新复核"""

    source: str
    item: ConfigRef
    root: Path | None


@dataclass(frozen=True)
class FileContentReview:
    """盘上正文复核"""

    source: str
    item: ConfigRef
    root: Path | None
    old: str
    new: str
    old_label: str
    new_label: str


_FileReview = _FileTemplateReview | FileContentReview


class InitializationManager(BaseManager):
    """初始化管理器"""

    LOGGER_NAME = "Init"

    def __init__(self, sources: Callable[[], tuple[SourceEntry, ...]]) -> None:
        super().__init__()
        self._sources = sources

    async def _execute(self) -> None:
        """建好路径再升库结构"""
        self._init_files()
        await self._migrate_database()

    def _init_files(self) -> None:
        """建好运行目录"""
        self.logger.info("正在创建路径...")
        init_project_files()

    def _file_views(
        self,
    ) -> tuple[tuple[SourceEntry, SourceConfigView, ConfigRef], ...]:
        """按来源、页签与字段顺序列出文件型配置项"""
        items: list[tuple[SourceEntry, SourceConfigView, ConfigRef]] = []
        for entry in self._sources():
            source = source_identity(entry.kind, entry.code)
            view = config_view(source, entry.template_root)
            for tab in entry.sections:
                for field in tab.fields:
                    if field.template:
                        items.append((entry, view, ConfigRef(tab.section, field.key)))
        return tuple(items)

    def scan_file_configs(
        self,
    ) -> tuple[tuple[_FileUpdate, ...], tuple[_FileReview, ...]]:
        """一次收齐自动更新与待复核项"""
        updates: list[_FileUpdate] = []
        reviews: list[_FileReview] = []
        for entry, view, item in self._file_views():
            template = view.template_text(item)
            target = view.text_path(item)
            if not template or target is None:
                continue
            digest = text_digest(template)
            stamp = read_template_stamp(target)
            try:
                disk = target.read_bytes().decode("utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            normalized = disk.replace("\r\n", "\n")
            applied = view.read_applied(item)
            if applied is None:
                applied = template
            source = str(view.source)
            if normalized != applied:
                reviews.append(
                    FileContentReview(
                        source,
                        item,
                        entry.template_root,
                        applied,
                        normalized,
                        DialogMessage.SETUP_FILE_LABEL_SAVED,
                        DialogMessage.SETUP_FILE_LABEL_FILE,
                    )
                )
                continue
            if normalized == template or stamp == digest:
                view.stamp_template(item, digest)
                continue
            if text_digest(normalized) == stamp:
                updates.append(_FileUpdate(source, item, entry.template_root, template))
            else:
                reviews.append(_FileTemplateReview(source, item, entry.template_root))
        return tuple(updates), tuple(reviews)

    async def _migrate_database(self) -> None:
        """补做迁移、核库结构版本并把旧库会话行搬进 AI 会话库"""
        conn = await get_connection(DB_FILE)
        register_lifecycle(close_all, "SQLite 库连接", "hook_async")
        await run_migrations(conn, DB_FILE, DB_BACKUP_DIR)
        if not await check_schema_compatible(conn):
            raise RuntimeError(
                f"库结构版本高于本程序支持的 {SUPPORTED_SCHEMA}，请升级程序或从备份恢复"
            )
        try:
            await carry_sessions(conn, AI_SESSION_DB)
        except Exception as e:
            self.logger.error(f"AI 会话库搬运失败，下次启动重试: {e}")
