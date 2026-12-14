"""插件注册表

- 按加载记录与实例启用集决定加载序列
- 从插件模块里认那只入口类，实例化后收它交出的路由、循环、动作与时机
- 入口类缺失或多只、外部件伸手本体内部、界面库或平台框架，都记失败并写明原因
- 命令声明的权限与实际拦截对不上即记失败
"""

import importlib
from typing import Any

from exceptions import (
    PluginDependencyError,
    PluginEntryError,
    PluginImportError,
    PluginLoadError,
    PluginMigrationError,
    PluginMissingError,
    PluginRoleError,
    PluginsError,
    PluginsMissingError,
)
from finshin_sdk.contracts import (
    BackgroundLoop,
    BasePlugin,
    BundledTools,
    EventSubscription,
    MessageRoute,
    PluginContract,
    PluginManifestDTO,
    QueuedAction,
    RouterBuilder,
    RouteSink,
)
from finshin_sdk.domain import (
    PLUGIN_ENTRY_MODULE,
    CommandRole,
    PluginMark,
    is_own_action,
)
from system import PluginMigrationFailure, run_plugin_database
from system.plugin_roster import PLUGIN_ENTRY_ATTR

from ..config import SourceKind, source_identity
from ..config_state import config_view
from ..external_scope import check_external_imports
from ..logger import get_logger
from ._guards import guarded_loop, guarded_routes, guarded_subscription
from ._manifest import instance_enabled_manifests, plugin_code_dir

_logger = get_logger("Plugin")

# 逐项报告：(插件加载记录, 失败异常)，成功那项异常记 None
_PluginReport = list[tuple[PluginManifestDTO, PluginsError | None]]

# 注册入口按本次启用集重建，停用项随之移除
_LOADED: dict[str, BasePlugin] = {}

# 每只插件每进程只跑一次库迁移，True 成功、False 失败
_MIGRATED: dict[str, bool] = {}

# 失败那次的异常，供同进程再加载时还原原因
_MIGRATION_FAILURES: dict[str, BaseException] = {}

_bundled_tools: BundledTools | None = None


def set_bundled_tools(tools: BundledTools) -> None:
    """把随包注入件交给装载侧

    - 由宿主装配平台时绑定，外部插件拿不到
    """
    global _bundled_tools
    _bundled_tools = tools


def register_plugins(
    sink: RouteSink,
    build_router: RouterBuilder,
) -> tuple[
    list[tuple[PluginManifestDTO, PluginsError | None]],
    tuple[BackgroundLoop, ...],
    tuple[QueuedAction, ...],
    tuple[EventSubscription, ...],
]:
    """按启用序列注册插件

    - 交回逐项报告，以及全部插件交出的常驻循环、动作清单与时机订阅
    - 入口先按本次启用集重建已装实例表，停用的插件不再保留
    - 未启用的插件不进报告
    - 必装插件加载失败直接上抛，可选插件失败把异常记进报告
    - 迁移失败只记该只，随包插件也不整场上抛
    - 一条加载记录都没有时交回空报告，不当成加载失败
    - 有记录、全部失败且至少一条非迁移失败才整体上抛
    """
    report: _PluginReport = []
    backgrounds: list[BackgroundLoop] = []
    handlers: list[QueuedAction] = []
    subscriptions: list[EventSubscription] = []
    success_count = 0

    manifests = _resolve_plugins()
    enabled = {manifest.name for manifest in manifests}
    for name in [name for name in _LOADED if name not in enabled]:
        del _LOADED[name]

    for manifest in manifests:
        bundled = manifest.bundled
        try:
            plugin = plugin_instance(manifest)
            bind_plugin_config(manifest, plugin)
            contract = _collect(plugin)
            routes = _checked_routes(contract.routes)
            loops = _checked_hooks(contract.loops, "loops")
            actions = _checked_actions(contract.actions, manifest.name)
            subs = _checked_subscriptions(contract.subscriptions)

            _check_roles(manifest, routes)
            sink.include_router(build_router(guarded_routes(routes, manifest.name)))
            backgrounds.extend(guarded_loop(hook, manifest.name) for hook in loops)
            handlers.extend(actions)
            subscriptions.extend(
                guarded_subscription(item, manifest.name) for item in subs
            )
            report.append((manifest, None))
            success_count += 1
            _log_receipt(manifest.name, routes, loops, actions, subs)

        except ModuleNotFoundError as e:
            # 插件本身不存在与插件内部缺依赖分开报，两者用户动作不同
            missing = manifest.entry in str(e)
            error: PluginsError = (
                PluginMissingError() if missing else PluginDependencyError()
            )
            if bundled:
                raise
            report.append((manifest, error))

        except PluginMigrationError as e:
            # 迁移失败只记该只，不因随包而整场上抛
            report.append((manifest, e))

        except (PluginEntryError, PluginImportError, PluginRoleError) as e:
            if bundled:
                raise
            report.append((manifest, e))

        except Exception as e:
            if bundled:
                raise
            report.append((manifest, PluginLoadError(type(e).__name__)))

    blocking = any(
        error is not None and not isinstance(error, PluginMigrationError)
        for _, error in report
    )
    if success_count == 0 and blocking:
        raise PluginsMissingError() from None
    return report, tuple(backgrounds), tuple(handlers), tuple(subscriptions)


