"""授权命令话术"""


class GrantMessage:
    """授权命令话术

    - 授权、撤销授权与名单查询的全部回执
    """

    # 用：bundled.grant._commands 授权命令用法
    GRANT_USAGE = "用法：/grant <用户 id>"

    # 用：bundled.grant._commands 撤销授权命令用法
    UNGRANT_USAGE = "用法：/ungrant <用户 id>"

    # 用：bundled.grant._commands 授权目标提问
    GRANT_ASK_TARGET = "请发送要授权的 id，发 -1 取消"

    # 用：bundled.grant._commands 撤销授权目标提问
    UNGRANT_ASK_TARGET = "请发送要撤销授权的 id，发 -1 取消"

    # 用：bundled.grant._commands 目标不是 id
    GRANT_BAD_TARGET = "这不是 id，请重试，或发 -1 取消"

    # 用：bundled.grant._commands 名单写入失败
    GRANT_RETRY_TARGET = "没记上，请重试，或发 -1 取消"

    # 用：bundled.grant._commands 取消待输入流程
    GRANT_CANCELED = "已取消，授权名单未变"

    # 用：bundled.grant._commands 授权成功
    GRANT_ADDED = "已授权 {id}"

    # 用：bundled.grant._commands 重复授权
    GRANT_EXISTS = "{id} 已在授权名单，请重试，或发 -1 取消"

    # 用：bundled.grant._commands 撤销授权成功
    UNGRANT_REMOVED = "已撤销授权 {id}"

    # 用：bundled.grant._commands 撤销不在名单里的 id
    UNGRANT_MISSING = "{id} 不在授权名单，请重试，或发 -1 取消"

    # 用：bundled.grant._commands 群里只报名单条数
    ADMIN_COUNT = "授权名单共 {count} 人"

    # 用：bundled.grant._commands 私聊列名单明细
    ADMIN_LIST = "授权名单共 {count} 人：\n{ids}"

    # 用：bundled.grant._commands 名单为空
    ADMIN_EMPTY = "授权名单为空"

    # 用：bundled.grant._commands 名单读取失败
    ADMIN_READ_FAILED = "名单读取失败，稍后再试"
