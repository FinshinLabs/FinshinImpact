"""启动资格判定

- 引导段先选身份并抢实例锁，抢到才迁移与结算
- 非正常启动结果按类处理并给出退出码，选窗取消静默退出
- 抢到实例锁才导入主程序，路径常量在导入期随身份码确定
- 工具层与引擎的导入交后台线程，主线程全程泵事件让提示卡秒表连走
"""

import importlib
import importlib.util
import threading
import time
from collections.abc import Callable
from enum import IntEnum, auto
from pathlib import Path

from system import ConflictDecision, MigrationAborted
from system.instance_lock import (
    acquire_bootstrap_lock,
    acquire_instance_lock,
    release_bootstrap_lock,
)
from system.native_dialog import describe, show_error
from system.profile_env import get_profile, profile_dir, set_profile

# 主程序 GUI 装配链，分步导入时逐模块各泵一轮
_GUI_MODULES = ("ui._windows", "ui._bridge")

# 预热段的失败没 logger 可落（logger 挂在主程序之后），先攒着交出去
_WARM_FAULTS: list[str] = []

# utils 后台导入落位后放行主线程续导 GUI 链
_UTILS_READY = threading.Event()

# 等后台导入落位的轮询步长，泵够密秒表才看得出在走
_JOIN_PUMP_S = 0.2


class _SlotResult(IntEnum):
    """启动资格结果

    - 值只作分支标识
    """

    RUN = auto()
    CANCEL = auto()
    CONFLICT = auto()
    PICKER_BUSY = auto()


def _migrate_config(code: str) -> None:
    """按形状升级这一份实例配置

    - 启动器已扫过全部实例，此处兜住源码直跑
    - 宿主配置迁完后按启用集跑插件与当前平台适配器的配置迁移
    """
    from system import run_instance

    run_instance(profile_dir(code), resolve_conflict=_resolve_conflict)
    _migrate_plugin_configs(code, _resolve_conflict)


def _resolve_conflict(_name: str, _ledger: str, old: str, new: str) -> ConflictDecision:
    """弹原生三键框问同名文件怎么处理

    - 是＝备份后覆盖，否＝保留新件，关窗或取消＝停下启动
    """
    from skin.messages import MigrationMessage
    from skin.theme import WINDOW
    from system.native_dialog import ask_yes_no_cancel

    answer = ask_yes_no_cancel(
        WINDOW.title,
        MigrationMessage.CONFLICT_BODY.format(old=old, new=new),
    )
    if answer is True:
        return ConflictDecision.OVERWRITE
    if answer is False:
        return ConflictDecision.KEEP_NEW
    return ConflictDecision.ABORT


def _migrate_plugin_configs(
    code: str,
    resolve_conflict: Callable[[str, str, str, str], ConflictDecision],
) -> None:
    """按启用集跑插件与适配器的配置迁移

    - 随包插件失败上抛，外部插件记账后交给后续插件加载报告
    - 适配器迁移失败直接上抛，当前平台没有别的报告通道
    """
    from finshin_sdk.domain import platform_of_key
    from finshin_sdk.domain.ids import ProfileKey
    from services.adapter_manifest import load_adapter_manifests
    from services.env_setup.deps_startup import target_manifests
    from system import PluginMigrationFailure, run_plugin_config

    instance = profile_dir(code)
    for manifest in target_manifests(code):
        code_dir = _package_dir(manifest.entry)
        if code_dir is None:
            continue
        try:
            run_plugin_config(
                manifest.name,
                code_dir / "migration",
                instance,
                resolve_conflict=resolve_conflict,
            )
        except PluginMigrationFailure:
            if manifest.bundled:
                raise

    platform = platform_of_key(ProfileKey(code))
    if platform is None:
        return
    manifest = load_adapter_manifests().get(platform)
    if manifest is None:
        return
    code_dir = _package_dir(manifest.entry)
    if code_dir is not None:
        # 平台码可能与插件短名重名，账键加前缀免得两只互相挡住
        run_plugin_config(
            f"adapter.{platform}",
            code_dir / "migration",
            instance,
            resolve_conflict=resolve_conflict,
        )


