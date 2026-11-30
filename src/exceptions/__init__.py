"""异常聚合包

- 代发全部自定义异常族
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
    ConfigAttrError as ConfigAttrError,
    ConfigInputError as ConfigInputError,
    ConfigMissingError as ConfigMissingError,
    ConfigOutputError as ConfigOutputError,
    ConfigPathMissingError as ConfigPathMissingError,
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
from ._network import (
    ConnectionFailedError as ConnectionFailedError,
    HTTPBodyError as HTTPBodyError,
    HTTPStatusError as HTTPStatusError,
    NetworkError as NetworkError,
    RequestTimeoutError as RequestTimeoutError,
)
from ._plugins import (
    PluginDependencyError as PluginDependencyError,
    PluginEntryError as PluginEntryError,
    PluginImportError as PluginImportError,
    PluginLoadError as PluginLoadError,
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
