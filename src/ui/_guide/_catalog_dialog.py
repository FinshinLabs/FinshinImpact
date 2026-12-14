"""带在线目录的组件面板

- 等待目录时只显示计时，离线仍列本地行
- 刷新保留搜索条件与滚动位置
"""

import time
from collections.abc import Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from services.catalog import Catalog
from skin.messages import PlatformMessage
from skin.qss import build_bootstrap_qss
from skin.theme import GLOBAL

from .._lifecycle import Ticker
from .._primitives import BaseDialog, SearchList
from ._catalog_task import CatalogTask
from ._platform_text import elapsed_seconds
from ._tasks import retain_until_finished


class CatalogDialog(BaseDialog):
    """带在线目录的组件面板"""

    def __init__(
        self,
        parent: QWidget | None,
        title: str,
        scopes: Sequence[str],
        *,
        placeholder: str,
        local_scope: str = "",
        empty_local: str = PlatformMessage.EMPTY_LOCAL,
        search_empty: str = PlatformMessage.SEARCH_EMPTY,
    ) -> None:
        super().__init__(parent, title)
        self.setStyleSheet(build_bootstrap_qss())
        self.catalog: Catalog | None = None
        self.body = QVBoxLayout(self)
        self._note = QLabel()
        self._note.setTextFormat(Qt.TextFormat.PlainText)
        self._note.setWordWrap(True)
        self.body.addWidget(self._note)
        self.search = SearchList(
            scopes,
            placeholder=placeholder,
            local_scope=local_scope,
            empty_local=empty_local,
            search_empty=search_empty,
        )
        self.body.addWidget(self.search, 1)
        self.search.hide()
        self._start = time.monotonic()
        self._advance()
        self._ticker = Ticker(self, GLOBAL.tick_ms, self._advance)
        self._ticker.start()
        self._task = CatalogTask()
        self._task.reported.connect(self._on_reported)
        self.finished.connect(self._stop, Qt.ConnectionType.SingleShotConnection)
        retain_until_finished(self._task)
        self._task.start()

    def _advance(self) -> None:
        """更新等待秒数"""
        self._note.setText(
            PlatformMessage.WAIT_CATALOG.format(seconds=elapsed_seconds(self._start))
        )

    def _stop(self) -> None:
        """关窗时停计时、断开结果回填"""
        self._ticker.stop()
        self._task.reported.disconnect(self._on_reported)

    def _on_reported(self, catalog: Catalog | None, note: str) -> None:
        """接收一次目录结果"""
        if not self.isVisible():
            return
        self._ticker.stop()
        self.catalog = catalog
        if catalog and catalog.rejects:
            note = "\n".join((PlatformMessage.REJECTS_HEAD, *catalog.rejects))
        self._note.setText(note)
        self._note.setVisible(bool(note))
        self.search.show()
        self.refresh_rows()

    def refresh_rows(self) -> None:
        """按最新安装情况重排列表"""
        bar = self.search.rows.verticalScrollBar()
        position = bar.value()
        self.populate()
        self.search.refresh()
        self.search.rows.doItemsLayout()
        bar.setValue(position)

    def populate(self) -> None:
        """填入组件行与可用动作"""
        raise NotImplementedError
