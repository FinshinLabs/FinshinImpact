"""配置来源清单

- 平台交出的来源与各已启用插件自己交出的来源拼成装配用的来源清单
- 标题跟字段表都由交出者给
- 插件装载不成的那一只不进配置
"""

from pathlib import Path

from finshin_sdk.contracts import SourceDeclaration
from system.profile_env import INSTANCE_PROFILE_NAME
from utils.config.sources import SourceEntry, SourceKind
from utils.logger import get_logger
from utils.paths import PLATFORM, PROFILE_DIR
from utils.plugin import bind_plugin_config, enabled_manifests, plugin_code_dir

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
        probes=parts.source.probes,
    )


def _enabled_plugin_declarations() -> tuple[
    tuple[str, SourceDeclaration, Path | None], ...
]:
    """已启用插件交出的来源声明

    - 按启用序列排，交出插件名、声明与模板根
    - 装载不成的那一只跳过
    """
    declarations: list[tuple[str, SourceDeclaration, Path | None]] = []
    for manifest in enabled_manifests(PROFILE_DIR / INSTANCE_PROFILE_NAME):
        try:
            declared = bind_plugin_config(manifest).contract().source
        except Exception as e:
            _logger.error(
                f"插件 {manifest.name} 装载失败，它交出的配置段不进配置：{type(e).__name__}"
            )
            continue
        declarations.append((manifest.name, declared, plugin_code_dir(manifest)))
    return tuple(declarations)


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
            probes=declared.probes,
            template_root=template_root,
        )
        for name, declared, template_root in _enabled_plugin_declarations()
    )
