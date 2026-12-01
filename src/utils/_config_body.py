"""来源配置的文件正文读写"""

from pathlib import Path
from typing import Protocol

from finshin_sdk.domain.config import ConfigPath, ConfigRef
from finshin_sdk.domain.ids import SourceCode
from finshin_sdk.exceptions import ConfigPathMissingError
from system.digest import text_digest

from .config import (
    AppConfigData,
    AppSchema,
    FieldSchema,
    TabSchema,
    main_config_path,
    read_applied_text,
    write_config_text,
    write_template_stamp,
)
from .logger import get_logger

_logger = get_logger("Config")


class _ConfigStore(Protocol):
    """正文方法与取值所需的配置管理器面"""

    @property
    def schema(self) -> AppSchema: ...

    @property
    def config(self) -> AppConfigData: ...


class ConfigBody:
    """来源配置文件正文的读写与路径解析"""

    _manager: "_ConfigStore"
    _source: str
    _template_root: Path | None

    @property
    def source(self) -> SourceCode:
        """本视图所属的来源身份码"""
        raise NotImplementedError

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
        return read_applied_text(path)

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
        return write_config_text(path, text)

    def stamp_template(self, item: ConfigRef, digest: str | None = None) -> bool:
        """记下当前模板指纹"""
        path = self.text_path(item)
        if path is None:
            return False
        value = digest if digest is not None else text_digest(self.template_text(item))
        try:
            write_template_stamp(path, value)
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
            return write_config_text(path, cached)
        text = self.template_text(item)
        if not text or not write_config_text(path, text):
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
        target = main_config_path(self._source, tab.section, field.key, field.suffix)
        if target is None:
            _logger.error(f"文件型配置 {path.dotted} 的后缀或目录越界")
        return target
