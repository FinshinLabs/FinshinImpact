"""文件型配置项启动复核队列

- 一次只开一只复核窗
- 复核窗短暂置顶但不抢前台，到点原地退回
"""

from dataclasses import dataclass
from pathlib import Path

from PySide6.QtWidgets import QWidget

from finshin_sdk.domain.config import ConfigRef
from utils.config_state import config_view

from .._bridge import gui_bridge
from .._dialogs import FileResolveDialog, FileSyncDialog


@dataclass(frozen=True)
class _TemplateReview:
    source: str
    item: ConfigRef
    root: Path | None


@dataclass(frozen=True)
class _ContentReview:
    old: str
    new: str
    old_label: str
    new_label: str
    source: str
    item: ConfigRef
    root: Path | None


class FileReviewQueue:
    """一次只开一只复核窗"""

    def __init__(self, parent: QWidget) -> None:
        self._parent = parent
        self._waiting: list[_TemplateReview | _ContentReview] = []
        self._active: tuple[str, str, str] | None = None

    @staticmethod
    def _key(source: str, item: ConfigRef) -> tuple[str, str, str]:
        return source, item.section, item.key

    @staticmethod
    def _root(root: object) -> Path | None:
        return root if isinstance(root, Path) else None

    def add_template(self, source: str, item: ConfigRef, root: object) -> None:
        """模板复核入队"""
        key = self._key(source, item)
        queued = any(self._key(row.source, row.item) == key for row in self._waiting)
        if self._active == key or queued:
            return
        self._waiting.append(_TemplateReview(source, item, self._root(root)))
        self._next()

    def add_content(
        self,
        old: str,
        new: str,
        old_label: str,
        new_label: str,
        source: str,
        item: ConfigRef,
        root: object,
    ) -> None:
        """正文复核入队，同项只留一份

        - 队里已有同项的模板复核就换成正文复核
        - 同项正在开窗时直接丢弃，不排队
        """
        key = self._key(source, item)
        if self._active == key:
            return
        review = _ContentReview(
            old, new, old_label, new_label, source, item, self._root(root)
        )
        for index, waiting in enumerate(self._waiting):
            if self._key(waiting.source, waiting.item) == key:
                self._waiting[index] = review
                break
        else:
            self._waiting.append(review)
        self._next()

    def _next(self) -> None:
        """队首开窗，关窗后接着取下一项"""
        if self._active is not None or not self._waiting:
            return
        review = self._waiting.pop(0)
        self._active = self._key(review.source, review.item)
        if isinstance(review, _ContentReview):
            FileResolveDialog.resolve(
                review.old,
                review.new,
                review.old_label,
                review.new_label,
                parent=self._parent,
                view=config_view(review.source, review.root),
                item=review.item,
                on_top=True,
                activate=False,
            )
        else:
            FileSyncDialog.notify_update(
                parent=self._parent,
                source=review.source,
                item=review.item,
                root=review.root,
            )
        self._active = None
        if self._waiting:
            self._next()
        else:
            gui_bridge.file_reviews_finished.emit()
