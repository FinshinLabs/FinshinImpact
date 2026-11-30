"""全局杂项文案

- 全局杂项文案类
- 工具栏按钮键与按钮表
"""

from enum import StrEnum


class ToolbarKey(StrEnum):
    """工具栏按钮键

    - 成员值即按钮键，工具栏表与控制器共用
    """

    SETTINGS = "settings"
    DIAGNOSE = "diagnose"
    LOG = "log"
    RELEASE_NOTES = "release_notes"
    CLEAR = "clear"
    SHUTDOWN = "shutdown"


class MiscMessage:
    """全局杂项文案

    - 跨窗口的零散话术与工具栏按钮表
    """

    # 用：bot/_main.py 启动失败那两弹窗的正文，调用链另落调试日志
    STARTUP_FAIL_HINT = "程序启动失败，完整调用链已写入调试日志\n{detail}"

    # 用：bootstrap 引导层最后兜底的原生弹窗正文，日志器还没挂上，屏幕是唯一出口
    STARTUP_CRASH = "程序启动失败，运行库或包文件可能不完整\n{detail}"

    # 用：bot/error_guard.py 与界面控制器包的报错正文
    GUARD_EXEC_ERROR = "执行 [{name}] 时发生错误"
    OPEN_LOGS_FAIL = "打开日志目录失败"
    UNKNOWN_ERROR = "发生未知错误"

    # 功能入口名：工具栏按钮与它打开的窗口标题共用一词
    ENTRY_SETTINGS = "修改配置"
    ENTRY_DIAGNOSE = "网络诊断"
    ENTRY_NOTES = "版本变化"

    # 只作按钮文案，不挂窗口标题
    BTN_EDIT = "编辑"
    BTN_CLEAR = "清空仪表盘"
    BTN_LOG = "查看日志"
    BTN_SHUTDOWN = "关闭机器人"

    # 用：bootstrap 单实例冲突弹窗
    ALREADY_RUNNING = "机器人已在运行，请勿重复启动"

    # 用：ui/_dialogs/_file 模板对账判不出未改动时的一键覆盖弹窗正文
    FILE_OUTDATED = (
        "内置模板已更新，本次没有替换\n"
        "点「{button}」可直接换新\n"
        "或自行打开{label}文件对照修改"
    )

    # 用：ui/_dialogs/_file 一键覆盖失败时弹窗
    FILE_APPLY_FAIL = "{label}文件覆盖失败，文件可能被占用或没有写入权限"

    # 用：ui/_windows/_assembly.py 主窗口工具栏（文案, 按钮键），顺序即排布顺序
    TOOLBAR_BUTTONS: list[tuple[str, ToolbarKey]] = [
        (ENTRY_SETTINGS, ToolbarKey.SETTINGS),
        (ENTRY_DIAGNOSE, ToolbarKey.DIAGNOSE),
        (BTN_LOG, ToolbarKey.LOG),
        (ENTRY_NOTES, ToolbarKey.RELEASE_NOTES),
        (BTN_CLEAR, ToolbarKey.CLEAR),
        (BTN_SHUTDOWN, ToolbarKey.SHUTDOWN),  # 该按钮应被隐藏
    ]
