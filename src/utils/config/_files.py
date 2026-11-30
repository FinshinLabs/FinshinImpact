"""文件型配置项的位置与成对写入"""

from pathlib import Path

from finshin_sdk.domain.config import ConfigPath
from finshin_sdk.domain.ids import SourceCode
from system.atomic_write import write_bytes_atomic, write_text_atomic

from ..paths import CONFIG_DIR

# 实例内固定文件名
_MAIN_STEM = "main"
_APPLIED_NAME = "cache"
_STAMP_NAME = "sha"


def applied_path(target: Path) -> Path:
    """主文件旁边的生效存档"""
    return target.parent / _APPLIED_NAME


def stamp_path(target: Path) -> Path:
    """主文件旁边的模板戳"""
    return target.parent / _STAMP_NAME


def _text_file_dir(source: str, section: str, key: str) -> Path:
    """按配置项身份定位正文目录"""
    dotted = ConfigPath(SourceCode(source), section, key).dotted
    return CONFIG_DIR / str(dotted)


def main_text_path(source: str, section: str, key: str, suffix: str) -> Path | None:
    """定位主文件

    - 后缀不合法或目录越界回 None
    """
    if not _valid_suffix(suffix):
        return None
    directory = _text_file_dir(source, section, key).resolve()
    if not directory.is_relative_to(CONFIG_DIR.resolve()):
        return None
    return directory / f"{_MAIN_STEM}{suffix}"


def _valid_suffix(suffix: str) -> bool:
    """校验后缀

    - 只许空串或点开头的单层段
    """
    if not suffix:
        return True
    if any(part in suffix for part in ("/", "\\", ":")):
        return False
    return suffix.startswith(".") and suffix not in (".", "..")


def write_text_pair(target: Path, text: str) -> bool:
    """成对写入正文

    - 主文件与生效存档都写成才成功
    """
    applied = applied_path(target)
    previous: bytes | None = None
    existed = target.exists()
    try:
        if existed:
            previous = target.read_bytes()
        write_text_atomic(target, text)
        write_text_atomic(applied, text)
    except OSError:
        try:
            if existed and previous is not None:
                write_bytes_atomic(target, previous)
            elif not existed:
                target.unlink(missing_ok=True)
        except OSError:
            pass
        return False
    return True
