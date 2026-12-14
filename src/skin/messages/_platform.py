"""平台组件面板文案"""


class PlatformMessage:
    """组件读数与装卸文案"""

    # 用：ui._guide._platform_flow 装卸窗口标题
    TITLE = "平台组件"
    INSTALL_TITLE = "组件安装"

    # 用：ui._primitives._search_list 分组与筛选
    HEAD_LOCAL = "已装"
    HEAD_ONLINE = "未装"
    ALL = "全部"

    # 用：ui._guide._platform 与 ui._guide._panel 名称搜索列
    NAME = "名称"

    # 用：ui._guide._platform 版本搜索列与输入提示
    LABEL_VERSION = "版本"
    SEARCH_PLACEHOLDER = "搜索名称或版本"

    # 用：ui._guide._catalog_dialog 与 ui._primitives._search_list 默认空结果提示
    SEARCH_EMPTY = "没有匹配的组件"
    EMPTY_LOCAL = "暂无已装组件，请切换到未装查看"

    # 用：ui._guide._platform_text 组件来源四档
    SOURCE_TREE_INSTALLED = "本机源码仓（已装进环境）"
    SOURCE_TREE_ONLY = "本机源码仓（还没装进环境）"
    SOURCE_NONE = "本机没有"
    LOCAL_INSTALLED = "本机已装"

    # 用：ui._guide._platform_text 取件来路三档
    ORIGIN_WHEEL = "本机已下载的件 {version}"
    ORIGIN_CATALOG = "在线目录 {version}"
    ORIGIN_TREE = "源码仓"

    # 用：ui._guide._platform_block 适配器行的栏名
    LABEL_SOURCE = "来源"
    LABEL_ORIGIN = "来路"
    LABEL_DEPS = "接口包要求"

    # 用：ui._guide._platform_text 组件行首的发行件名
    NAME_SDK = "接口包 {name}"
    NAME_ADAPTER = "适配器 {name}"

    # 用：ui._guide._platform_text 版本三格
    LOCAL_VERSION = "本机"
    AVAILABLE = "发布最高 {version}"
    COMPATIBLE = "兼容最高 {version}"
    LINE_ABSENT = "未安装"
    UNMATCHED = "无匹配"
    SOURCE = "源码"

    # 用：services.env_setup.platform_state 源码接管时的安装限制
    SOURCE_PLUGIN = "正在使用源码插件，不能安装发行版"
    SOURCE_TREE_TAKEN = "源码仓已接管这只适配器，不能安装发行版"

    # 用：ui._guide._panel 已装插件未加载的原因
    UNLOADED = "已装但未加载：{reason}"
    NOT_LOADED = "未读到有效的插件声明"

    # 用：services.env_setup.platform_state 接口包要求行五态，行首已有「接口包要求」标签
    REQUIRES_NONE = "未声明"
    REQUIRES_NO_SDK = "{requires}，接口包没装上"
    REQUIRES_MET = "{requires}，本机接口包 {actual} 已满足"
    REQUIRES_GAP = "{requires}，本机接口包 {actual} 未满足"
    REQUIRES_UNREADABLE = "声明的版本串读不懂"

    # 用：services.env_setup.platform_state 逐版安装限制
    NEED_SDK_INSTALL = "接口包没装上，重开会补装"
    NEED_SDK_UPDATE = "请先升级接口包，再安装此组件"
    SDK_TOO_NEW = "接口包已超过支持范围，请等待组件更新"
    INCOMPLETE = "资料不足，无法确认接口包要求"
    INVALID_VERSION = "版本格式异常，无法判断兼容性"
    NO_MATCH = "没有匹配的版本，请查看其他版本的要求"

    # 用：ui._guide._platform_text 行内安装与更新按钮
    BTN_INSTALL = "安装"
    BTN_APPLY = "更新"

    # 用：ui._guide._platform_block 组件行的版本窗入口
    BTN_OTHER_VERSIONS = "其他版本"

    # 用：ui._guide._versions_dialog 窗名、缺少发布说明与等待提示
    VERSIONS_TITLE = BTN_OTHER_VERSIONS
    MISSING_NOTES = "这一版暂无发布说明"
    WAIT_VERSIONS = "正在取在线版本…"

    # 用：ui._primitives._versions_dialog 底栏安装按钮
    BTN_INSTALL_THIS = BTN_INSTALL + " {version}"
    BTN_CANNOT_INSTALL = "不可安装"

    # 用：ui._guide._versions_task 读取在线版本失败提示
    VERSIONS_FETCH_FAILED = "在线版本读不到\n{reason}"

    # 用：ui._guide._platform_text.version_state_text 版本列表状态
    VERSION_CURRENT = "当前使用"
    VERSION_LOCAL = "本地有"
    VERSION_NETWORK = "从网络安装"

    # 用：ui._guide._platform 一键更新按钮
    BTN_UPDATE_ALL = "一键更新"

    # 用：ui._guide._catalog_dialog 目录拒收与等待提示
    REJECTS_HEAD = "目录里被拒的条目"
    WAIT_CATALOG = "正在等在线目录…已过 {seconds} 秒"

    # 用：ui._guide._platform_flow 装卸的进度窗标题
    WAIT_INSTALL = "正在装 {items}…"
    WAIT_REMOVE = "正在卸 {name}…"

    # 用：services.env_setup._wheel_install 装完复核版本对不上
    APPLY_MISMATCH = "{name} 装完读到 {found}，不是要装的 {wanted}"

    # 用：services.env_setup.platform_apply 这一版要的接口包本机不满足
    INSTALL_SDK_GAP = "{name} {version} 要接口包 {requires}，本机是 {actual}"
    INSTALL_SDK_ABSENT = "{name} {version} 要接口包 {requires}，本机缺接口包"

    # 用：ui._guide._catalog_task 目录读不出时的那一行状态
    FETCH_FAILED = "在线目录读不到\n{reason}"

    # 用：ui._guide._platform_flow 装完后的结果文案
    INSTALL_DONE = "{items} 已装好"
    INSTALL_PART_FAIL = "有件没装成\n{notes}"
    INSTALL_BLANK = "未报出原因"

    # 用：ui._guide._platform_block 已装包那一行的卸载按钮
    BTN_UNINSTALL = "卸载"

    # 用：ui._guide._platform_flow 卸载前的确认与拦路文案
    UNINSTALL_ASK = (
        "确定要卸掉 {platform} 平台的适配器吗？\n\n其他平台的适配器与插件不受影响"
    )
    UNINSTALL_BLOCKED = "{platform} 平台还有 {count} 个实例\n先把实例删掉再卸适配器"
    UNINSTALL_DONE = "{platform} 平台的适配器已卸掉"

    # 用：services.env_setup.deps_install 逐只点名的卸不掉那句
    REMOVE_FAILED = "{name} 没卸掉"