def _package_dir(entry: str) -> Path | None:
    """按入口模块定位已安装包目录"""
    spec = importlib.util.find_spec(entry)
    if spec is None:
        return None
    if spec.submodule_search_locations:
        return Path(next(iter(spec.submodule_search_locations)))
    if spec.origin:
        return Path(spec.origin).parent
    return None


def _acquire_slot() -> _SlotResult:
    """取得本实例的启动资格

    - 引导锁内先选身份再抢实例锁，抢到才迁移与结算
    - 同身份实例在跑直接判冲突，迁移、面板与结算都不做
    - 插件目录与状态指纹不符时先开面板，再结算依赖并补装缺库
    - 引导锁被占说明已有选择窗打开，本进程直接退出
    - 选窗关闭即释放引导锁，运行期间双击启动器仍可再开选择窗
    """
    profile = get_profile()
    if profile:
        # 预设身份：不弹选窗，不占引导锁
        if not acquire_instance_lock():
            return _SlotResult.CONFLICT

        from ui import settle_runtime

        try:
            _migrate_config(profile)
        except MigrationAborted:
            return _SlotResult.CANCEL
        settle_runtime(profile)
        return _SlotResult.RUN

    if not acquire_bootstrap_lock():
        return _SlotResult.PICKER_BUSY

    try:
        # 延迟导入：选窗依赖 Qt，且必须早于 bot/utils
        from ui import pick_profile

        code = pick_profile()
        if not code:
            return _SlotResult.CANCEL

        # 身份码落环境变量后路径常量才按实例冻结，须早于任何 utils 导入
        set_profile(code)

        # 先抢锁再迁移与开面板，避免迁移、面板或结算期间另一实例先起
        if not acquire_instance_lock():
            return _SlotResult.CONFLICT

        try:
            _migrate_config(code)
        except MigrationAborted:
            return _SlotResult.CANCEL

        # 插件目录与实例状态指纹不符即弹面板，取消视为放弃本次启动
        from services.env_setup.deps_manifest import panel_needed
        from ui import MODE_AUTO, open_panel, settle_runtime

        if panel_needed(code) and not open_panel(code, mode=MODE_AUTO):
            return _SlotResult.CANCEL

        # 启用集变动此刻结算，缺库补装装完才起，装失败禁用相关插件
        settle_runtime(code)

        return _SlotResult.RUN
    finally:
        release_bootstrap_lock()


def _handle(result: _SlotResult) -> int | None:
    """非放行结果的处理

    - 返回退出码，放行时返回 None 交调用方继续启动
    - 选窗取消时静默退出
    - 引导锁被占与实例冲突各弹对应提示
    """
    if result == _SlotResult.RUN:
        return None

    if result == _SlotResult.CANCEL:
        return 0

    if result == _SlotResult.PICKER_BUSY:
        from skin.messages import PickerMessage
        from ui import show_popup

        show_popup(PickerMessage.TITLE, PickerMessage.BUSY, icon_warning=False)
        return 0

    from skin.theme import GLOBAL, WINDOW
    from ui import show_popup

    show_popup(WINDOW.title, GLOBAL.already_running)
    return 0


def _pump() -> None:
    """泵一轮事件让提示卡应答重绘

    - 泵一轮界面事件，提示卡秒表随之跳秒
    """
    from ui import pump_events

    pump_events()


def _preload_engine_async() -> threading.Thread:
    """后台线程导入 utils 并预热引擎链

    - utils 落位即发信号，主线程泵到信号才续导依赖它的 GUI 链
    """
    # utils 与 aiogram 冷盘会被杀软逐文件扫描，主线程泵不动
    # 两者的导入不绑定线程，才放到子线程执行
    thread = threading.Thread(
        target=_preload_engine_worker,
        daemon=True,
        name="EnginePreload",
    )
    thread.start()
    return thread