def plugin_instance(manifest: PluginManifestDTO) -> BasePlugin:
    """取已装实例，没有就按清单导入一只

    - 随包插件顺手绑上宿主注入件，交 contract 前就能取到
    """
    plugin = _LOADED.get(manifest.name)
    if plugin is None:
        plugin = _load_plugin(manifest)
        _LOADED[manifest.name] = plugin
    if manifest.bundled and _bundled_tools is not None:
        plugin.bind_bundled_tools(_bundled_tools)
    return plugin


def bind_plugin_config(
    manifest: PluginManifestDTO, plugin: BasePlugin | None = None
) -> BasePlugin:
    """把当前来源视图交给运行中的插件实例"""
    bound = plugin or plugin_instance(manifest)
    source = source_identity(SourceKind.PLUGIN, manifest.name)
    bound.bind_config(config_view(source, plugin_code_dir(manifest)))
    _LOADED[manifest.name] = bound
    return bound


def _load_plugin(manifest: PluginManifestDTO) -> BasePlugin:
    """导入包内固定模块并取固定入口属性

    - 外部件伸手本体内部、界面库或平台框架当场报错
    - 入口导入前先跑插件库迁移，失败只伤该只
    - 入口属性缺失或不是 BasePlugin 子类即报错
    """
    check_external_imports(
        manifest.name,
        manifest.entry,
        PluginImportError,
        # 平台框架只许适配器引
        extra_forbidden=("aiogram",),
    )
    _run_migration(manifest)
    module = importlib.import_module(f"{manifest.entry}.{PLUGIN_ENTRY_MODULE}")
    entry = getattr(module, PLUGIN_ENTRY_ATTR, None)
    if not isinstance(entry, type) or not issubclass(entry, BasePlugin):
        raise PluginEntryError(
            f"{manifest.name}：{PLUGIN_ENTRY_MODULE}.{PLUGIN_ENTRY_ATTR} 不是 BasePlugin 子类"
        )
    plugin = entry()
    plugin.declaration = manifest.declaration
    return plugin


def _run_migration(manifest: PluginManifestDTO) -> None:
    """每只插件每进程最多跑一次库迁移

    - 成功即记账，后续加载跳过
    - 失败先记账再上抛，同进程再加载直接抛，不重跑也不放行
    - 包目录定位不到或没有迁移目录即跳过
    """
    state = _MIGRATED.get(manifest.name)
    if state is True:
        return
    if state is False:
        error = _MIGRATION_FAILURES.get(manifest.name)
        _logger.debug(f"插件 {manifest.name} 迁移失败：{_failure_detail(error)}")
        if error is None:
            raise PluginMigrationError()
        raise PluginMigrationError() from error

    code_dir = plugin_code_dir(manifest)
    if code_dir is None or not (code_dir / "migration" / "__init__.py").is_file():
        _MIGRATED[manifest.name] = True
        return

    source = source_identity(SourceKind.PLUGIN, manifest.name)
    data_dir = config_view(source, code_dir).data_dir
    try:
        run_plugin_database(manifest.name, code_dir / "migration", data_dir)
    except PluginMigrationFailure as e:
        _MIGRATED[manifest.name] = False
        _MIGRATION_FAILURES[manifest.name] = e
        _logger.debug(f"插件 {manifest.name} 迁移失败：{_failure_detail(e)}")
        raise PluginMigrationError() from e
    _MIGRATED[manifest.name] = True


