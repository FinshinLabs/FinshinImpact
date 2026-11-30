"""配置管理器与来源视图"""

from copy import deepcopy
from pathlib import Path
from typing import Any, TypeVar, cast, get_origin

from exceptions import ConfigAttrError, ConfigPathMissingError
from finshin_sdk.contracts import SourceConfig
from finshin_sdk.domain.config import ConfigPath, ConfigRef
from finshin_sdk.domain.ids import SourceCode
from system.atomic_write import write_text_atomic
from system.digest import text_digest
from system.profile_env import get_profile, read_owner

from .config.files import (
    applied_path,
    main_text_path,
    stamp_path,
    write_text_pair,
)
from .config.models import AppConfigData, AppSchema, FieldSchema, TabSchema, is_blank
from .config.sources import SectionTable, current_plan
from .logger import get_logger

T = TypeVar("T")
_logger = get_logger("Config")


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


class SourceConfigView(SourceConfig):
    """一个来源的配置与文件正文视图"""

    def __init__(
        self,
        manager: _ConfigManager,
        source: str,
        template_root: Path | None = None,
    ) -> None:
        self._manager = manager
        self._source = source
        self._template_root = template_root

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

    def get(self, item: ConfigRef, expected: type[T]) -> T:
        """按来源内身份读值并转换类型"""
        path = self._path(item)
        tab, field = self._manager_field(path)
        values = self._manager._config.get(tab.full_section) or {}
        if item.key in values:
            value: Any = values[item.key]
        else:
            if field.required and is_blank(field.default):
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

    def read_text(self, item: ConfigRef) -> str:
        """读当前正文，读不到回空串"""
        path = self.text_path(item)
        if path is None:
            return ""
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return ""

    def read_applied(self, item: ConfigRef) -> str | None:
        """读上次生效正文，缺失或读不懂时回 None"""
        path = self.text_path(item)
        if path is None:
            return None
        try:
            return applied_path(path).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None

    def field_label(self, item: ConfigRef) -> str:
        """读文件型配置项的展示名"""
        return self._manager_field(self._path(item))[1].label

    def field_desc(self, item: ConfigRef) -> str:
        """读文件型配置项的说明"""
        return self._manager_field(self._path(item))[1].desc

    def template_text(self, item: ConfigRef) -> str:
        """读随插件包交的模板，无模板回空串"""
        field = self._manager_field(self._path(item))[1]
        if not field.template or self._template_root is None:
            return ""
        try:
            root = self._template_root.resolve()
            target = (root / field.template).resolve()
            if not target.is_relative_to(root):
                return ""
            return target.read_text(encoding="utf-8")
        except (OSError, ValueError):
            return ""

    def write_text(self, item: ConfigRef, text: str) -> bool:
        """正文与生效存档都写成才成功"""
        path = self.text_path(item)
        if path is None:
            return False
        return write_text_pair(path, text)

    def stamp_template(self, item: ConfigRef, digest: str | None = None) -> bool:
        """记下当前模板指纹"""
        path = self.text_path(item)
        if path is None:
            return False
        value = digest if digest is not None else text_digest(self.template_text(item))
        try:
            write_text_atomic(stamp_path(path), value)
        except OSError:
            return False
        return True

    def ensure_text(self, item: ConfigRef) -> bool:
        """主文件缺失时先补上次生效正文，再退回模板"""
        path = self.text_path(item)
        if path is None:
            return False
        if path.is_file():
            return True
        cached = self.read_applied(item)
        if cached is not None:
            return write_text_pair(path, cached)
        text = self.template_text(item)
        if not text or not write_text_pair(path, text):
            return False
        return self.stamp_template(item, text_digest(text))

    def _path(self, item: ConfigRef) -> ConfigPath:
        return ConfigPath(self.source, item.section, item.key)

    def _manager_field(self, path: ConfigPath) -> tuple[TabSchema, FieldSchema]:
        for tab in self._manager.schema:
            if tab.source != self._source or tab.section != path.section:
                continue
            for field in tab.fields:
                if field.key == path.key:
                    return tab, field
        raise ConfigPathMissingError(path, path.key) from None

    def text_path(self, item: ConfigRef) -> Path | None:
        """文件型配置项的主文件路径"""
        path = self._path(item)
        tab, field = self._manager_field(path)
        if not field.template:
            return None
        target = main_text_path(self._source, tab.section, field.key, field.suffix)
        if target is None:
            _logger.error(f"文件型配置 {path.dotted} 的后缀或目录越界")
        return target


config_manager = _ConfigManager()


def config_view(source: str, template_root: Path | None = None) -> SourceConfigView:
    """按来源造一只配置视图"""
    return SourceConfigView(config_manager, source, template_root)
