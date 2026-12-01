"""宿主成品路径的实现"""

from finshin_sdk import HostPaths, bind_paths
from system.profile_env import ASSET_FONT_NAME, ASSETS_DIR
from utils.paths import HELP_IMAGE


def bind_plugin_paths() -> None:
    """把帮助图、指纹与字体路径交给接口包"""
    bind_paths(
        HostPaths(
            # 帮助图属实例产物，落实例数据目录，随实例隔离不共用
            help_image=HELP_IMAGE,
            # 交的是存指纹串的文件路径，不是串本身
            help_digest=HELP_IMAGE.with_suffix(".digest"),
            # 字体是全局资源，不随实例复制
            font_file=ASSETS_DIR / ASSET_FONT_NAME,
        )
    )
