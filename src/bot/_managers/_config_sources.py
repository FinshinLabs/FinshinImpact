"""配置来源清单

- 平台交出的来源与各已启用插件自己交出的来源拼成装配用的来源清单
- 标题跟字段表都由交出者给
- 先绑配置再取声明，绑定失败不拦声明入表，注册阶段会再绑一次
"""

from pathlib import Path

from exceptions import describe_error
from finshin_sdk.contracts import SourceDeclaration
from utils.config import SourceEntry, SourceKind
from utils.logger import get_logger
from utils.paths import PLATFORM
from utils.plugin import (
    bind_plugin_config,
    instance_enabled_manifests,
    plugin_code_dir,
    plugin_instance,
)

from .._adapter_host import parts_for

_logger = get_logger("Config")


def config_sources() -> tuple[SourceEntry, ...]:
    """配置来源清单拼装

    - 平台、已启用插件依次成序
    - 来源顺序即面板大类的行序，段内顺序照交出者给的顺序
    """
    return (_adapter_source(), *_plugin_sources())


def _adapter_source() -> SourceEntry:
    """本平台适配器交出的来源"""
    parts = parts_for(PLATFORM)
    return SourceEntry(
        kind=SourceKind.ADAPTER,
        code=PLATFORM,
        title=parts.source.title,
        sections=parts.source.sections,
        plan_specs=parts.source.plan_specs,
    )


def _enabled_plugin_declarations() -> tuple[
    tuple[str, SourceDeclaration, Path | None], ...
]:
    """已启用插件交出的来源声明

    - 按启用序列排，交出插件名、声明与模板根
    - 先绑配置再取声明，保住取声明时要用配置视图的那类插件
    - 首趟来源表还没建，绑定失败不拦声明入表，注册阶段会再绑一次
    - 声明本身取不到的才跳过
    """
    declarations: list[tuple[str, SourceDeclaration, Path | None]] = []
    for manifest in instance_enabled_manifests():
        try:
            plugin = plugin_instance(manifest)
        except Exception as e:
            _report_failure(manifest.name, e)
            continue
        bind_error: Exception | None = None
        try:
            bind_plugin_config(manifest, plugin)
        except Exception as e:
            bind_error = e
        try:
            declared = plugin.contract().source
        except Exception as e:
            _report_failure(manifest.name, e)
            continue
        if bind_error is not None:
            _logger.debug(
                f"插件 {manifest.name} 的配置这次没绑上，注册阶段再试："
                f"{describe_error(bind_error)}"
            )
        declarations.append((manifest.name, declared, plugin_code_dir(manifest)))
    return tuple(declarations)


def _report_failure(name: str, error: Exception) -> None:
    """装不成的插件报一行，点名哪只与原因"""
    _logger.error(
        f"插件 {name} 装载失败，它的配置段这次没进装配：{describe_error(error)}"
    )


def _plugin_sources() -> tuple[SourceEntry, ...]:
    """已启用插件交出的来源

    - 按启用序列排
    """
    return tuple(
        SourceEntry(
            kind=SourceKind.PLUGIN,
            code=name,
            title=declared.title,
            sections=declared.sections,
            plan_specs=declared.plan_specs,
            template_root=template_root,
        )
        for name, declared, template_root in _enabled_plugin_declarations()
    )
