"""桌面打开与窗口激活

- _open_path 用系统默认程序打开文件或目录
- _activate_explorer 按标题寻找既有资源管理器窗口并置前
- open_directory 先置前同名窗口，没有再打开目录
- drop_topmost 只摘窗口的置顶层级，不动显示状态与属主 z 序
"""

import ctypes
import os
import sys
from ctypes import wintypes
from pathlib import Path

# 资源管理器窗口枚举参数
_EXPLORER_CLASSES = {"CabinetWClass", "ExploreWClass"}  # 资源管理器窗口类名
_SW_RESTORE = 9  # 显示并恢复窗口
_WINDOW_TEXT_LEN = 256  # GetClassNameW/GetWindowTextW 缓冲上限

# 窗口层级操作参数
_HWND_NOTOPMOST = -2  # 摘出置顶层
_SWP_NOMOVE = 0x0002
_SWP_NOSIZE = 0x0001
_SWP_NOACTIVATE = 0x0010

# 不加这条，置顶窗摘下来时属主窗会被一起顶到别的程序上面
_SWP_NOOWNERZORDER = 0x0200


def _open_path(target: Path) -> None:
    """用系统默认程序打开文件或目录"""
    if sys.platform != "win32":
        return
    os.startfile(target)


def open_directory(target: Path) -> None:
    """先置前同名资源管理器窗口，没有再交给系统打开目录"""
    if not _activate_explorer(target.name):
        _open_path(target)


def _activate_explorer(title: str) -> bool:
    """激活标题匹配的资源管理器窗口

    - 非 Windows 或未找到一律回 False，调用方决定后续
    """
    if sys.platform != "win32":
        return False

    user32 = ctypes.windll.user32
    found: list[ctypes.c_void_p] = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    def _enum(hwnd: wintypes.HWND, _lparam: wintypes.LPARAM) -> bool:
        if not user32.IsWindowVisible(hwnd):
            return True
        cls = ctypes.create_unicode_buffer(_WINDOW_TEXT_LEN)
        user32.GetClassNameW(hwnd, cls, _WINDOW_TEXT_LEN)
        if cls.value not in _EXPLORER_CLASSES:
            return True
        buf = ctypes.create_unicode_buffer(_WINDOW_TEXT_LEN)
        user32.GetWindowTextW(hwnd, buf, _WINDOW_TEXT_LEN)

        # Win11 标题带应用后缀（logs - 文件资源管理器）：取头段比对，全等会漏
        head = buf.value.split(" - ", 1)[0].split(" — ", 1)[0]
        if head == title:
            found.append(hwnd)
            return False
        return True

    user32.EnumWindows(_enum, 0)
    if not found:
        return False
    user32.ShowWindow(found[0], _SW_RESTORE)
    user32.SetForegroundWindow(found[0])
    return True


def drop_topmost(hwnd: int) -> bool:
    """把窗口摘出置顶层，不动显示状态、焦点与属主 z 序

    - 非 Windows 或句柄为空一律回 False
    - 清扩展样式位不会让窗口离开置顶层，必须走 SetWindowPos
    - 带 SWP_NOOWNERZORDER：不加则属主窗会被一起顶到别的程序上面
    """
    if sys.platform != "win32" or not hwnd:
        return False
    flags = _SWP_NOMOVE | _SWP_NOSIZE | _SWP_NOACTIVATE | _SWP_NOOWNERZORDER
    return bool(
        ctypes.windll.user32.SetWindowPos(
            wintypes.HWND(hwnd),
            wintypes.HWND(_HWND_NOTOPMOST),
            0,
            0,
            0,
            0,
            flags,
        )
    )