def _preload_engine_worker() -> None:
    """子线程导入工具层与引擎

    - utils 先落位发信号，导入失败也放行，交主线程兜底重导
    - 引擎预热按清单逐份走，一份失败不拦其余
    """
    try:
        importlib.import_module("utils")
    except Exception as e:  # noqa: BLE001  预热失败交主线程兜底重导
        _WARM_FAULTS.append(f"工具层预热未成：{describe(e)}")
    finally:
        _UTILS_READY.set()
    try:
        from exceptions import AdapterImportError
        from services.adapter_manifest import check_entry_scope, load_adapter_manifests

        for manifest in load_adapter_manifests().values():
            try:
                check_entry_scope(manifest.platform, manifest.entry)
                entry = importlib.import_module(manifest.entry)
                entry.parts().engine_preload()
            except AdapterImportError as e:
                # 该异常没有消息体，describe 只会写出类名
                _WARM_FAULTS.append(
                    f"平台 {manifest.platform} 的适配器预热未成：不许引 {e.target}（{e.where}）"
                )
            except Exception as e:  # noqa: BLE001  单份缺件交主线程兜底重导
                _WARM_FAULTS.append(
                    f"平台 {manifest.platform} 的适配器预热未成：{describe(e)}"
                )
    except Exception as e:  # noqa: BLE001  预热失败交主线程兜底重导
        _WARM_FAULTS.append(f"适配器预热准备未成：{describe(e)}")


def _wait_preload(thread: threading.Thread) -> None:
    """泵着等预热线程收尾

    - 等待期秒表照常逐秒走
    """
    while thread.is_alive():
        thread.join(_JOIN_PUMP_S)
        _pump()
    _pump()


def _pump_imports() -> threading.Thread:
    """分步导入装配链并在步间泵事件

    - utils 与引擎交后台线程，主线程泵到 utils 落位才续导 GUI 链
    - GUI 链与 aiogram 预热并行
    - 引擎预热可重复调用
    """
    preload = _preload_engine_async()
    while not _UTILS_READY.is_set():
        _UTILS_READY.wait(_JOIN_PUMP_S)
        _pump()

    # 拆步顺序与机器人入口的顶层导入对齐
    for name in _GUI_MODULES:
        importlib.import_module(name)
        _pump()
    importlib.import_module("bot._managers")
    _pump()
    return preload


def main() -> int:
    """引导入口

    - 资格判定与主程序装配全程套最后兜底
    - 兜底走系统原生弹窗
    """
    try:
        return _guide()
    except Exception as e:
        # 这一步界面库与主程序都可能正是坏掉的那个，兜底只走系统原生弹窗
        _pop_crash(e)
        return 1


def _pop_crash(exc: Exception) -> None:
    """把启动炸点报给人看

    - 带类名与消息那一行，调用链不上屏
    """
    from skin.messages import MiscMessage
    from skin.theme import WINDOW

    show_error(WINDOW.title, MiscMessage.STARTUP_CRASH.format(detail=describe(exc)))


def _guide() -> int:
    """启动引导

    - 完成资格判定后，持锁进程才导入主程序
    - 须先写入身份码环境变量，再导入路径常量
    - 导入主程序前先弹提示卡
    """
    code = _handle(_acquire_slot())
    if code is not None:
        return code

    from ui import show_launch_wait

    from ._warmup import start_warmup

    t0 = time.monotonic()

    # 主程序导入完成前有无窗空白期，提示卡垫住这段
    wait = show_launch_wait(get_profile())

    def dismiss_wait() -> None:
        """收起提示卡"""
        wait.close()

    def on_ready() -> None:
        """主窗就绪

        - 收起提示卡并预热字节码
        """
        dismiss_wait()
        start_warmup()

    try:
        # 导入段也落在收口之内：这里炸了卡片得先收掉再报人
        preload = _pump_imports()
        _wait_preload(preload)
        from bot import Main

        return Main(
            on_ready=on_ready,
            close_wait=dismiss_wait,
            t0=t0,
            warm_faults=tuple(_WARM_FAULTS),
        ).main()
    finally:
        wait.close()
