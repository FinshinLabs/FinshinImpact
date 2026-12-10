"""异常聚合包

- 代发本体定义的异常族
- 代发异常文案查询
"""

from ._adapter import (
    AdapterError as AdapterError,
    AdapterImportError as AdapterImportError,
    AdapterMissingError as AdapterMissingError,
    AdapterNotInstalledError as AdapterNotInstalledError,
    AdapterOutOfDateError as AdapterOutOfDateError,
    PlatformMissingError as PlatformMissingError,
)
from ._config import (
    ConfigInputError as ConfigInputError,
    ConfigMissingError as ConfigMissingError,
    ConfigOutputError as ConfigOutputError,
    ProfileMissingError as ProfileMissingError,
)
from ._describe import describe_error as describe_error
from ._gui import (
    DashboardWriteError as DashboardWriteError,
    FontError as FontError,
    FontFamilyError as FontFamilyError,
    FontLoadError as FontLoadError,
    FontMissingError as FontMissingError,
    FontRegisterError as FontRegisterError,
)
from ._plugins import (
    PluginDependencyError as PluginDependencyError,
    PluginEntryError as PluginEntryError,
    PluginImportError as PluginImportError,
    PluginLoadError as PluginLoadError,
    PluginMigrationError as PluginMigrationError,
    PluginMissingError as PluginMissingError,
    PluginRoleError as PluginRoleError,
    PluginsError as PluginsError,
    PluginsMissingError as PluginsMissingError,
)
from ._version import (
    LocalVersionError as LocalVersionError,
    NewVersionError as NewVersionError,
    RemoteVersionError as RemoteVersionError,
    VersionError as VersionError,
)
