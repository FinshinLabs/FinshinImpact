"""引导面板的版本窗接线

- 目录定版本与次序，发布标签只用来对齐正文
- 接口包只读，组件安装交回面板重读本机状态
"""

from collections.abc import Callable, Sequence

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget

from services.env_setup.platform_rows import ComponentRow
from services.env_setup.platform_state import (
    VersionEntry,
    VersionState,
    version_entries,
)
from services.release_feed import ReleaseNote, version_of_tag
from skin.messages import PlatformMessage

from .._primitives import PaneEntry, VersionsDialog
from ._platform_flow import install_flow
from ._platform_text import version_cells, version_state_text
from ._tasks import retain_until_finished
from ._versions_task import VersionsTask


def _label(entry: VersionEntry, read_only: bool) -> str:
    """接口包只标当前版，不暗示可从本地或联网安装"""
    if read_only and entry.state != VersionState.CURRENT:
        return entry.release.version
    return f"{entry.release.version}  {version_state_text(entry)}"


def open_versions(
    parent: QWidget,
    row: ComponentRow,
    rows: Sequence[ComponentRow],
    on_done: Callable[[], None],
) -> None:
    """打开一只组件的版本窗，装卸流程结束后通知面板刷新"""
    if row.release is None:
        return
    entries: tuple[VersionEntry, ...] = ()
    read_only = not row.platform
    closed = False

    def installed() -> None:
        dialog.accept()
        on_done()

    def install(index: int) -> None:
        install_flow(installed, [entries[index].release])

    def reported(notes: tuple[ReleaseNote, ...] | None, reason: str) -> None:
        nonlocal entries

        # 断开信号前已排进事件队列的结果仍可能送达
        if closed:
            return
        if notes is None:
            dialog.show_failure(reason)
            return
        bodies = {version_of_tag(note.tag): note.body for note in notes}
        entries = version_entries(rows, row)
        panes = tuple(
            PaneEntry(
                _label(entry, read_only),
                bodies.get(entry.release.version) or PlatformMessage.MISSING_NOTES,
                dimmed=bool(entry.blocked),
            )
            for entry in entries
        )
        dialog.show_entries(
            panes,
            actions=tuple((entry.release.version, entry.blocked) for entry in entries),
        )

    dialog = VersionsDialog(
        parent,
        PlatformMessage.VERSIONS_TITLE,
        summary="　".join(version_cells(rows, row)[0]),
        waiting=PlatformMessage.WAIT_VERSIONS,
        on_install=None if read_only else install,
    )
    task = VersionsTask(row.release.url)
    task.reported.connect(reported, Qt.ConnectionType.QueuedConnection)

    # 启动前就接好结束信号，避免关窗与线程结束同时发生时漏掉回收
    retain_until_finished(task)
    task.start()
    try:
        dialog.exec()
    finally:
        closed = True
        task.reported.disconnect(reported)
        dialog.deleteLater()
