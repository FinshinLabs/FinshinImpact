"""分组搜索列表

- 状态和搜索列分别筛选，空组随行隐藏
- 每项高度跟随行控件，名称与说明超宽时滚动
"""

from collections.abc import Sequence

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidgetItem,
    QVBoxLayout,
    QWidget,
)

from skin.messages import PlatformMessage
from skin.theme import PANEL

from ._factory import fill_combo, make_combo
from ._list import ThemedList
from ._marquee import MarqueeLabel


class SearchRow(QFrame):
    """组件名称与操作行"""

    def __init__(
        self, name: str, *, leading: QWidget | None = None, summary: str = ""
    ) -> None:
        super().__init__()
        self.lines = QVBoxLayout(self)
        self.lines.setContentsMargins(0, 0, 0, 0)
        self.head = QHBoxLayout()
        self.head.setSpacing(PANEL.col_gap)
        self.lines.addLayout(self.head)
        if leading is not None:
            self.head.addWidget(leading)
        title = MarqueeLabel(name)
        self.head.addWidget(title, 1)
        if summary:
            self.head.addWidget(MarqueeLabel(summary), 1)

    def add_cells(self, cells: Sequence[str]) -> None:
        """并排显示等宽读数"""
        line = QHBoxLayout()
        line.setSpacing(PANEL.col_gap)
        for cell in cells:
            line.addWidget(MarqueeLabel(cell), 1)
        self.lines.addLayout(line)

    def add_line(self, text: str) -> None:
        """添加非空读数"""
        if text:
            self.lines.addWidget(MarqueeLabel(text))


class SearchList(QWidget):
    """按安装状态分组的搜索列表"""

    def __init__(
        self,
        scopes: Sequence[str],
        *,
        placeholder: str,
        empty_local: str = PlatformMessage.EMPTY_LOCAL,
        search_empty: str = PlatformMessage.SEARCH_EMPTY,
        local_scope: str = "",
    ) -> None:
        super().__init__()
        self.rows = ThemedList()
        self._scopes = scopes
        self._local_scope = local_scope
        self._empty_local = empty_local
        self._search_empty = search_empty
        self._groups: dict[str, QListWidgetItem] = {}
        self._items: list[tuple[QListWidgetItem, str, dict[str, str]]] = []
        self._edit = QLineEdit()
        self._edit.setPlaceholderText(placeholder)
        self._edit.setClearButtonEnabled(True)
        self._status = make_combo(
            [
                (name, name)
                for name in (
                    PlatformMessage.HEAD_LOCAL,
                    PlatformMessage.HEAD_ONLINE,
                    PlatformMessage.ALL,
                )
            ]
        )
        self._scope = make_combo([])
        self._tip = QLabel()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        bar = QHBoxLayout()
        bar.addWidget(self._status)
        bar.addWidget(self._edit, 1)
        bar.addWidget(self._scope)
        layout.addLayout(bar)
        layout.addWidget(self.rows, 1)
        layout.addWidget(self._tip)
        self._status.currentIndexChanged.connect(self._switch)
        self._edit.textChanged.connect(self.refresh)
        self._scope.currentIndexChanged.connect(self.refresh)
        self._switch()

    def _switch(self) -> None:
        """只给本地行提供有声明的搜索列"""
        current = self._scope.currentText()
        choices = [PlatformMessage.ALL, *self._scopes]
        if (
            self._local_scope
            and self._status.currentText() != PlatformMessage.HEAD_ONLINE
        ):
            choices.append(self._local_scope)
        self._scope.blockSignals(True)
        fill_combo(self._scope, [(name, name) for name in choices])
        if current in choices:
            self._scope.setCurrentText(current)
        self._scope.blockSignals(False)
        self.refresh()

    def clear(self) -> None:
        """清空列表并保留搜索条件"""
        self._items.clear()
        self._groups.clear()
        self.rows.clear()

    def add_row(
        self, widget: SearchRow, fields: dict[str, str], *, installed: bool
    ) -> QListWidgetItem:
        """在对应组末尾插入一行"""
        group = PlatformMessage.HEAD_LOCAL if installed else PlatformMessage.HEAD_ONLINE
        if group not in self._groups:
            header = QListWidgetItem(group)
            header.setFlags(Qt.ItemFlag.NoItemFlags)
            font = header.font()
            font.setBold(True)
            header.setFont(font)
            self.rows.insertItem(0 if installed else self.rows.count(), header)
            self._groups[group] = header
        following = self._groups.get(PlatformMessage.HEAD_ONLINE)
        position = (
            self.rows.row(following)
            if installed and following is not None
            else self.rows.count()
        )
        item = QListWidgetItem()
        self.rows.insertItem(position, item)
        self.rows.setItemWidget(item, widget)
        widget.ensurePolished()

        # 列表样式在行控件外另占上下内边距与一像素分隔线
        item.setSizeHint(QSize(0, widget.sizeHint().height() + 2 * PANEL.row_pad_v + 1))
        self._items.append((item, group, fields))
        return item

    def refresh(self) -> None:
        """按当前两档与输入串同步显隐"""
        query = self._edit.text().strip().lower()
        scope = self._scope.currentText()
        status = self._status.currentText()
        hits: set[str] = set()
        focus = QApplication.focusWidget()
        for item, group, fields in self._items:
            values = (
                fields.values()
                if scope == PlatformMessage.ALL
                else (fields.get(scope, ""),)
            )
            keep = status in (PlatformMessage.ALL, group) and (
                not query or any(query in value.lower() for value in values)
            )
            widget = self.rows.itemWidget(item)
            if keep:
                hits.add(group)
            if widget is not None:
                if not keep and focus is not None and widget.isAncestorOf(focus):
                    self._edit.setFocus()
                widget.setHidden(not keep)
            item.setHidden(not keep)
        for group, header in self._groups.items():
            header.setHidden(group not in hits)
        self._tip.setText(
            self._empty_local
            if not query
            and status == PlatformMessage.HEAD_LOCAL
            and PlatformMessage.HEAD_ONLINE in self._groups
            else self._search_empty
        )
        self._tip.setVisible(not hits)
