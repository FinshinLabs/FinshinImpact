"""引导窗取数线程

- 统一异步取数与失败记录
- 关窗后由模块级集合持有，随窗销毁会被 Qt 当场终止
"""

import asyncio
from traceback import format_exception
from typing import Any

from PySide6.QtCore import QThread

from exceptions import describe_error
from services.env_setup.subprocess_ops import log_ops

# 关窗时仍在跑的取数线程，跑完自摘
# 线程跟着窗一起销毁会让 Qt 当场终止进程
_RUNNING: set[QThread] = set()


class FetchTask(QThread):
    """后台取数线程

    - 信号由子类按载荷类型声明，基类只统一执行、记录与兜底
    - 业务异常记原文回一句原因，其余异常只记类名与消息
    """

    async def _fetch(self) -> Any:
        """读取数据"""
        raise NotImplementedError

    def _report_success(self, value: Any) -> None:
        """交出取数结果"""
        raise NotImplementedError

    def _report_failure(self, reason: str) -> None:
        """交出失败原因"""
        raise NotImplementedError

    def _expected_error(self) -> type[Exception]:
        """交出业务异常类型"""
        raise NotImplementedError

    def _failure_reason(self, error: Exception) -> str:
        """格式化业务异常"""
        return describe_error(error)

    def _log_unexpected(self, error: Exception) -> None:
        """记录非业务异常"""
        raise NotImplementedError

    def run(self) -> None:
        """执行一次后台取数"""
        try:
            self._report_success(asyncio.run(self._fetch()))
        except self._expected_error() as error:
            log_ops(format_exception(error))
            self._report_failure(self._failure_reason(error))
        except Exception as error:
            self._log_unexpected(error)
            self._report_failure(type(error).__name__)


def retain_until_finished(task: QThread) -> None:
    """持有线程直到执行结束"""
    _RUNNING.add(task)
    task.finished.connect(lambda: _RUNNING.discard(task))
