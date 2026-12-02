"""单实例守卫

- 命名互斥体按身份码锁定同一身份的一个实例
"""

import ctypes
from ctypes import wintypes

from .profile_env import get_profile

# kernel32 互斥体 API
_ERROR_FILE_NOT_FOUND = 2  # Windows 对象不存在错误码
_ERROR_ALREADY_EXISTS = 183  # Windows 对象已存在错误码
_MUTEX_SYNCHRONIZE = 0x00100000  # 只求探测存在，不需要改锁状态
_CloseHandle = ctypes.windll.kernel32.CloseHandle
_CreateMutexW = ctypes.windll.kernel32.CreateMutexW
_CreateMutexW.restype = wintypes.HANDLE  # 缺省 int 会在 64 位截断句柄
_OpenMutexW = ctypes.windll.kernel32.OpenMutexW
_OpenMutexW.restype = wintypes.HANDLE  # 缺省 int 会在 64 位截断句柄

_MUTEX_PREFIX = "Local\\FinshinImpact-"

# 选 bot 窗口期间专用，与实例锁分离才能放行第二个 bot 的选择窗
_BOOTSTRAP_MUTEX_NAME = _MUTEX_PREFIX + "Bootstrap"

_instance_handle: int | None = None  # 持有至进程退出，由操作系统负责释放
_bootstrap_handle: int | None = None  # 同上，由 release_bootstrap_lock 主动释放


def _mutex_name(code: str) -> str:
    """按身份码拼实例锁名"""
    return _MUTEX_PREFIX + code


def _instance_mutex_name() -> str:
    """实例锁名

    - 身份码为空时锁名只剩前缀，误拦当成同实例
    """
    return _mutex_name(get_profile())


def _create(name: str) -> tuple[int | None, bool]:
    """创建命名互斥体

    - 返回 (持有的句柄, 是否抢到)
    - 创建失败按已抢到处理
    """
    handle = _CreateMutexW(None, False, name)
    if not handle:
        return None, True
    if ctypes.GetLastError() == _ERROR_ALREADY_EXISTS:
        _CloseHandle(handle)
        return None, False
    return handle, True


def acquire_instance_lock() -> bool:
    """占用实例锁

    - 锁名带身份码，同账号互斥、不同账号互不影响
    """
    global _instance_handle
    handle, acquired = _create(_instance_mutex_name())
    if not acquired:
        return False

    _instance_handle = handle
    return True


def is_instance_running(code: str) -> bool:
    """探测同身份实例是否在跑

    - 只开句柄看锁在不在，探到立即关，不抢锁，也不改变进程生命周期
    - 锁不存在说明没实例在跑
    - 除锁不存在以外的打开失败按在跑处理
    """
    handle = _OpenMutexW(_MUTEX_SYNCHRONIZE, False, _mutex_name(code))
    if not handle:
        return ctypes.GetLastError() != _ERROR_FILE_NOT_FOUND
    _CloseHandle(handle)
    return True


def acquire_bootstrap_lock() -> bool:
    """占用引导锁"""
    global _bootstrap_handle
    handle, acquired = _create(_BOOTSTRAP_MUTEX_NAME)
    if not acquired:
        return False

    _bootstrap_handle = handle
    return True


def release_bootstrap_lock() -> None:
    """释放引导锁

    - 引导锁在身份确定后释放
    """
    global _bootstrap_handle
    if _bootstrap_handle is None:
        return

    _CloseHandle(_bootstrap_handle)
    _bootstrap_handle = None
