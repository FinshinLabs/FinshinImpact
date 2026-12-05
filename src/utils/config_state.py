"""配置管理器与来源视图"""

from collections.abc import Callable
from copy import deepcopy
from pathlib import Path
from typing import Any, TypeVar, cast, get_origin

from finshin_sdk.contracts import EFFECTIVE_PROXY_ITEM, SourceConfig
from finshin_sdk.domain.config import ConfigRef
from finshin_sdk.domain.ids import SourceCode
from finshin_sdk.exceptions import ConfigAttrError, ConfigPathMissingError
from system.profile_env import get_profile, profile_dir, read_owner, read_profile_data

from ._config_body import ConfigBody
from .config import (
    AppConfigData,
    AppSchema,
    SectionTable,
    current_plan,
    is_filled,
)

T = TypeVar("T")


class _ConfigManager:
    """全局配置管理器"""

    def __init__(self) -> None:
        # schema 懒加载：缺配置时不炸导入链，GUI 可先起来再弹致命窗
        self._schema: AppSchema | None = None
        self._schema_plan: SectionTable | None = None
        self._config: AppConfigData = {}

    @property
    def schema(self) -> AppSchema:
        plan = current_plan()
        if self._schema is None or plan is not self._schema_plan:
            from .config import get_schema

            self._schema = get_schema()
            self._schema_plan = plan
        return self._schema

    def load(self, config_data: AppConfigData) -> None:
        """全量加载/覆盖配置"""
        self._config = deepcopy(config_data)

    def get_all(self) -> AppConfigData:
        """交出配置副本，调用方就地改写不回渗到内存"""
        return deepcopy(self._config)

    @property
    def config(self) -> AppConfigData:
        """内存原表的只读视图，不做副本，就地改写会回渗"""
        return self._config


class SourceConfigView(ConfigBody, SourceConfig):
    """一个来源的配置与文件正文视图"""

    def __init__(
        self,
        manager: _ConfigManager,
        source: str,
        template_root: Path | None = None,
        proxy_provider: Callable[[], str | None] | None = None,
    ) -> None:
        self._manager = manager
        self._source = source
        self._template_root = template_root

        # 适配器视图才交这路提供者，凭证段与生效代理走特判，插件视图留空
        self._proxy_provider = proxy_provider

    @property
    def source(self) -> SourceCode:
        """本视图所属的来源身份码"""
        return SourceCode(self._source)

    @property
    def template_root(self) -> Path | None:
        """本视图使用的模板根目录"""
        return self._template_root

    @property
    def owner_id(self) -> str:
        """当前实例主人"""
        return read_owner(get_profile())

    @property
    def data_dir(self) -> Path:
        """本来源的运行数据目录

        - 实例根 data 下按来源身份码最后一段分格，插件取短名、适配器取平台短名
        """
        return profile_dir(get_profile()) / "data" / self._source.rsplit(".", 1)[-1]

    def get(self, item: ConfigRef, expected: type[T]) -> T:
        """按来源内身份读值并转换类型"""
        if self._proxy_provider is not None:
            if item.section == "credential":
                return cast(T, self._credential_value(item, expected))
            if item == EFFECTIVE_PROXY_ITEM:
                return cast(T, self._proxy_provider() or "")

        path = self._path(item)
        tab, field = self._manager_field(path)
        values = self._manager.config.get(tab.full_section) or {}
        if item.key in values:
            value: Any = values[item.key]
        else:
            if field.required and not is_filled(field.default):
                raise ConfigPathMissingError(path, item.key) from None
            value = deepcopy(field.default)

        if value is None:
            raise ConfigAttrError(path, expected, None) from None
        if isinstance(value, int) and expected is float:
            value = float(value)
        if expected is bool and isinstance(value, str):
            value = value.strip().lower() in ("true", "1", "yes")
        if get_origin(expected) is list and isinstance(value, list):
            value = [str(element) for element in value]
        target = get_origin(expected) or expected
        if not isinstance(value, target):
            raise ConfigAttrError(path, expected, value) from None
        return cast(T, value)

    def _credential_value(self, item: ConfigRef, expected: type) -> str:
        """凭证格从实例自描述文件读

        - 空串照常交出，由调用方判实例可用与否
        """
        path = self._path(item)
        data = read_profile_data(get_profile())
        value = data.get(item.key, "")
        value = str(value).strip() if isinstance(value, str) else ""
        if expected is not str:
            raise ConfigAttrError(path, expected, value) from None
        return value


config_manager = _ConfigManager()


def config_view(
    source: str,
    template_root: Path | None = None,
    proxy_provider: Callable[[], str | None] | None = None,
) -> SourceConfigView:
    """按来源造一只配置视图"""
    return SourceConfigView(config_manager, source, template_root, proxy_provider)
