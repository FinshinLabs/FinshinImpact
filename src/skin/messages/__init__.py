"""文案中心

- 代发各域文案类与工具栏按钮键
"""

from ._catalog import CatalogMessage as CatalogMessage
from ._check import CheckMessage as CheckMessage
from ._config import ConfigMessage as ConfigMessage
from ._dialog import DialogMessage as DialogMessage
from ._engine import EngineMessage as EngineMessage
from ._migration import MigrationMessage as MigrationMessage
from ._misc import (
    MiscMessage as MiscMessage,
    ToolbarKey as ToolbarKey,
)
from ._picker import PickerMessage as PickerMessage
from ._platform import PlatformMessage as PlatformMessage
from ._plugin import PluginMessage as PluginMessage
from ._version import VersionMessage as VersionMessage
