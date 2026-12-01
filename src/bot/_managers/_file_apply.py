"""文件型配置提交

- 文件正文落盘，正文变化才盖待办戳并派发订阅
- 启动复核期间记账生效，攒到最后汇总一条提示
"""

from pathlib import Path
from typing import TYPE_CHECKING

from finshin_sdk.domain.config import ConfigRef
from skin.messages import CheckMessage, DialogMessage
from ui import gui_bridge
from utils.config_state import config_view

if TYPE_CHECKING:
    from ._pending_flow import PendingStampFlow


class FileApplier:
    """文件型提交器"""

    def __init__(self, flow: "PendingStampFlow") -> None:
        self._flow = flow
        self._startup_applied: list[str] = []

    async def commit_file_config(
        self,
        text: str,
        label: str,
        source: str,
        item: ConfigRef,
        root: Path | None,
        *,
        dispatch: bool = True,
        notify: bool = True,
        summarize: bool = False,
    ) -> None:
        """文件正文落盘，正文变化才派发订阅

        - summarize 为真时记账待汇总，不逐条弹生效提示
        """
        view = config_view(source, root)
        changed = view.read_applied(item) != text
        if not view.write_text(item, text):
            gui_bridge.request_notice.emit(
                DialogMessage.SETUP_FILE_CREATE_FAIL.format(
                    label=view.field_label(item)
                ),
                False,
            )
            return
        if text == view.template_text(item):
            view.stamp_template(item)
        if changed:
            pending, previous = self._flow.combine("dispatch", (item,))
            self._flow.stamp(pending)
            if dispatch and not await self._flow.replay_now(pending, previous, (item,)):
                gui_bridge.request_notice.emit(CheckMessage.CONFIG_APPLY_FAILED, False)
                return
        if summarize:
            self._startup_applied.append(f"{view.field_label(item)}：{label}")
        if notify:
            tip = DialogMessage.FILE_APPLIED.format(label=label)
            gui_bridge.request_file_applied.emit(tip)

    async def acknowledge_file_template(
        self, source: str, item: ConfigRef, root: Path | None
    ) -> None:
        """保留原文件时记下已看过的模板"""
        config_view(source, root).stamp_template(item)

    def take_startup_applied(self) -> str | None:
        """取走启动复核期间的生效记账，转成一条汇总

        - 没有记过账回 None
        """
        if not self._startup_applied:
            return None
        lines = "\n".join(self._startup_applied)
        self._startup_applied.clear()
        return DialogMessage.FILES_APPLIED.format(lines=lines)
