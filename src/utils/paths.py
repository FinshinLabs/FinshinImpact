"""实例路径表

- 按实例身份码派生实例根目录与其下配置、数据、日志路径
- 导入期身份码必须已写入环境变量，取值即冻结
"""

from exceptions import PlatformMissingError, ProfileMissingError
from finshin_sdk.domain import platform_of_key
from finshin_sdk.domain.ids import ProfileKey
from system.profile_env import get_profile, profile_dir

_PROFILE = get_profile()
if not _PROFILE:
    # 空身份码拼进路径就是 instances 根本身，实例资产会互相覆盖，只能直接死
    raise ProfileMissingError() from None

PROFILE_DIR = profile_dir(_PROFILE)

# 身份码前缀即平台码
_platform = platform_of_key(ProfileKey(_PROFILE))
if _platform is None:
    # 缺平台段即没有可用适配器
    raise PlatformMissingError() from None
PLATFORM = _platform

CONFIG_DIR = PROFILE_DIR / "config"
CONFIG_FILE = CONFIG_DIR / "config.toml"

# 帮助图与它的指纹成对，落在插件数据区
HELP_IMAGE = PROFILE_DIR / "data/help/help.png"

# 宿主只用它搬运旧会话行，插件内部按 data_dir 自拼同一条路径
AI_SESSION_DB = PROFILE_DIR / "data/ai/db/sessions.db"

# 库按实例分库，路径由装配层取走注入存储层
DB_DIR = PROFILE_DIR / "db"
DB_FILE = DB_DIR / "bot.db"
DB_BACKUP_DIR = DB_DIR / "backups"

# 日志按实例拆分，共用目录会互相污染且 GUI 打不开对应实例的记录
LOGS_DIR = PROFILE_DIR / "logs"
BOT_LOG = LOGS_DIR / "bot.log"
DEBUG_LOG = LOGS_DIR / "debug.log"
