"""初始化管理器

- 文件检查、文件型配置模板对账与库结构迁移
"""

from collections.abc import Callable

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
from ui import gui_bridge
from utils.config.files import stamp_path
from utils.config.sources import SourceEntry, source_identity
from utils.config_state import SourceConfigView, config_manager, config_view
from utils.init_files import init_project_files
from utils.lifecycle import register_lifecycle
from utils.paths import DB_BACKUP_DIR, DB_FILE

from ._base import BaseManager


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
        """列出本轮声明里的文件型配置项"""
        items: list[tuple[SourceEntry, SourceConfigView, ConfigRef]] = []
        for entry in self._sources():
            source = source_identity(entry.kind, entry.code)
            view = config_view(source, entry.template_root)
            for tab in config_manager.schema:
                if tab.source != source:
                    continue
                for field in tab.fields:
                    if field.template:
                        items.append((entry, view, ConfigRef(tab.section, field.key)))
        return tuple(items)

    def sync_persona(self) -> tuple[tuple[str, ConfigRef, str], ...]:
        """按模板戳决定自动更新、提示或保持不变"""
        updates: list[tuple[str, ConfigRef, str]] = []
        for entry, view, item in self._file_views():
            template = view.template_text(item)
            target = view.text_path(item)
            if not template or target is None:
                continue
            digest = text_digest(template)
            try:
                stamp = stamp_path(target).read_text(encoding="utf-8").strip()
            except OSError:
                stamp = ""
            try:
                disk = target.read_bytes().decode("utf-8")
                normalized = disk.replace("\r\n", "\n")
                disk_digest = text_digest(normalized)
            except (OSError, UnicodeDecodeError):
                continue
            if normalized == template or stamp == digest:
                view.stamp_template(item, digest)
                continue
            if disk_digest == stamp:
                updates.append((str(view.source), item, template))
                continue
            source = str(view.source)
            gui_bridge.request_persona_update.emit(source, item, entry.template_root)
            return ()
        return tuple(updates)

    def detect_external_persona(self) -> None:
        """外部正文与生效存档不同即开拍板窗"""
        for entry, view, item in self._file_views():
            disk = view.read_text(item)
            if not disk:
                continue
            applied = view.read_applied(item) or view.template_text(item)
            if disk == applied:
                continue
            gui_bridge.request_persona_resolve.emit(
                applied,
                disk,
                DialogMessage.SETUP_PERSONA_LABEL_SAVED,
                DialogMessage.SETUP_PERSONA_LABEL_FILE,
                str(view.source),
                item,
                entry.template_root,
            )

    async def _migrate_database(self) -> None:
        """补做迁移并拒绝读不懂的库结构"""
        conn = await get_connection(DB_FILE)
        register_lifecycle(close_all, "SQLite 库连接", "hook_async")
        await run_migrations(conn, DB_FILE, DB_BACKUP_DIR)
        if not await check_schema_compatible(conn):
            raise RuntimeError(
                f"库结构版本高于本程序支持的 {SUPPORTED_SCHEMA}，请升级程序或从备份恢复"
            )
