"""在线目录文案"""


class CatalogMessage:
    """在线目录异常文案

    - 目录坏段、坏行与取件各步失败的原因句
    """

    # 用：services/catalog.py 整份目录读不出内容时的说明行
    BROKEN = "在线目录读不出内容"

    # 用：services/catalog.py 目录里没有接口包那一段时的说明行
    SDK_MISSING = "目录里没有接口包那一段"

    # 用：services/catalog.py 条目行不是表时的说明行
    NOT_A_ROW = "有一行适配器条目不是表"

    # 用：services/catalog.py 条目行没写分发名时的点名替身
    NO_NAME = "没写分发名的适配器条目"

    # 用：services/catalog.py 点名某只发行件坏在哪一步的说明行骨架
    ITEM_REJECTED = "{name}：{reason}"

    # 用：services/catalog.py 必填键缺失或空值的原因句
    MISS_FIELD = "缺 {field}"

    # 用：services/catalog.py 指纹串形态不对的原因句
    BAD_SHA = "指纹不是 64 位十六进制串"

    # 用：services/catalog.py 下载地址形态不对的原因句
    BAD_URL = "下载地址不是 https 开头的完整串"

    # 用：services/catalog.py 平台码为空时的说明行
    PLATFORM_UNKNOWN = "{code}：平台码为空，这一行不进表"

    # 用：services/catalog.py 同一平台码出现第二行时的说明行
    PLATFORM_DUP = "{code}：同一平台码出现第二行，只认先读到的那行"

    # 用：services/catalog.py 插件段或条目形态不对时的说明行
    PLUGIN_NOT_A_ROW = "插件段应写成一组 [[plugin]] 表"

    # 用：services/catalog.py 插件短名与分发名都缺失时的点名替身
    PLUGIN_NO_NAME = "没写短名的插件条目"

    # 用：services/catalog.py 分发名与外部插件身份不符时的说明行
    PLUGIN_MISMATCH = "{distribution}：不是短名为 {name} 的外部插件"

    # 用：services/catalog.py 外部插件占用随包短名时的说明行
    PLUGIN_RESERVED = "{name}：短名已由随包插件保留"

    # 用：services/catalog.py 同一插件短名重复时的说明行
    PLUGIN_DUP = "{name}：插件短名重复，只认首条有效行"

    # 用：services/env_setup/_wheel_fetch.py 直链末段取不出 wheel 文件名的原因句
    BAD_FILE_NAME = "直链末段取不出 wheel 文件名"

    # 用：services/env_setup/_wheel_fetch.py 某个源取不到件时的原因句
    FETCH_FAILED = "{url} 取不到内容"

    # 用：services/env_setup/_wheel_fetch.py 落盘件与目录指纹不符时的原因句
    SHA_MISMATCH = "落盘指纹与目录不符"

    # 用：services/env_setup/_wheel_fetch.py 写不进盘时的原因句
    WRITE_FAILED = "落盘失败"

    # 用：services/env_setup/_wheel_install.py 某只 wheel 装不进运行环境时的说明行
    INSTALL_FAILED = "{name} {version} 装不进运行环境"
