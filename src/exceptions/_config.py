"""配置异常族

- 定义本体自留的配置异常
- 定义配置异常文案映射表
"""

from finshin_sdk.exceptions import ConfigAttrError, ConfigError, ConfigPathMissingError


class ConfigMissingError(ConfigError):
    """可恢复的配置文件缺失异常"""


class ProfileMissingError(ConfigError):
    """实例身份缺失异常"""

    fatal = True


class ConfigInputError(ConfigError):
    """配置读取错误异常"""

    fatal = True


class ConfigOutputError(ConfigError):
    """配置写入错误异常"""

    fatal = True


CONFIG_MAP = {
    ConfigMissingError: "缺少配置文件",
    ProfileMissingError: "实例身份缺失\n无法定位实例目录",
    ConfigInputError: "配置读取错误",
    ConfigOutputError: "配置写入错误",
    ConfigPathMissingError: "配置缺失：{key_path}\n找不到键：'{missing_key}'",
    ConfigAttrError: "配置项：{key_path}"
    "\n期望类型：{expected_type}"
    "\n实际类型：{actual_type}"
    "\n实际值：{actual_value}",
}
