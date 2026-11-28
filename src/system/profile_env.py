"""引导期基础设施

- 实例身份码的环境变量名与净化规则
- 定位项目根目录
"""

import json
import os
import re
from pathlib import Path
from typing import Any

from finshin_sdk import PROJECT_MANIFEST_FILE

from .atomic_write import write_text_atomic

# 实例身份码环境变量名，值在 development.md 有字面引用，改值须同步
_PROFILE_ENV = "FINSHINIMPACT_PROFILE"

# 身份码校验，首尾只许字母数字连字符，拦截相对路径段，防穿越出数据目录
_CODE_PATTERN = re.compile(r"[A-Za-z0-9-](?:[A-Za-z0-9.-]*[A-Za-z0-9-])?")

# 项目根特征文件，按优先级排序
_ROOT_MARKERS = (".git", PROJECT_MANIFEST_FILE)

# 实例与资源标识符，各方必须取同一个值
INSTANCE_PROFILE_NAME = "profile.json"  # 自描述文件，token、备注与主人的唯一载体
ASSET_FONT_NAME = "font.ttf"  # 界面令牌与帮助图共用
ASSET_EMOJI_FONT_NAME = "seguiemj.ttf"
TOKEN_KEY = "token"  # 自描述文件里的键名，改名即令全部既有实例失效
OWNER_KEY = "owner"
_OWNER_PLACEHOLDER = "{OWNER_ID}"


def _find_root() -> Path:
    """逐级上溯特征文件定位项目根目录"""
    current = Path(__file__).resolve().parent

    for parent in (current, *current.parents):
        if any((parent / marker).exists() for marker in _ROOT_MARKERS):
            return parent

    # 找不到特征文件则退回 src 上一级
    return current.parent


# 路径单源，引导层与各消费层共用
ROOT_DIR = _find_root()
INSTANCES_DIR = ROOT_DIR / "instances"
ASSETS_DIR = ROOT_DIR / "assets"


def _sanitize_profile(code: str) -> str:
    """净化身份码

    - 含非法字符或为空一律回落空串
    - 空串代表无身份实例，走根目录单套路径
    """
    code = code.strip()
    return code if _CODE_PATTERN.fullmatch(code) else ""


def get_profile() -> str:
    """读取当前实例身份码

    - 每次实时读环境变量，不缓存
    """
    return _sanitize_profile(os.environ.get(_PROFILE_ENV, ""))


def set_profile(code: str) -> str:
    """写入当前实例身份码

    - 返回净化后的身份码，调用方据此建实例文件夹
    """
    clean = _sanitize_profile(code)
    os.environ[_PROFILE_ENV] = clean
    return clean


def profile_dir(code: str) -> Path:
    """按身份码定位实例目录

    - 空身份码抛 ValueError
    """
    clean = _sanitize_profile(code)
    if not clean:
        # INSTANCES_DIR / "" 就是父目录本身，回退会让实例资产散落根目录
        raise ValueError("身份码为空，无法定位实例目录")
    return INSTANCES_DIR / clean


def read_profile_file(path: Path) -> dict[str, Any]:
    """读取一份自描述文件

    - 文件缺失或损坏一律返回空字典，由调用方决定容错方式
    """
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}
    return data if isinstance(data, dict) else {}


def write_profile_file(path: Path, payload: dict[str, Any]) -> None:
    """写入一份自描述文件

    - 整份覆盖，调用方负责合并既有字段
    - 写不进抛 OSError，由调用方决定是报错还是降级
    """
    write_text_atomic(path, json.dumps(payload, ensure_ascii=False, indent=2))


def read_profile_data(code: str) -> dict[str, Any]:
    """读取实例自描述数据"""
    return read_profile_file(profile_dir(code) / INSTANCE_PROFILE_NAME)


def write_profile_data(code: str, payload: dict[str, Any]) -> None:
    """写入实例自描述数据"""
    write_profile_file(profile_dir(code) / INSTANCE_PROFILE_NAME, payload)


def read_token(code: str) -> str:
    """读取实例的机器人凭证

    - 缺失返回空串，调用方据此判定实例不可用
    """
    data = read_profile_data(code)
    token = data.get(TOKEN_KEY, "")
    return str(token).strip() if isinstance(token, str) else ""


def read_owner(code: str) -> str:
    """读取实例主人身份"""
    data = read_profile_data(code)
    owner = data.get(OWNER_KEY, "")
    return str(owner).strip() if isinstance(owner, str) else ""


def inject_owner(text: str, owner_id: str) -> str:
    """主人为空时保留占位符，其余原样替换"""
    return text.replace(_OWNER_PLACEHOLDER, owner_id) if owner_id.strip() else text
