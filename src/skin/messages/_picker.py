"""选 bot 窗口文案"""

from ._misc import MiscMessage


class PickerMessage:
    """选 bot 窗口文案

    - 引导期实例选择、新建、编辑与删除的全部话术
    - 成员前缀即子窗归属，跨窗共用的表单归 FORM_、按钮归 BTN_
    """

    # 用：ui._guide 选择窗、启动提示卡与引导期弹窗标题
    TITLE = "选择机器人"
    HINT = "选择要启动的机器人，或新建一个"
    DELETE_CONFIRM = "确定删除实例 {label}？\n该实例的配置与数据一并删除，无法撤销"
    DELETE_FAIL = "删除失败，文件可能正被占用\n请先关闭该实例的运行窗口后重试"

    # 用：ui._guide._picker 实例在跑时编辑、删除与插件设置的拦截提示
    RUNNING = "该实例正在运行\n请先关闭该实例的运行窗口后再操作"

    # 用：bootstrap._slot 引导锁被占弹窗
    BUSY = "已有一个选择窗口在打开，请在该窗口操作"

    # 用：ui._guide._launch 启动提示卡正文
    LAUNCHING = "正在启动 {label}…"

    # 用：ui._guide._launch 提示卡正计时行
    LAUNCHING_ELAPSED = "已装载 {sec} 秒，就绪后自动进入主窗口"

    # 用：ui._guide._picker 窗底部按钮行
    BTN_NEW = "新建"
    BTN_EDIT = MiscMessage.BTN_EDIT
    BTN_DELETE = "删除"
    BTN_START = "启动"
    BTN_PLUGINS = "插件设置"
    BTN_SYNC = "环境维护 ▾"
    BTN_OK = "确定"

    # 用：ui._guide._form 新建与编辑共用的表单
    FORM_REMARK_LABEL = "备注名（可选）"
    FORM_OWNER_LABEL = "主人 id（可选）"
    FORM_CREDENTIAL_MISSING = (
        "取不到该平台的凭证说明\n先打开平台组件确认适配器装好，再重新打开本窗"
    )
    FORM_SAVE_FAIL = "实例信息没能保存\n文件可能正被占用，请关闭占用它的程序后重试"

    # 用：ui._guide._form 新建窗
    NEW_TITLE = "新建机器人"
    NEW_PLATFORM_LABEL = "平台"
    NEW_PLATFORM_PLACEHOLDER = "请选择平台"
    NEW_NEED_PLATFORM = "请先选择平台"

    # 用：ui._guide._form 平台下拉项的显示名，按平台码取，没登记的显平台码
    PLATFORM_NAMES = {"tg": "Telegram", "qq": "QQ"}
    NEW_NEED_ADAPTER = "本机还没有可用的平台\n先打开平台组件装一个适配器，再回来选平台"

    # 用：ui._guide._form 编辑窗
    EDIT_TITLE = "编辑机器人"
    EDIT_PLATFORM_UNKNOWN = "该实例的平台无法识别\n可能不是本程序创建的实例"
    EDIT_CODE_FIXED = "身份码不能变"
