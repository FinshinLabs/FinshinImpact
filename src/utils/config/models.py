"""配置数据模型

- 定义运行期配置数据结构别名
- 定义界面渲染用的字段与页签结构体
"""

from collections.abc import Sequence
from dataclasses import dataclass, field

from finshin_sdk.contracts import ConfigValues, FieldCondition
from finshin_sdk.domain.config import ConfigPath, ConfigRef, ConfigValue
from finshin_sdk.domain.ids import SourceCode

# 一个标签页的键值表，键为配置键名
TabData = dict[str, ConfigValue]

# 完整 TOML 配置文件结构，段名为带来源前缀的点分串
AppConfigData = dict[str, TabData]

# 配置校验错误表：键为出错字段，值为提示文案
FieldErrors = dict[ConfigPath, str]

# 单段说明子表，键名与该段下的值键同名
SectionNotes = dict[str, str]

# 段名到说明子表，装配器每次按交出模板覆盖
NotesBySection = dict[str, SectionNotes]


def is_blank(value: object) -> bool:
    """必填项空值判定

    - 空白字符串与空列表视为未填写
    - 数值无空态，0 是合法填写
    """
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, list):
        return not value
    return False


def dotted_section(source: str, section: str) -> str:
    """来源身份码与段名拼成盘上段名"""
    return str(ConfigPath(SourceCode(source), section, "").dotted).rsplit(".", 1)[0]


@dataclass
class FieldSchema:
    """单个配置项的 UI 属性

    - key 为交出者写的键名
    - options 非空即枚举字段，每项为「值 文案」对
    - bounds 为闭区间，仅 float 字段生效
    - 显隐条件全部命中才显示，空元组即恒显
    - template 非空即文件型配置项，值是插件包内模板文件名
    - suffix 是实例主文件名后缀，主文件名由宿主固定为 main 加后缀
    """

    key: str
    label: str
    desc: str
    default: ConfigValue
    value_type: type
    options: tuple[tuple[str, str], ...] = ()
    required: bool = False
    bounds: tuple[float, float] | None = None
    visible_when: tuple[FieldCondition, ...] = ()
    suffix: str = ""
    template: str = ""


@dataclass
class TabSchema:
    """一个标签页的 UI 结构

    - source 与 source_title 定左侧大类，同大类的页并在上排页签里
    """

    title: str
    section: str  # 交出者声明的段名
    source: str  # 左侧大类标识，值为来源身份串
    source_title: str  # 大类标题，随来源声明交出
    fields: list[FieldSchema] = field(default_factory=list)

    @property
    def full_section(self) -> str:
        """段在配置表里的完整名字"""
        return dotted_section(self.source, self.section)

    def path_of(self, field: FieldSchema) -> ConfigPath:
        """字段在本来源下的完整身份"""
        return ConfigPath(
            source=SourceCode(self.source), section=self.section, key=field.key
        )

    def ref_of(self, field: FieldSchema) -> ConfigRef:
        """字段在来源内的探测身份"""
        return ConfigRef(self.section, field.key)


AppSchema = list[TabSchema]  # 完整 UI 渲染结构树


def tabs_by_source(schema: AppSchema) -> dict[str, list[TabSchema]]:
    """按来源把页签归组，组序即首次出现序"""
    sources: dict[str, list[TabSchema]] = {}
    for tab in schema:
        sources.setdefault(tab.source, []).append(tab)
    return sources


def source_values(tabs: Sequence[TabSchema], data: AppConfigData) -> ConfigValues:
    """按页签取各段当前值，文件型字段不进入配置值"""
    values: ConfigValues = {}
    for tab in tabs:
        section = data.get(tab.full_section) or {}
        file_keys = {field.key for field in tab.fields if field.template}
        values[tab.section] = {
            key: value for key, value in section.items() if key not in file_keys
        }
    return values
