"""插件工具门面

- 代发加载记录读取、启用名单与注册表
"""

from ._manifest import enabled_manifests, plugin_code_dir
from ._register import bind_plugin_config, load_plugin, register_plugins
