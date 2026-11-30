"""授权插件的路由门面"""

from finshin_sdk.contracts import (
    BasePlugin,
    PluginContract,
    SourceDeclaration,
)

from ._commands import ROUTES as _ROUTES


class GrantPlugin(BasePlugin):
    """授权名单的三条命令与分步待输入"""

    def contract(self) -> PluginContract:
        """插件能力与配置来源声明"""
        return PluginContract(
            source=SourceDeclaration(title="权限授权", sections=()),
            routes=_ROUTES,
        )
