"""AI 配置与来源声明"""

from enum import StrEnum
from pathlib import Path
from typing import TypeVar

from finshin_sdk import OWNER_PLACEHOLDER, inject_owner
from finshin_sdk.contracts import (
    ConnectionPlan,
    FieldCondition,
    FieldSpec,
    PlanVerdict,
    ProbeChannel,
    ProbeContext,
    ProbeResult,
    ProbeRow,
    ProbeSpec,
    SectionSpec,
    SourceConfig,
    SourceDeclaration,
)
from finshin_sdk.domain.config import ConfigRef
from finshin_sdk.domain.ids import SourceCode

T = TypeVar("T")

# 来源身份与计时口径
SOURCE = SourceCode("plugin.ai")

_HOUR_SECONDS = 60 * 60
_DAY_SECONDS = 24 * _HOUR_SECONDS
_K_TOKENS = 1024
_CUSTOM = "custom"


class PluginSections(StrEnum):
    """本插件自己认的段名"""

    API = "api"
    CHAT = "chat"
    DATA = "data"


class PluginKeys(StrEnum):
    """本插件自己认的键名"""

    URL = "url"
    KEY = "key"
    MODEL = "model"
    CONTEXT = "context"
    CONTEXT_CUSTOM = "context_custom"
    TRIGGERS = "triggers"
    LOST_LINES = "lost_lines"
    RECORD_KEEP = "record_keep"
    CHECK_INTERVAL = "check_interval"
    PERSONA = "persona"


# 本插件配置项身份
URL_ITEM = ConfigRef(PluginSections.API, PluginKeys.URL)
KEY_ITEM = ConfigRef(PluginSections.API, PluginKeys.KEY)
MODEL_ITEM = ConfigRef(PluginSections.API, PluginKeys.MODEL)
_CONTEXT_ITEM = ConfigRef(PluginSections.API, PluginKeys.CONTEXT)
_CONTEXT_CUSTOM_ITEM = ConfigRef(PluginSections.API, PluginKeys.CONTEXT_CUSTOM)
_TRIGGERS_ITEM = ConfigRef(PluginSections.CHAT, PluginKeys.TRIGGERS)
_LOST_LINES_ITEM = ConfigRef(PluginSections.CHAT, PluginKeys.LOST_LINES)
PERSONA_ITEM = ConfigRef(PluginSections.CHAT, PluginKeys.PERSONA)
RECORD_KEEP_ITEM = ConfigRef(PluginSections.DATA, PluginKeys.RECORD_KEEP)
CHECK_INTERVAL_ITEM = ConfigRef(PluginSections.DATA, PluginKeys.CHECK_INTERVAL)

_API_SECTION = SectionSpec(
    section=PluginSections.API,
    title="接口",
    fields=(
        FieldSpec(
            section=PluginSections.API,
            key=PluginKeys.URL,
            value_type=str,
            default="",
            label="接口地址（OpenAI 兼容）",
            desc="接口方给的根地址，通常以 /v1 结尾",
            required=True,
        ),
        FieldSpec(
            section=PluginSections.API,
            key=PluginKeys.KEY,
            value_type=str,
            default="",
            label="API Key",
            desc="接口方给的密钥",
            required=True,
        ),
        FieldSpec(
            section=PluginSections.API,
            key=PluginKeys.MODEL,
            value_type=str,
            default="",
            label="模型名",
            desc="接口方要求的模型标识",
            required=True,
        ),
        FieldSpec(
            section=PluginSections.API,
            key=PluginKeys.CONTEXT,
            value_type=str,
            default="16",
            label="上下文上限（K）",
            desc="超过上限从最旧一组问答开始丢，1K=1024",
            options=("8", "16", "32", "64", _CUSTOM),
            option_labels=("8K", "16K", "32K", "64K", "自定义"),
        ),
        FieldSpec(
            section=PluginSections.API,
            key=PluginKeys.CONTEXT_CUSTOM,
            value_type=float,
            default=16.0,
            label="自定义上限（K）",
            desc="取值范围 1~64",
            bounds=(1.0, 64.0),
            visible_when=(FieldCondition(PluginKeys.CONTEXT, (_CUSTOM,)),),
        ),
    ),
)

_CHAT_SECTION = SectionSpec(
    section=PluginSections.CHAT,
    title="对话",
    fields=(
        FieldSpec(
            section=PluginSections.CHAT,
            key=PluginKeys.TRIGGERS,
            value_type=list,
            default=[],
            label="触发词",
            desc="用户消息包含关键词触发 AI 回复，不区分大小写",
            required=True,
        ),
        FieldSpec(
            section=PluginSections.CHAT,
            key=PluginKeys.LOST_LINES,
            value_type=list,
            default=[],
            label="停机交代话术",
            desc="重启时对遗失对话补一句说明，随机取一条，留空交给 AI 现写",
        ),
        FieldSpec(
            section=PluginSections.CHAT,
            key=PluginKeys.PERSONA,
            value_type=str,
            default="",
            label="人设正文",
            desc=f"正文里的 {OWNER_PLACEHOLDER} 是主人 id 占位符，运行时自动填入，请勿改动\n"
            "正文变化会清空对话历史",
            template="persona.md",
        ),
    ),
)

