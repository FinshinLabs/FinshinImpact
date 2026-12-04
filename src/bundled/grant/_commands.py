"""授权命令

- /grant：主人授权某个 id 使用管理命令
- /ungrant：主人撤销授权
- /admin：主人查看授权名单，群内只报条数，明细只在私聊给出
- 不带 id 时挂起待输入，下一条只认发起人自己发来的 id
- 没办成不终止，重发提示后接着等，直到发对或发 -1 取消
"""

from enum import StrEnum

from finshin_sdk import (
    CommandMatch,
    LogLevel,
    StepFlow,
    add_admin,
    handle_command,
    list_admins,
    log,
    remove_admin,
    require_role,
)
from finshin_sdk.contracts import HandlerContext, MessageRoute, PluginDeclaration
from finshin_sdk.domain import BoundCommand, ChatScope, CommandRole
from finshin_sdk.domain.ids import UserId

from .._shared.messages import BotMessage
from ._messages import GrantMessage


class GrantStep(StrEnum):
    """待输入流程要办的动作"""

    ADD = "add"
    DROP = "drop"


def _is_id(text: str) -> bool:
    """判定输入是不是一条用户 id

    - 平台 id 是正整数
    """
    return text.isdigit() and int(text) > 0


async def _apply(ctx: HandlerContext, step: GrantStep, raw_id: str) -> bool:
    """落名单并回执

    - 名单真变动了才交回真，由调用方清掉待输入
    - 重复授权、撤销不在名单里的与写库抛错都交回假，接着等重发
    """
    principal = ctx.event.principal
    target = UserId(raw_id)
    try:
        if step == GrantStep.ADD:
            done = await add_admin(target, principal.dotted)
            text = GrantMessage.GRANT_ADDED if done else GrantMessage.GRANT_EXISTS
        else:
            done = await remove_admin(target)
            text = (
                GrantMessage.UNGRANT_REMOVED if done else GrantMessage.UNGRANT_MISSING
            )
    except Exception as e:
        log("Plg.Grant", LogLevel.ERROR, "授权名单写入失败", e)
        await ctx.respond(GrantMessage.GRANT_RETRY_TARGET)
        return False
    await ctx.respond(text.format(id=raw_id))
    return done


async def _run_command(
    ctx: HandlerContext, card: GrantStep, bound: BoundCommand
) -> bool:
    """命令直带参数时落名单

    - 参数原样交给名单，不在这一层做 id 校验
    """
    return await _apply(ctx, card, bound.args[0])


async def run_step(ctx: HandlerContext, card: GrantStep, bound: BoundCommand) -> bool:
    """分步里认发来的目标

    - 不是 id 即回提示并留下卡，接着等重发
    """
    key = ctx.event.principal.dotted
    target = bound.args[0] if bound.args else ""
    log("Plg.Grant", LogLevel.INFO, f"{key} 分步待输入 {card} {target}")

    if not _is_id(target):
        await ctx.respond(GrantMessage.GRANT_BAD_TARGET)
        return False
    return await _apply(ctx, card, target)


@require_role(CommandRole.OWNER, BotMessage.CMD_NO_PERMISSION)
async def _show_admins(platform_raw: object, ctx: HandlerContext) -> None:
    """查看授权名单

    - 私聊出逐条明细，其余场景只回条数
    """
    try:
        keys = await list_admins()
    except Exception as e:
        log("Plg.Grant", LogLevel.ERROR, "授权名单读取失败", e)
        await ctx.respond(GrantMessage.ADMIN_READ_FAILED)
        return

    if not keys:
        await ctx.respond(GrantMessage.ADMIN_EMPTY)
        return
    if ctx.event.scope != ChatScope.PRIVATE:
        await ctx.respond(GrantMessage.ADMIN_COUNT.format(count=len(keys)))
        return
    await ctx.respond(
        GrantMessage.ADMIN_LIST.format(
            count=len(keys), ids="\n".join(f"- {key}" for key in keys)
        )
    )


def build_routes(
    declaration: PluginDeclaration, flow: StepFlow[GrantStep]
) -> tuple[MessageRoute, ...]:
    """按声明交出三条命令与一条分步输入路由"""

    @require_role(CommandRole.OWNER, BotMessage.CMD_NO_PERMISSION)
    async def _add_grant(platform_raw: object, ctx: HandlerContext) -> None:
        """授权用户"""
        await handle_command(
            ctx,
            declaration,
            "grant",
            flow,
            GrantStep.ADD,
            ask_text=GrantMessage.GRANT_ASK_TARGET,
            usage_text=GrantMessage.GRANT_USAGE,
            run=_run_command,
        )

    @require_role(CommandRole.OWNER, BotMessage.CMD_NO_PERMISSION)
    async def _drop_grant(platform_raw: object, ctx: HandlerContext) -> None:
        """撤销授权"""
        await handle_command(
            ctx,
            declaration,
            "ungrant",
            flow,
            GrantStep.DROP,
            ask_text=GrantMessage.UNGRANT_ASK_TARGET,
            usage_text=GrantMessage.UNGRANT_USAGE,
            run=_run_command,
        )

    async def _step_gate(ctx: HandlerContext) -> bool:
        """分步输入的路由谓词

        - 路由谓词要可等待，流程卡判定本身是同步的
        """
        return flow.awaits(ctx)

    return (
        MessageRoute(CommandMatch("grant"), _add_grant),
        MessageRoute(CommandMatch("ungrant"), _drop_grant),
        MessageRoute(CommandMatch("admin"), _show_admins),
        MessageRoute(_step_gate, flow.route),
    )
