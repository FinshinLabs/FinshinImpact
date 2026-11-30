"""跨插件通用命令话术

- 定义随包插件共用的命令格式话术
- 定义话术里的占位写法
"""


class BotMessage:
    """跨插件通用命令话术

    - 机器人侧用户可见文案
    - 成员按命令格式与通用命令提示归类
    """

    # 命令
    CMD_NOT_FOUND = "命令不存在，请使用 /help "
    CMD_FORMAT_ERROR = "格式错误"
    CMD_USAGE_FLAGS = "可用开关：\n{flags}"
    CMD_USAGE_ARGS = "可用参数：{args}"
    CMD_USAGE_HINT = "/{cmd} 用法错误"
    CMD_FLAG_HELP_DESC = "看用法"
    CMD_NO_PERMISSION = "没有权限使用该命令"
