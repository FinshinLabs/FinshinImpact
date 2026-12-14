"""插件设置面板文案"""

from ._dialog import DialogMessage
from ._platform import PlatformMessage


class PluginMessage:
    """插件设置面板文案

    - 面板标题、插件行文案、保存结算与缺库提示的全部话术
    """

    # 用：ui._guide._panel 窗口标题
    TITLE = "插件设置（实例：{code}）"

    # 用：ui._guide._panel 随包行勾选位替代文字
    ROW_BUNDLED = "必选"

    # 用：ui._guide._panel 命令被抢行的勾选位按钮与明细行
    BTN_CONFLICT = "冲突"

    # 用：ui._guide._panel 重名行的勾选位按钮
    BTN_DUP_NAME = "重名"
    CONFLICT_NAME = "插件名被 {claimant} 占用"
    CONFLICT_TAKEN = "/{cmd} 已被 {claimant} 占用"

    # 用：ui._guide._panel 行尾状态标签
    STATUS_INSTALLED = PlatformMessage.HEAD_LOCAL
    STATUS_MISSING = "缺 {count} 个库"
    STATUS_DEV_SKIP = "开发模式请手动安装"

    # 用：ui._guide._panel 行尾看命令按钮与明细行
    BTN_COMMAND = "命令"
    COMMAND_LINE = "/{cmd} {desc}"
    COMMAND_NONE = "这份插件没声明命令"

    # 用：ui._guide._panel 搜索行占位、筛选档与空命中提示
    SEARCH_PLACEHOLDER = "搜索插件名或命令名"
    SEARCH_SCOPE_CMD = "命令"
    EMPTY_LOCAL = "暂无已装插件，请切换到未装查看"
    SEARCH_EMPTY = "没有匹配的插件"

    # 用：ui._guide._panel 空身份码防呆
    PANEL_NEED_CODE = "打开插件面板需要实例身份码"

    # 用：ui._guide._startup 启动结算进度窗标题
    PROGRESS_RUNTIME = "正在结算插件依赖"

    # 用：services.env_setup.deps_install 同步两阶段提示行
    STAGE_COMPILE = "正在解析依赖闭包…"
    STAGE_SYNC = "正在重建环境…"

    # 用：ui._guide._startup 启动结算逐插件安装行
    STARTUP_INSTALL = "正在为 {name} 安装依赖…"

    # 用：ui._guide._startup 结算失败弹窗，_maintain 同引标题
    SETTLE_TITLE = "插件依赖结算"
    STARTUP_FAIL = "以下插件依赖安装失败，已自动禁用\n{plugins}\n失败项\n{items}\n下次启动会自动重试"

    # 用：ui._guide._panel 保存后补缺失败
    SAVE_FAIL = "以下依赖安装失败，本次选择已保存\n失败项\n{items}\n下次启动会自动重试"

    # 用：ui._guide._panel 底栏按钮行
    BTN_SAVE_START = "保存并启动"

    # 用：services.env_setup.subprocess_ops 换源重试行
    INDEX_RETRY = "换源重试（第 {try_count} 次）：{url}"
    INDEX_RETRY_NOTE = "上方报错无需处理，程序正在自动切换镜像源"

    # 用：services.env_setup.subprocess_ops 与 ui._guide._progress 心跳行协议标记（行首符，后跟空格）
    HEARTBEAT_MARK = "⏳"

    # 用：services.env_setup.subprocess_ops 无输出静默期心跳行（进度窗原位刷新）
    HEARTBEAT = HEARTBEAT_MARK + " 已等待 {seconds} 秒…"

    # 用：services.env_setup.subprocess_ops 子进程失败摘要行
    PROC_FAIL = "执行未成功：{reason}"
    PROC_FAIL_FALLBACK = "原因详见运行日志插件装卸记录"

    # 用：services.env_setup.subprocess_ops 依赖解析无解时替代原报错整段，换源也解决不了
    RESOLVE_FAIL = "要装的版本和本机已装的件互相矛盾，换源也装不上\n先卸掉冲突的旧件，或改选与本机相容的版本"

    # 用：ui._guide._progress 任务异常中止行
    TASK_FAIL = "任务异常中止，详情见运行日志"

    # 用：services.env_setup.assets 资源声明非法行
    ASSET_BAD = "资源声明非法，应为「模块名 资源名」两段：{asset}"

    # 用：services.env_setup.tools 下载件声明非法行
    TOOL_BAD = "下载件声明非法：{name}"

    # 用：services.env_setup.tools 逐件下载开始行
    TOOL_FETCH = "正在下载 {name}…"

    # 用：services.env_setup.tools 下载件指纹不符换源行
    TOOL_SHA = "下载件指纹不符，换下一源：{name}"

    # 用：services.env_setup.tools 下载件全部源取不回的行
    TOOL_FAIL = "下载件全部源取不回：{name}"

    # 用：services.env_setup.subprocess_ops 开发模式降级手动命令
    DEV_MANUAL = "开发模式请在虚拟环境下手动执行：\n{commands}"
    DEV_SYNC = "开发模式不支持同步依赖，请在虚拟环境手动操作"

    # 用：ui._guide._maintain 全局同步大警告
    SYNC_WARNING = (
        "确定要同步重建环境吗？\n已装的开发工具会保留，其余残留包会被移除，耗时较长"
    )

    # 用：services.env_setup.deps_manifest 保留清单里同一只库被钉了两个版本
    KEEP_CONFLICT = (
        "同一只库有两处钉了不同版本，按先读到的保留：{name}（留 {kept}，让 {skipped}）"
    )

    # 用：ui._guide._maintain 环境维护菜单与进度窗标题共用
    PROGRESS_SYNC = "同步重建环境"

    # 用：ui._guide._maintain 环境维护下拉三项，ui._guide._form 新建窗那颗钮同串
    MENU_PLATFORM = "管理平台组件"

    # 用：ui._guide._maintain 清缓存大警告
    CACHE_WARNING = (
        "确定要清空 uv 下载缓存吗？\n清空后下次装库或同步需重新联网下载，耗时较长"
    )

    # 用：ui._guide._maintain 环境维护菜单与进度窗标题共用
    PROGRESS_CACHE = "清理下载缓存"

    # 用：ui._guide._progress 进度窗底栏按钮两态
    BTN_RUNNING = "进行中…"
    BTN_DONE = DialogMessage.BTN_DONE
