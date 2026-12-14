"""平台组件「其他版本」的取数线程

- 取到交出全部正式 release，取不到交出一行给人看的原因
- 失败原文进运行日志，屏上只留异常族给的那句原因
"""

from PySide6.QtCore import Signal

from exceptions import VersionError
from services.env_setup.subprocess_ops import log_ops
from services.release_feed import ReleaseNote, component_notes
from skin.messages import PlatformMessage

from ._tasks import FetchTask


class VersionsTask(FetchTask):
    """一只组件仓的发布正文取数线程"""

    reported = Signal(tuple, str)

    def __init__(self, release_url: str) -> None:
        super().__init__()
        self._url = release_url

    async def _fetch(self) -> tuple[ReleaseNote, ...]:
        """读取正式 release 正文"""
        return await component_notes(self._url)

    def _report_success(self, value: tuple[ReleaseNote, ...]) -> None:
        """交出 release 正文"""
        self.reported.emit(value, "")

    def _report_failure(self, reason: str) -> None:
        """交出失败原因"""
        self.reported.emit(
            None, PlatformMessage.VERSIONS_FETCH_FAILED.format(reason=reason)
        )

    def _expected_error(self) -> type[Exception]:
        """交出预期的 release 读取异常类型"""
        return VersionError

    def _log_unexpected(self, error: Exception) -> None:
        """记录非预期 release 读取异常"""
        log_ops([f"[task:versions] {type(error).__name__}: {error}"])
