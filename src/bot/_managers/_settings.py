"""配置管理器

- 配置加载与连通性双重校验
- 字段级错误文案供向导标红
"""

import time
from collections.abc import Callable

from finshin_sdk.contracts import (
    ConnectionPlan,
    FieldErrors,
    PlanContext,
    PlanVerdict,
    ProbeOutcome,
    covers_hit,
)
from finshin_sdk.domain.config import ConfigPath, ConfigRef
from finshin_sdk.domain.ids import SourceCode
from skin.messages import CheckMessage
from ui import gui_bridge
from utils.check import failure_note, local_row, log_verdict, run_probe_round
from utils.config import (
    AppSchema,
    ProbeRecord,
    SourceEntry,
    SourceKind,
    ensure_config,
    ensure_source_files,
    get_schema,
    load_config,
    source_identity,
    source_values,
    validate_types,
)
from utils.config_state import config_manager
from utils.network import (
    FrameKey,
    advice_frame,
    detect_system_proxy,
    link_report,
    opening_rows,
)

from ._base import BaseManager
from ._config_sources import config_sources


def _label_of(schema: AppSchema, item: ConfigPath) -> str:
    """按配置项身份取界面标题"""
    for tab in schema:
        for fld in tab.fields:
            if tab.path_of(fld) == item:
                return fld.label
    return item.dotted