_DATA_SECTION = SectionSpec(
    section=PluginSections.DATA,
    title="记录与运维",
    fields=(
        FieldSpec(
            section=PluginSections.DATA,
            key=PluginKeys.RECORD_KEEP,
            value_type=float,
            default=30.0,
            label="记录保留（天）",
            desc="取值范围 1~3650，闲置超过这个天数的对话记录与群上下文一并删除",
            bounds=(1.0, 3650.0),
        ),
        FieldSpec(
            section=PluginSections.DATA,
            key=PluginKeys.CHECK_INTERVAL,
            value_type=float,
            default=0.5,
            label="过期检测间隔（小时）",
            desc="取值范围 0.1~720，每隔多久检查一次过期记录并清理",
            bounds=(0.1, 720.0),
        ),
    ),
)


def _probe_plan(context: ProbeContext) -> ConnectionPlan:
    """按给定值造一份接口检测计划"""
    from ._probe import build_probe

    return build_probe(context.data)


async def _local_probe() -> ProbeResult:
    """本地项只确认计划已进入检查轮"""
    return ProbeResult(accepted=True)


def _local_plan(context: ProbeContext) -> ConnectionPlan:
    """造一份数据与运维本地检查计划"""
    data = context.data.get(PluginSections.DATA) or {}
    keep = data.get(PluginKeys.RECORD_KEEP)
    interval = data.get(PluginKeys.CHECK_INTERVAL)
    return ConnectionPlan(
        rows=(ProbeRow(row_id="ai_local", title="AI 本地配置"),),
        channels=(
            ProbeChannel(
                row_id="ai_local",
                label="AI 本地配置",
                budget=0.0,
                run=_local_probe,
            ),
        ),
        reuse_key=(keep, interval),
        finish=lambda outcome: PlanVerdict(notice="AI 本地配置可用"),
    )


CONFIG_SOURCE = SourceDeclaration(
    title="AI 设置",
    sections=(_API_SECTION, _CHAT_SECTION, _DATA_SECTION),
    probes=(
        ProbeSpec(
            run=_probe_plan,
            covers=(URL_ITEM, KEY_ITEM, MODEL_ITEM),
        ),
        ProbeSpec(
            run=_local_plan,
            covers=(RECORD_KEEP_ITEM, CHECK_INTERVAL_ITEM),
        ),
    ),
)


class AIConfig:
    """一只插件实例的配置出口"""

    temperature = 0.7
    request_path = "/chat/completions"

    def __init__(self, view: SourceConfig) -> None:
        self._prompt_version: str | None = None
        self.bind(view)

    def bind(self, view: SourceConfig) -> None:
        """重绑当前配置视图"""
        self._view = view

    def _read(self, item: ConfigRef, expected: type[T]) -> T:
        return self._view.get(item, expected)

    @property
    def base_url(self) -> str:
        """接口地址"""
        return self._read(URL_ITEM, str)

    @property
    def api_key(self) -> str:
        """接口凭证"""
        return self._read(KEY_ITEM, str)

    @property
    def model_name(self) -> str:
        """模型名"""
        return self._read(MODEL_ITEM, str)

    @property
    def context_tokens(self) -> int:
        """上下文上限，按 token 计"""
        mode = self._read(_CONTEXT_ITEM, str)
        k = self._read(_CONTEXT_CUSTOM_ITEM, float) if mode == _CUSTOM else float(mode)
        return int(k * _K_TOKENS)

    @property
    def group_triggers(self) -> tuple[str, ...]:
        """群聊触发词"""
        return tuple(self._read(_TRIGGERS_ITEM, list))

    @property
    def lost_lines(self) -> tuple[str, ...]:
        """停机补说欠答时随机取的话术行"""
        lines = self._read(_LOST_LINES_ITEM, list)
        return tuple(line for line in lines if line.strip())

    @property
    def keep_seconds(self) -> float:
        """记录保留秒数"""
        return self._read(RECORD_KEEP_ITEM, float) * _DAY_SECONDS

    @property
    def waiting_time(self) -> float:
        """到期检查间隔秒数"""
        return self._read(CHECK_INTERVAL_ITEM, float) * _HOUR_SECONDS

    @property
    def persona(self) -> str:
        """人设正文，优先上次生效，缺失或读不懂才回内置模板"""
        applied = self._view.read_applied(PERSONA_ITEM)
        if applied is not None:
            return applied
        return self._view.template_text(PERSONA_ITEM)

    def prompt_changed(self) -> bool:
        """当前发模型正文是否已不同于上次清理时记下的那份"""
        if self._prompt_version is None:
            return True
        return self.prompt != self._prompt_version

    def mark_prompt_applied(self) -> None:
        """清理后记下当前发模型正文"""
        self._prompt_version = self.prompt

    @property
    def owner_id(self) -> str:
        """当前实例主人 id"""
        return self._view.owner_id

    @property
    def record_dir(self) -> Path:
        """本插件的落盘记录目录"""
        return self._view.data_dir / "records"

    @property
    def cache_file(self) -> Path:
        """本插件的拒收缓存文件"""
        return self._view.data_dir / "cache" / "ai_no_reasoning.json"

    @property
    def session_db(self) -> Path:
        """本插件的会话库文件"""
        return self._view.data_dir / "db" / "sessions.db"

    @property
    def prompt(self) -> str:
        """填入主人身份后的发模型正文"""
        return inject_owner(self.persona, str(self.owner_id))
