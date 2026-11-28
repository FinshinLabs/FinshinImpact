"""来源检测协调

- 按来源交出的检测件在后台逐条跑，进度复用检查窗
- 通过记录带全部计划输入指纹与实际代理，结论只落本来源
"""

import asyncio
from collections.abc import Callable
from typing import TYPE_CHECKING

from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import QDialog, QWidget

from finshin_sdk.contracts import ConnectionPlan, PlanVerdict, ProbeOutcome
from skin.messages import CheckMessage
from utils.check import failure_note, log_verdict, run_probe_round
from utils.config import ProbeRecord
from utils.config.models import FieldErrors
from utils.logger import get_logger
from utils.network import FrameKey, advice_frame, opening_rows

from ..._dialogs import Round, current_check_window, open_check_window
from ._threads import abandon

if TYPE_CHECKING:
    from ._settings import SettingsController

_logger = get_logger("GUI.Probe")


def _opening_rows(plans: tuple[ConnectionPlan, ...]) -> list[dict]:
    """合并计划首帧，整轮只留一条结论行"""
    rows = [row for plan in plans for row in opening_rows(plan)[:-1]]
    rows.append(opening_rows(plans[-1])[-1])
    return rows


class _ProbeWorker(QThread):
    """来源检测线程"""

    row_update = Signal(dict)
    done = Signal(object)

    def __init__(
        self,
        plans: tuple[ConnectionPlan, ...],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._plans = plans
        self._rows = [opening_rows(plan) for plan in plans]

    def run(self) -> None:
        """逐条跑完来源声明的计划"""
        outcomes: list[ProbeOutcome] = []
        try:
            for index, plan in enumerate(self._plans):
                outcome = asyncio.run(
                    run_probe_round(
                        plan.channels,
                        self.row_update.emit,
                        lambda index=index: self.row_update.emit(
                            {
                                FrameKey.ROWS: self._rows[index],
                                FrameKey.HEAD: CheckMessage.RETRY_HEAD,
                            }
                        ),
                        self.isInterruptionRequested,
                    )
                )
                outcomes.append(outcome)
                if self.isInterruptionRequested():
                    return
        except Exception:
            _logger.debug("来源检测线程异常", exc_info=True)
            self.row_update.emit(advice_frame(False, CheckMessage.SELF_CRASH))
            self.done.emit(None)
            return
        self.done.emit(tuple(outcomes))


class SourceProbeCoordinator:
    """来源检测协调器"""

    def __init__(self, host: "SettingsController") -> None:
        self._host = host
        self._workers: set[_ProbeWorker] = set()
        self._token = 0
        self._source = ""
        self._plans: tuple[ConnectionPlan, ...] = ()
        self._done: Callable[[ProbeRecord | None, FieldErrors], None] | None = None
        self._cancelled: Callable[[], None] | None = None
        self.verified: dict[str, ProbeRecord] = {}

    def start(
        self,
        source: str,
        plans: tuple[ConnectionPlan, ...],
        on_done: Callable[[ProbeRecord | None, FieldErrors], None],
        on_cancelled: Callable[[], None],
    ) -> bool:
        """按给定计划起一轮检测，返回是否成功开轮"""
        panel = self._host._panel
        busy = current_check_window()
        if (
            panel is None
            or not plans
            or (busy is not None and busy.is_running)
            or any(worker.isRunning() for worker in self._workers)
        ):
            self._host.logger.info(CheckMessage.BUSY)
            return False

        self._token += 1
        self._source = source
        self._plans = plans
        self._done = on_done
        self._cancelled = on_cancelled
        rows = _opening_rows(plans)
        win = open_check_window(self._host.gui)
        win.begin_round(Round.PROBE, True, rows, self._on_closed)
        panel.set_busy(True)

        worker = _ProbeWorker(plans, parent=win)
        worker.row_update.connect(lambda f, token=self._token: self._on_frame(token, f))
        worker.done.connect(
            lambda outcomes, token=self._token: self._on_done(token, outcomes)
        )
        worker.finished.connect(lambda w=worker: self._workers.discard(w))
        self._workers.add(worker)
        worker.start()
        self._host._verify.follow_panel()
        return True

    def _on_frame(self, token: int, frame: dict) -> None:
        """只喂仍在跑的检测轮"""
        if token != self._token:
            return
        win = current_check_window()
        if win is not None and win.round == Round.PROBE:
            win.apply(frame)

    def _on_done(self, token: int, outcomes: object) -> None:
        """收全部计划结论并交保存流程继续"""
        if token != self._token or not self._plans:
            return
        plans = self._plans
        source = self._source
        done = self._done
        self._plans = ()
        self._done = None
        self._cancelled = None
        panel = self._host._panel
        if panel is None or done is None:
            return
        panel.set_busy(False)
        if not isinstance(outcomes, tuple) or len(outcomes) != len(plans):
            done(None, {})
            return

        verdict = PlanVerdict()
        passed = True
        resolved: str | None = None
        for plan, outcome in zip(plans, outcomes, strict=True):
            current = plan.finish(outcome)
            verdict = PlanVerdict(
                field_errors={**verdict.field_errors, **current.field_errors},
                fatal=verdict.fatal or current.fatal,
                failure_detail=verdict.failure_detail or current.failure_detail,
                notice=verdict.notice or current.notice,
                warning=verdict.warning or current.warning,
            )
            if outcome.accepted is None:
                passed = False
            elif outcome.accepted.effective is not None:
                resolved = outcome.accepted.effective
        win = current_check_window()
        if win is not None and win.round == Round.PROBE:
            if passed:
                win.settle_and_close(True)
            elif win.is_running:
                win.apply(
                    advice_frame(
                        False,
                        failure_note(verdict.failure_detail, verdict.field_errors),
                    )
                )
        panel.apply_source_errors(source, verdict.field_errors)
        log_verdict(self._host.logger, verdict)
        if not passed:
            self._host.logger.error(f"来源 {source} 检测未通过")
        if passed:
            record = ProbeRecord(tuple(plan.reuse_key for plan in plans), resolved)
            self.verified[source] = record
            done(record, verdict.field_errors)
        else:
            self.verified.pop(source, None)
            done(None, verdict.field_errors)

    def reset(self) -> None:
        """撤销本场记录与在途检测"""
        self._token += 1
        self.verified.clear()
        self._plans = ()
        self._source = ""
        cancelled = self._cancelled
        self._done = None
        self._cancelled = None
        if cancelled is not None:
            cancelled()
        abandon(self._workers)
        win = current_check_window()
        if win is not None and win.round == Round.PROBE and win.is_running:
            win.accept()

    def _on_closed(self, result: int) -> None:
        """关闭检测窗即中止检测，不挂失败标记"""
        if result != QDialog.DialogCode.Rejected:
            return
        self._token += 1
        cancelled = self._cancelled
        self._cancelled = None
        self._done = None
        self._plans = ()
        abandon(self._workers)
        panel = self._host._panel
        if panel is not None:
            panel.set_busy(False)
        if cancelled is not None:
            cancelled()