class SettingsManager(BaseManager):
    """配置加载与验证管理器"""

    LOGGER_NAME = "Settings"

    def __init__(self, get_token: Callable[[], str]) -> None:
        super().__init__()
        self._get_token = get_token
        self.sources: tuple[SourceEntry, ...] = ()
        self.last_errors: FieldErrors = {}
        self.resolved_proxy: str | None = None
        self.link_verified = False
        self.last_failure_detail = ""
        self.last_fatal = False
        self._net_key: object = None
        self.last_probe: ProbeRecord | None = None

    async def _execute(self) -> None:
        """加载配置进内存"""
        self.sources = config_sources()
        ensure_config(self.sources)
        config_manager.load(load_config())
        ensure_source_files(self.sources)

    def _entry(self, source: str) -> SourceEntry:
        """取本场装配里的来源"""
        return next(
            entry
            for entry in self.sources
            if source_identity(entry.kind, entry.code) == source
        )

    def _plans(
        self, entry: SourceEntry, changed: frozenset[ConfigRef] | None = None
    ) -> tuple[ConnectionPlan, ...]:
        """造探测计划，给了改动项只造命中的"""
        source = source_identity(entry.kind, entry.code)
        plan_specs = entry.plan_specs
        if changed is not None:
            plan_specs = tuple(
                spec for spec in plan_specs if covers_hit(spec.covers, changed)
            )
        tabs = tuple(tab for tab in config_manager.schema if tab.source == source)
        values = source_values(tabs, config_manager.get_all())
        context = PlanContext(
            data=values,
            source=SourceCode(source),
            credential=self._get_token(),
            system_proxy=detect_system_proxy(),
        )
        return tuple(spec.run(context) for spec in plan_specs)

    @staticmethod
    def _record_key(plans: tuple[ConnectionPlan, ...]) -> tuple[object, ...]:
        """一轮全部计划的输入指纹"""
        return tuple(plan.reuse_key for plan in plans)

    async def verify_connectivity(
        self,
        *,
        selected_source: str | None = None,
        probes: dict[str, ProbeRecord] | None = None,
        changed: frozenset[ConfigRef] | None = None,
    ) -> bool:
        """校验并逐来源跑声明中的探测计划

        - 给了改动项只跑命中计划，没命中不联网、不出行
        - 启动只验平台连通，插件来源不联网
        """
        t0 = time.monotonic()
        self.last_failure_detail = ""
        self.last_fatal = False
        self.last_probe = None
        records = probes or {}
        schema = get_schema()
        values = config_manager.get_all()
        type_errors = validate_types(schema, values, source=selected_source)
        entries = (
            self.sources if selected_source is None else (self._entry(selected_source),)
        )
        verdicts: list[PlanVerdict] = []

        for entry in entries:
            adapter = entry.kind is SourceKind.ADAPTER
            if selected_source is None and not adapter:
                continue
            source = source_identity(entry.kind, entry.code)
            plans = self._plans(entry, changed)
            if not plans:
                continue
            record = records.get(source)
            local_frame, _ = local_row(schema, values, source=source)
            passed, probe, verdicts_for_entry = await self._run_entry(
                entry,
                plans,
                record,
                local_frame,
                reuse=selected_source is None,
                # 插件来源复用界面留下的同指纹记录，不符照旧重跑
                reuse_record=selected_source is None or not adapter,
            )
            verdicts.extend(verdicts_for_entry)
            if selected_source is not None:
                self.last_probe = probe
            if not passed:
                break

        for verdict in verdicts:
            self._remember_verdict(verdict)
            log_verdict(self.logger, verdict)
        self.last_errors = {}
        for verdict in verdicts:
            self.last_errors.update(verdict.field_errors)
        self.last_errors.update(type_errors)
        if verdicts:
            self.logger.info(CheckMessage.ROUND_COST.format(cost=time.monotonic() - t0))
        return self._emit_advice(schema)

    async def _run_entry(
        self,
        entry: SourceEntry,
        plans: tuple[ConnectionPlan, ...],
        record: ProbeRecord | None,
        local_frame: dict,
        *,
        reuse: bool,
        reuse_record: bool,
    ) -> tuple[bool, ProbeRecord | None, list[PlanVerdict]]:
        """一个来源逐条跑计划，记录只在全部通过后交出"""
        source = source_identity(entry.kind, entry.code)
        key = self._record_key(plans)
        adapter = entry.kind is SourceKind.ADAPTER
        if reuse_record and record is not None and record.reuse_key == key:
            if adapter:
                self.resolved_proxy = record.resolved_proxy
                self.link_verified = record.resolved_proxy is not None
                self._net_key = key
            self.logger.info(f"来源 {source} 复用本场检测记录")
            return True, record, []
        if (
            adapter
            and reuse
            and key == self._net_key
            and self.link_verified
            and not link_report.snapshot().down
        ):
            self.logger.info(f"来源 {source} 运行参数未变，免测")
            return True, ProbeRecord(key, self.resolved_proxy), []

        verdicts: list[PlanVerdict] = []
        resolved: str | None = None
        passed = True
        for index, plan in enumerate(plans):
            self._net_key = key
            self.link_verified = False
            self._emit_frame(plan, local_frame if index == 0 else None)
            outcome: ProbeOutcome = await run_probe_round(
                plan.channels,
                gui_bridge.verify_progress.emit,
                lambda plan=plan, local=local_frame: self._emit_frame(
                    plan, local, head=CheckMessage.RETRY_HEAD
                ),
            )
            verdict = plan.finish(outcome)
            verdicts.append(verdict)
            if outcome.accepted is None:
                passed = False
                break
            if adapter and outcome.accepted.effective is not None:
                resolved = outcome.accepted.effective
        if adapter:
            self.resolved_proxy = resolved if passed else None
            self.link_verified = passed and resolved is not None
        probe = ProbeRecord(key, resolved) if passed else None
        return passed, probe, verdicts

    def _emit_frame(
        self,
        plan: ConnectionPlan,
        local_frame: dict | None,
        *,
        head: str = "",
    ) -> None:
        """发送首帧进度整表"""
        frame: dict = {FrameKey.ROWS: opening_rows(plan, local_frame)}
        if head:
            frame[FrameKey.HEAD] = head
            self.logger.debug(head)
        gui_bridge.verify_progress.emit(frame)

    def _remember_verdict(self, verdict: PlanVerdict) -> None:
        """记下结论句与致命旗"""
        if not self.last_failure_detail and verdict.failure_detail:
            self.last_failure_detail = verdict.failure_detail
        self.last_fatal = self.last_fatal or verdict.fatal

    def _emit_advice(self, schema: AppSchema) -> bool:
        """发送结论帧"""
        passed = not self.last_errors
        gui_bridge.verify_progress.emit(
            advice_frame(
                passed,
                CheckMessage.ADVICE_OK
                if passed
                else failure_note(self.last_failure_detail, self.last_errors),
            )
        )
        if self.last_errors:
            fields = "、".join(_label_of(schema, k) for k in self.last_errors)
            self.logger.error(CheckMessage.FAIL.format(fields=fields))
        return passed
