"""迁移问人文案"""


class MigrationMessage:
    """迁移同名文件冲突的询问文案

    - 是＝备份后覆盖，否＝保留新件，取消＝停下本次启动
    """

    # 用：src/bootstrap/_slot.py 与 packaging/launcher.py 的同名文件冲突询问
    CONFLICT_TITLE = "迁移时发现同名文件"
    CONFLICT_BODY = (
        "迁移要把 {old} 放到 {new}，但新位置已有内容不同的文件。\n\n"
        "是：备份新位置后覆盖，再删旧件\n"
        "否：保留新位置，删掉旧件\n"
        "取消：停下本次启动"
    )
