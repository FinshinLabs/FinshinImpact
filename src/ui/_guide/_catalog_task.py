"""平台组件面板的在线目录取数线程

- 取到交出目录，取不到交出一行给人看的原因
- 失败原文进运行日志，屏上只留异常族给的那句原因
"""

from PySide6.QtCore import Signal

from finshin_sdk.exceptions import NetworkError
from services.adapter_catalog import Catalog, load_catalog
from services.env_setup.subprocess_ops import log_ops
from skin.messages import PlatformMessage

from ._tasks import FetchTask


class CatalogTask(FetchTask):
    """在线目录后台取数线程"""

    reported = Signal(Catalog, str)

    async def _fetch(self) -> Catalog:
        """读取在线目录"""
        return await load_catalog()

    def _report_success(self, value: Catalog) -> None:
        """交出在线目录"""
        self.reported.emit(value, "")

    def _report_failure(self, reason: str) -> None:
        """交出失败原因"""
        self.reported.emit(None, PlatformMessage.FETCH_FAILED.format(reason=reason))

    def _expected_error(self) -> type[Exception]:
        """交出预期的目录读取异常类型"""
        return NetworkError

    def _log_unexpected(self, error: Exception) -> None:
        """记录非预期目录读取异常"""
        log_ops([f"[task:catalog] {type(error).__name__}: {error}"])
