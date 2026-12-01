"""主程序装配

- 建 GUI 与控制器，接通信号总线
- 起后台事件循环托管服务，退出时统一清理资源
"""

import asyncio
import threading
import time
from collections.abc import Callable
from concurrent.futures import Future
from functools import partial
from typing import cast

from exceptions import (
    AdapterError,
    AdapterMissingError,
    AdapterNotInstalledError,
    AdapterOutOfDateError,
    describe_error,
)
from finshin_sdk.domain.config import ConfigRef
from skin.messages import (
    CheckMessage,
    MiscMessage,
    ToolbarKey,
)
from skin.theme import WINDOW
from system.native_dialog import describe
from system.profile_env import get_profile
from ui import (
    BaseController,
    BotGUI,
    SettingsController,
    ShutdownController,
    create_gui,
    ensure_app,
    gui_bridge,
    open_platform_dialog,
    show_popup,
)
from utils.check import bind_diagnose
from utils.lifecycle import shutdown_all
from utils.logger import get_logger
from utils.paths import PLATFORM

from ._adapter_host import parts_for
from ._managers import BotManager
from ._plugin_hosts import bind_plugin_hosts

# 退出清理
_LOOP_JOIN_TIMEOUT = 5  # 等事件循环线程退出最多 5 秒


class Main:
    """Bot 主程序"""

    def __init__(
        self,
        on_ready: Callable[[], None] | None = None,
        close_wait: Callable[[], None] | None = None,
        t0: float | None = None,
        warm_faults: tuple[str, ...] = (),
    ) -> None:
        self.logger = get_logger("Main")
        for fault in warm_faults:
            # 引导段还没 logger，那几行只能现在补落
            self.logger.debug(fault)
        self._on_ready = on_ready
        self._close_wait = close_wait
        self._t0 = t0 if t0 is not None else time.monotonic()
        self._loop = asyncio.new_event_loop()
        self._manager = BotManager(self._loop)
        self._bot_task: Future | None = None  # 跨线程完成句柄，非 asyncio 任务
        self._loop_thread: threading.Thread | None = None

    def main(self) -> int:
        """装配主窗与后台服务并进入事件循环"""
        try:
            # 实例锁由引导层统一抢占
            app = ensure_app()

            platform_parts = parts_for(PLATFORM)

            # 引擎重依赖已由引导层后台线程预热，此处命中模块缓存
            platform_parts.engine_preload()

            # 诊断编排归本体，凭证探测与预热句在这件适配器实例里取
            window, instances = create_gui(bind_diagnose(platform_parts))

            # 多实例任务栏区分：标题带身份码，无身份码维持原标题
            profile = get_profile()
            if profile:
                window.setWindowTitle(f"{WINDOW.title} - {profile}")
            self._wire_signals(window, instances)

            # 配置来源清单拼装会在装配前导入插件模块，注入件得先绑上
            bind_plugin_hosts()

            loop_thread = threading.Thread(
                target=self._loop.run_forever,
                daemon=True,
                name="AsyncioLoop",
            )
            loop_thread.start()
            self._loop_thread = loop_thread

            # 启动 Manager：threadsafe 入口会唤醒 selector，裸 create_task 叫不醒
            self._bot_task = asyncio.run_coroutine_threadsafe(
                self._manager.start(), self._loop
            )
            self.logger.info("调度器启动完成")

            return app.exec()

        except AdapterError as e:
            return self._report_adapter_failure(e)
        except Exception as e:
            self.logger.send_error("程序启动异常", e)
            self._pop_failure(MiscMessage.STARTUP_FAIL_HINT.format(detail=describe(e)))
            return 1
        finally:
            self._cleanup()

    def _report_adapter_failure(self, exc: AdapterError) -> int:
        """适配器取件失败上报

        - 缺件、没进环境与版本不符三类另开平台组件面板
        """
        detail = describe_error(exc)
        self.logger.send_error(f"程序启动异常：{detail}", exc)

        # 取件排在 GUI 之前，这句只能自己弹窗，主窗的兜底还没挂上
        self._pop_failure(detail)

        # 缺件、没进环境与版本不符的出路都在面板里，被拒装还得人工换件
        if isinstance(
            exc,
            (AdapterMissingError, AdapterNotInstalledError, AdapterOutOfDateError),
        ):
            open_platform_dialog()
        return 1

    def _pop_failure(self, body: str) -> None:
        """报错上屏

        - 先收起引导提示卡，再弹报错窗
        """
        self._pop_wait()
        show_popup(WINDOW.title, body)

    def _wire_signals(
        self, window: BotGUI, instances: dict[ToolbarKey, BaseController]
    ) -> None:
        """接通总线信号到 GUI 与 Manager"""
        settings_controller = cast(SettingsController, instances[ToolbarKey.SETTINGS])
        shutdown_controller = cast(ShutdownController, instances[ToolbarKey.SHUTDOWN])
        window.set_shutdown_handler(shutdown_controller.shutdown_now)

        # 强制配置信号：投递到 GUI 线程，呼出 SETUP 面板
        gui_bridge.request_force_setup.connect(
            settings_controller.show_setup_dialog, "强制配置", queued=True
        )

        # 单类保存信号：请求带来源与候选值，结果由控制器自收
        gui_bridge.config_source.connect(self._manager.on_config_source, "单类保存")
        gui_bridge.config_sources_verified.connect(
            self._manager.on_config_sources_verified, "向导检测记录"
        )

        gui_bridge.config_finish.connect(self._manager.on_config_finish, "关闭配置面板")

        # 取消校验信号：中止在途校验并回退候选
        gui_bridge.config_abort.connect(self._manager.on_config_abort, "取消校验")

        # 关闭请求信号：Manager 层统一处理服务停止与清理放行
        gui_bridge.request_shutdown.connect(
            self._manager.on_shutdown_request, "关闭唤醒"
        )

        # 取消关闭信号：Manager 复位，恢复响应配置事件
        gui_bridge.request_shutdown_cancel.connect(
            self._manager.on_shutdown_cancelled, "取消关闭"
        )

        # 通知弹窗：(文案, 是否致命) Queued 投递到 GUI 线程，致命确认后直退
        gui_bridge.request_notice.connect(window.show_notice, "通知弹窗", queued=True)

        gui_bridge.file_committed.connect(
            self._manager.on_file_committed, "文件落盘", queued=True
        )
        gui_bridge.file_template_reviewed.connect(
            self._manager.on_file_template_reviewed, "模板已查看", queued=True
        )
        gui_bridge.file_reviews_finished.connect(
            self._manager.on_file_reviews_finished, "文件复核完成", queued=True
        )
        gui_bridge.startup_ready.connect(
            partial(self._startup_ready, window), "启动完成", queued=True
        )

        # 模板更新与正文复核进主窗队列，弹窗前先收启动提示卡
        gui_bridge.request_file_update.connect(
            partial(self._show_file_update, window), "模板复核", queued=True
        )
        gui_bridge.request_file_resolve.connect(
            partial(self._show_file_resolve, window), "正文复核", queued=True
        )

        # 文件已生效：只报所选正文，不额外承诺清历史或清记录
        gui_bridge.request_file_applied.connect(
            partial(window.show_notice), "文件已生效", queued=True
        )

        # 向导内"退出程序"按钮：携带向导窗口，确认框以其为父级
        gui_bridge.request_exit.connect(
            shutdown_controller.request_exit_from, "弹窗退出"
        )

    def _show_file_update(
        self, window: BotGUI, source: str, item: ConfigRef, root: object
    ) -> None:
        """模板复核入队，先收启动提示卡"""
        self._pop_wait()
        window.show_file_update(source, item, root)

    def _show_file_resolve(
        self,
        window: BotGUI,
        old: str,
        new: str,
        old_label: str,
        new_label: str,
        source: str,
        item: ConfigRef,
        root: object,
    ) -> None:
        """正文复核入队，先收启动提示卡"""
        self._pop_wait()
        window.show_file_resolve(old, new, old_label, new_label, source, item, root)

    def _pop_wait(self) -> None:
        """收起引导提示卡

        - 复核窗在启动完成前弹出，卡片置顶会压住它
        """
        if self._close_wait is not None:
            self._close_wait()

    def _startup_ready(self, window: BotGUI) -> None:
        """启动复核结束后显示主窗"""
        window.show()
        window.raise_()
        window.activateWindow()
        if self._on_ready is not None:
            self._on_ready()
        self.logger.info(
            CheckMessage.READY_COST.format(cost=time.monotonic() - self._t0)
        )
        self.logger.debug("GUI 加载完成")

    def _cleanup(self) -> None:
        """统一清理资源

        - 停服务、清生命周期注册表、关事件循环
        """
        self._manager.stop_service()

        # 清理失败项以列表返回，由本层记录
        for item in shutdown_all():
            self.logger.error(f"清理失败: {item}")

        # close 拒绝 running 循环：先投递 stop，join 确认退出后再关
        if self._loop.is_running():
            self._loop.call_soon_threadsafe(self._loop.stop)
        if self._loop_thread and self._loop_thread.is_alive():
            self._loop_thread.join(timeout=_LOOP_JOIN_TIMEOUT)
            if self._loop_thread.is_alive():
                self.logger.info(
                    f"事件循环线程未在 {_LOOP_JOIN_TIMEOUT} 秒内退出，跳过关闭"
                )
        if not self._loop.is_closed() and not self._loop.is_running():
            self._loop.close()

        self.logger.debug("资源已清理")