def _failure_detail(error: BaseException | None) -> str:
    """取异常链最深一层，写明类别与原因"""
    if error is None:
        return "无异常链"
    while error.__cause__ is not None:
        error = error.__cause__
    text = str(error)
    return f"{type(error).__name__}: {text}" if text else type(error).__name__


def _log_receipt(
    name: str,
    routes: tuple[MessageRoute, ...],
    loops: tuple[BackgroundLoop, ...],
    actions: tuple[QueuedAction, ...],
    subs: tuple[EventSubscription, ...],
) -> None:
    """把这只插件实际交出多少东西落到调试日志"""
    _logger.debug(
        f"插件 {name} 交出：路由 {len(routes)} 条、循环 {len(loops)} 个、"
        f"动作 {len(actions)} 个、时机 {len(subs)} 个"
    )


def _collect(plugin: BasePlugin) -> PluginContract:
    """收取入口类产物

    - 路由与动作的形态不对当场报错
    """
    contract = plugin.contract()
    if not isinstance(contract, PluginContract):
        raise TypeError("contract 必须交 PluginContract")
    return contract


def _checked_routes(declared: object) -> tuple[MessageRoute, ...]:
    """校验路由清单

    - 不是路由声明的条目直接报错，装配期就出声
    """
    if not isinstance(declared, (list, tuple)):
        raise TypeError("routes 必须是路由声明的列表或元组")
    for item in declared:
        if not isinstance(item, MessageRoute):
            raise TypeError(f"routes 里混进了非路由声明的条目: {item!r}")
    return tuple(declared)


def _checked_actions(declared: object, plugin_name: str) -> tuple[QueuedAction, ...]:
    """校验插件交出的动作清单

    - 不是动作声明的条目直接报错，装配期就出声
    - 动作名前段必须等于本插件名，谁的动作号归谁
    """
    if not isinstance(declared, (list, tuple)):
        raise TypeError("actions 必须是动作声明的列表或元组")
    checked: list[QueuedAction] = []
    for item in declared:
        if not isinstance(item, QueuedAction):
            raise TypeError(f"actions 里混进了非动作声明的条目: {item!r}")
        if not is_own_action(item.kind, plugin_name):
            raise TypeError(f"动作名 {item.kind} 不属于 {plugin_name} 名下")
        checked.append(item)
    return tuple(checked)


def _checked_subscriptions(declared: object) -> tuple[EventSubscription, ...]:
    """校验插件交出的时机订阅"""
    if not isinstance(declared, (list, tuple)):
        raise TypeError("subscriptions 必须是时机订阅的列表或元组")
    for item in declared:
        if not isinstance(item, EventSubscription):
            raise TypeError(f"subscriptions 里混进了非时机订阅的条目: {item!r}")
    return tuple(declared)


def _checked_hooks(declared: object, field: str) -> tuple[Any, ...]:
    """校验插件声明的协程清单"""
    if not isinstance(declared, (list, tuple)):
        raise TypeError(f"{field} 必须是可调用对象的列表或元组")
    return tuple(hook for hook in declared if callable(hook))


def _resolve_plugins() -> list[PluginManifestDTO]:
    """计算本次注册序列"""
    return instance_enabled_manifests()


def _check_roles(manifest: PluginManifestDTO, routes: tuple[MessageRoute, ...]) -> None:
    """校验命令声明的权限与实际拦截一致

    - 声明档高于用户档的，路由上必须有同档守卫
    - 声明写用户档的命令，路由上不带守卫
    """
    guarded = _guarded_roles(routes)
    for section in manifest.declaration.help:
        for command in section.commands:
            if guarded.get(command.cmd, CommandRole.MEMBER) != command.role:
                raise PluginRoleError(command.cmd)


def _guarded_roles(routes: tuple[MessageRoute, ...]) -> dict[str, CommandRole]:
    """取出路由上认得的命令名与守卫档位

    - 命令名读自谓词，守卫档位读自处理函数
    - 两者缺任一的条目不进表
    """
    guarded: dict[str, CommandRole] = {}
    for route in routes:
        name = getattr(route.predicate, PluginMark.COMMAND_NAME, None)
        limit = getattr(route.handler, PluginMark.COMMAND_ROLE, None)
        if isinstance(name, str) and isinstance(limit, CommandRole):
            guarded[name] = limit
    return guarded
