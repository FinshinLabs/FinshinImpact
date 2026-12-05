"""本体插件名册

- 随包短名表与包内固定模块名、属性名
- 固定模块名与属性名由宿主与插件仓共用同值
- 在场判定与命令名抢占
"""

from collections.abc import Sequence

from finshin_sdk.domain import CommandTaken, PluginClaim

# 包内固定代码模块名与属性名，宿主按这几个字面导入入口类与读声明
PLUGIN_CODE_MODULE = "plugin"
PLUGIN_ENTRY_ATTR = "Plugin"
PLUGIN_DECLARATION_ATTR = "DECLARATION"

# 随包短名表，用于保留名与恒启用判定
BUNDLED_PLUGINS: frozenset[str] = frozenset({"help", "grant", "ai"})


def is_plugin_enabled(name: str, enabled: frozenset[str] | None) -> bool:
    """判定插件本次在场

    - 随包插件恒在场
    - 启用集为 None 表示实例从未保存过选择，非随包插件一律不在场
    """
    return name in BUNDLED_PLUGINS or (enabled is not None and name in enabled)


def resolve_claims(
    claims: Sequence[PluginClaim],
    enabled: frozenset[str] | None,
) -> tuple[frozenset[str], dict[str, tuple[CommandTaken, ...]]]:
    """解开插件之间的命令名抢占

    - 交出放行的插件名与被抢走的命令名，后者按插件名归组，装载与面板共用这一份
    - 只有在场的插件拿走命令名
    - 一个命令名只有一只在场时它拿走，多只在场且其中有内置件时内置件拿走
    - 多只全为外部插件同时在场即整组作废，本次一起禁用且不记冲突
    - 不在场但命令名被拿走的照记冲突，面板据此禁掉勾选
    - 内置件按记录上的 bundled 判，恒放行也不记冲突，内置件互抢归本体安排
    - 插件任一命令名被抢走即整只不放行
    """
    holders: dict[str, list[PluginClaim]] = {}
    for claim in claims:
        if not is_plugin_enabled(claim.name, enabled):
            continue
        for cmd in claim.commands:
            holders.setdefault(cmd, []).append(claim)

    claimants: dict[str, str] = {}
    voided: set[str] = set()
    for cmd, group in holders.items():
        bundled = [claim.name for claim in group if claim.bundled]
        if len(group) == 1 or bundled:
            claimants[cmd] = bundled[0] if bundled else group[0].name
            continue
        voided.update(claim.name for claim in group)

    allowed: set[str] = set()
    conflicts: dict[str, tuple[CommandTaken, ...]] = {}
    for claim in claims:
        if claim.bundled:
            allowed.add(claim.name)
            continue

        # 路由由插件整只交出，摘不掉单独一条
        taken = tuple(
            CommandTaken(cmd, claimant=claimants[cmd])
            for cmd in claim.commands
            if claimants.get(cmd, claim.name) != claim.name
        )
        if taken:
            conflicts[claim.name] = taken
        elif is_plugin_enabled(claim.name, enabled) and claim.name not in voided:
            allowed.add(claim.name)

    return frozenset(allowed), conflicts
