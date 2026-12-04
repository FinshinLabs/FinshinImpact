"""授权插件的路由门面"""

from finshin_sdk import StepFlow
from finshin_sdk.contracts import (
    BasePlugin,
    PluginContract,
    SourceDeclaration,
)

from ._commands import (
    GrantStep as _GrantStep,
    build_routes as _build_routes,
    run_step as _run_step,
)
from ._messages import GrantMessage as _GrantMessage


class GrantPlugin(BasePlugin):
    """授权名单的三条命令与分步待输入"""

    def __init__(self) -> None:
        self._flow: StepFlow[_GrantStep] = StepFlow(
            "grant", cancel_text=_GrantMessage.GRANT_CANCELED, run=_run_step
        )

    def contract(self) -> PluginContract:
        """插件能力与配置来源声明"""
        return PluginContract(
            source=SourceDeclaration(title="权限授权", sections=()),
            routes=_build_routes(self.declaration, self._flow),
        )
