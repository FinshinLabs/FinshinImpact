"""GUI 中介者

- GUI 与 Bot 的通信协议
- 信号按流向分组声明
- 跨线程屏障与关闭竞态协调用的信号与事件
"""

import threading

from PySide6.QtCore import QObject

from ._signal import SafeSignal


class _GUIBridge(QObject):
    """GUI 与 Bot 通信桥梁"""

    # GUI → Bot：配置事件与关闭指令
    config_source = SafeSignal(object)  # 单类保存或复验请求
    config_source_done = SafeSignal(
        str, bool, object, object
    )  # 单类结果：(来源, 是否通过, 字段错误, 检测记录)
    config_sources_verified = SafeSignal(object)  # 向导完成时有写盘才交本场检测记录
    config_finish = SafeSignal()  # 关闭面板前做完待重启与待派发
    config_finished = SafeSignal(bool)  # 待办全部成功才放行关窗
    config_abort = SafeSignal()  # 中止在途校验，内存按盘上值重载、不写盘
    request_shutdown = SafeSignal()  # 退出确认后发，Bot 停服务并清理放行
    request_shutdown_cancel = SafeSignal()  # 确认框取消，Bot 复位关闭状态
    file_committed = SafeSignal(
        str, str, str, object, object
    )  # 文件正文当场定稿：(正文, 所选栏名, 来源, 配置项, 模板根)
    file_template_reviewed = SafeSignal(
        str, object, object
    )  # 已看过当前模板但保留原文件：(来源, 配置项, 模板根)
    file_reviews_finished = SafeSignal()  # 启动文件复核队列已清空

    # Bot → GUI：状态广播与弹窗调度
    config_ready_changed = SafeSignal(
        bool
    )  # 就绪态变更：True 验证通过，False 加载中或重验中
    service_restarting = SafeSignal(
        bool
    )  # 引擎重启进行中：True 起窗 False 收窗，跳过重启不发这一路
    verify_progress = SafeSignal(
        object
    )  # 校验进度帧，渲染校验表格窗：rows 整表 / id 单行
    request_force_setup = SafeSignal(
        object
    )  # 呼出强制配置向导并标红出错字段：{配置键: 错误文案}
    request_notice = SafeSignal(
        str, bool
    )  # 弹通知窗，致命确认后直退：(展示文案，是否致命)
    request_file_update = SafeSignal(
        str, object, object
    )  # 内置模板有更新：(来源, 配置项, 模板根)
    request_file_resolve = SafeSignal(
        str, str, str, str, str, object, object
    )  # 两份正文不一致：(旧, 新, 旧栏名, 新栏名, 来源, 配置项, 模板根)
    request_file_applied = SafeSignal(str)  # 文件已生效，加粗弹窗：展示文案
    startup_ready = SafeSignal()  # 启动复核与配置应用均已完成

    # GUI → GUI：退出入口
    request_exit = SafeSignal(
        object
    )  # 向导退出按钮/主窗关闭：只弹确认框，未确认不触 Bot

    # Bot 清理完毕，放行 GUI 关闭
    shutdown_completed_event = threading.Event()

    # 关闭流程进行中，阻止强制配置弹窗被打开
    _is_shutdown_pending: bool = False

    def is_shutdown_pending(self) -> bool:
        """查询关闭流程是否进行中"""
        return self._is_shutdown_pending

    def set_shutdown_pending(self, pending: bool) -> None:
        """标记或解除关闭流程"""
        self._is_shutdown_pending = pending


gui_bridge = _GUIBridge()  # 全局单例实例化
