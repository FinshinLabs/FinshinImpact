"""弹窗装配文案"""

from ._misc import MiscMessage


class DialogMessage:
    """弹窗装配文案

    - 各弹窗的标题、按钮与提示语
    - 成员以所属弹窗子域为前缀，表格状态符号归 MARK_ 段
    """

    # 用：skin/theme/_settings.py 配置编辑弹窗的文案字段
    SETUP_TITLE = MiscMessage.ENTRY_SETTINGS
    SETUP_TIP = "检测到配置有误，请在带 ⚠ 的标签页，修正标题标红的出错字段"
    SETUP_VERIFIED_OK = "新配置已生效"
    SETUP_ALL_PASSED = '全部检测通过，点 "完成" 生效，或继续修改其他来源'
    SETUP_RECHECK_OK = "没改动，只重验了一遍"
    SETUP_RESET = "恢复默认"
    SETUP_RESET_ICON = "↺"
    SETUP_SAVE_SOURCE = "保存本类"
    SETUP_SOURCE_SAVED = "本类配置已保存"
    SETUP_DISCARD = "放弃改动"

    # 用：保存与关闭流程直读的提示
    SETTINGS_SIGNAL_SOURCE_DONE = "单类保存结果"
    SETTINGS_SIGNAL_FINISH = "配置待办完成"
    SETUP_NO_CHANGE = "这一类没有改动"
    SETUP_DISCARDED = "已放弃改动，配置已恢复为上次保存的值"
    SETUP_UNSAVED = "还有 {n} 类改了没存：\n{groups}"
    SETUP_EXIT_UNFINISHED = "配置未完成，下次启动会再进向导"
    SETUP_EXIT_UNSAVED = "改动未保存，退出即丢弃"
    BTN_RETURN = "返回"
    BTN_DISCARD = "丢弃"

    # 用：文件型配置项入口行、预览窗与正文编辑窗
    SETUP_FILE_PREVIEW_TITLE = "{label}预览"
    SETUP_FILE_PREVIEW = "预览"
    SETUP_FILE_EDIT = MiscMessage.BTN_EDIT
    SETUP_FILE_OPEN_FILE = "本地文件"
    SETUP_FILE_OPEN_FILE_TIP = (
        "已打开{label}所在目录\n请修改 {name} 后点「{button}」读入新内容"
    )
    SETUP_FILE_OPEN_DIR_FAIL = "打开{label}目录失败"
    SETUP_FILE_CREATE_FAIL = "无法创建{label}文件，检查目录是否可写"
    SETUP_FILE_READ_FAIL = "{label}文件无法读取，检查内容与权限"
    SETUP_FILE_EDITOR_TITLE = "{label}编辑"
    SETUP_FILE_EDITOR_TIP = "确认后先比对内容，选定一份才会写入本地文件"
    SETUP_FILE_USE_TEMPLATE = "从模板读取"
    SETUP_FILE_NO_TEMPLATE = "内置模板无法读取"
    SETUP_FILE_NO_CHANGE = "内容未改动"

    # 用：文件型配置项正文拍板窗
    SETUP_FILE_RESOLVE_TITLE = "{label}有变化"
    SETUP_FILE_RESOLVE_TEXT = "两份正文不同，选一份继续"
    SETUP_FILE_RESOLVE_USE = "用这份"
    SETUP_FILE_RESOLVE_BACK = "再看看"
    SETUP_FILE_RESOLVE_CONFIRM_TEXT = "确认选用「{label}」？"
    SETUP_FILE_RESOLVE_SAME = "内容与当前生效一致，未作改动"
    SETUP_FILE_RESOLVE_SKIP = "…… 未改动 {n} 行"
    SETUP_FILE_RESOLVE_EXPAND = "展开未改动"
    SETUP_FILE_RESOLVE_COLLAPSE = "收起未改动"

    # 用：拍板窗栏名，兼作「已生效」提示里的来源词
    SETUP_FILE_LABEL_SAVED = "上次生效"
    SETUP_FILE_LABEL_ACTIVE = "当前生效"
    SETUP_FILE_LABEL_FILE = "文件内容"
    SETUP_FILE_LABEL_EDITED = "面板内容"
    SETUP_FILE_LABEL_TEMPLATE = "内置模板"

    # 用：文件型配置项落盘后的「已生效」提示
    FILE_APPLIED = "内容已生效\n采用：{label}"

    # 用：启动复核攒到最后的汇总，{lines} 一行一项「字段名：来源」
    FILES_APPLIED = "内容已生效\n{lines}"

    # 用：主窗弹窗与引导期选窗共用的按钮字段
    BTN_CANCEL = "取消"
    BTN_CLOSE = "关闭"
    BTN_SAVE = "保存"
    BTN_EXIT = "退出程序"
    BTN_DONE = "完成"
    BTN_CLOSE_PANEL = "关闭面板"
    BTN_CONFIRM = "确认"
    BTN_VALIDATING = "校验中..."

    # 用：skin/theme/_dialogs.py 退出拦截弹窗的文案字段
    SHUTDOWN_TITLE = "确认退出"
    SHUTDOWN_MSG = "确定要关闭机器人并退出程序吗？"

    # 用：通知弹窗的文案字段，主题令牌与引导期弹窗两侧都取这一份
    NOTICE_TITLE = "提示"
    NOTICE_OK = BTN_CONFIRM
    NOTICE_FATAL_TITLE = "致命错误"
    NOTICE_FATAL_HEAD = "程序遇到无法恢复的错误，即将退出"
    NOTICE_FATAL_OK = "确认并退出"

    # 用：ui._guide._popup 二次确认窗的两只按钮
    CONFIRM_YES = "是"
    CONFIRM_NO = "否"

    # 用：skin/theme/_dialogs.py 文件模板对账弹窗的文案字段
    FILE_APPLY = "用内置模板覆盖"
    FILE_KEEP = "保留当前文件"

    # 用：skin/theme/_dialogs.py 版本变化弹窗的文案字段
    RELEASE_NOTES_TITLE = MiscMessage.ENTRY_NOTES
    RELEASE_NOTES_LOADING = "正在拉取发布内容..."
    RELEASE_NOTES_READY = "已取到 {count} 个版本的发布说明"

    # 用：skin/theme/_dialogs.py 忙碌等待弹窗的文案字段
    WAIT_TITLE = "请稍候"

    # 用：skin/theme/_dialogs.py 检查进度窗的校验轮字段
    CHECK_VERIFY_TITLE = "连通性校验"
    CHECK_VERIFY_HEAD = "正在校验连通性..."
    CHECK_VERIFY_HEAD_PASS = "连通性校验通过"
    CHECK_VERIFY_HEAD_FAIL = "连通性校验未通过"

    # 用：skin/theme/_dialogs.py 检查进度窗的诊断轮字段
    CHECK_DIAG_TITLE = MiscMessage.ENTRY_DIAGNOSE
    CHECK_DIAG_HEAD = "正在网络诊断..."
    CHECK_DIAG_HEAD_PASS = "网络诊断完成"
    CHECK_DIAG_HEAD_FAIL = "网络诊断未通过"

    # 用：skin/theme/_dialogs.py 检查进度窗的来源检测轮字段
    CHECK_PROBE_TITLE = "来源检测"
    CHECK_PROBE_HEAD = "正在检测该来源..."
    CHECK_PROBE_HEAD_PASS = "来源检测通过"
    CHECK_PROBE_HEAD_FAIL = "来源检测未通过"

    # 用：skin/theme/_dialogs.py 诊断窗与校验窗共用基类的符号字段
    MARK_PENDING = "•"
    MARK_CHECKING = "…"
    MARK_OK = "✓"
    MARK_SKIP = "✓"  # 跳过行同样绿勾，详情文字区分
    MARK_FAIL = "✗"

    # 用：skin/theme/_dialogs.py 配置变更二次确认弹窗的文案字段
    CHANGE_TITLE = "确认变更"
    CHANGE_TIP = "以下配置将被修改，确认保存？"
    CHANGE_COL_KEY = "配置项"
    CHANGE_COL_ORI = "原配置"
    CHANGE_COL_MOD = "新配置"
    CHANGE_RETURN = "返回修改"
    CHANGE_CONFIRM = "确认保存"

    # 用：skin/theme/_dialogs.py 断连计时弹窗的文案字段
    LINK_TITLE = "网络重连中"
    LINK_HEAD = "链路已断开，正在等待恢复"
    LINK_ELAPSED = "已断线 {timer}"
    LINK_RETRIES = "已尝试重连 {n} 次"
    LINK_MUTE = "本次不提示"
