"""注册表系统代理读取

- 读 ProxyEnable 与 ProxyServer/PriProxy 原始值成对回传
"""

import sys

_PROXY_KEY = r"Software\Microsoft\Windows\CurrentVersion\Internet Settings"

# 注册表代理值名，读取侧见 utils/network/_proxy.py
_PROXY_ENABLE_VALUE = "ProxyEnable"
_PROXY_SERVER_VALUE = "ProxyServer"
_PROXY_PRI_VALUE = "PriProxy"


def read_proxy_registry() -> tuple[int | None, str]:
    """读注册表系统代理开关与地址

    - 任一环节失败按 (None, "") 回退
    - 两个地址值都有时取 ProxyServer
    """
    if sys.platform != "win32":
        return (None, "")

    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _PROXY_KEY) as key:
            enable = winreg.QueryValueEx(key, _PROXY_ENABLE_VALUE)[0]
            for value_name in (_PROXY_SERVER_VALUE, _PROXY_PRI_VALUE):
                try:
                    raw = str(winreg.QueryValueEx(key, value_name)[0]).strip()
                except OSError:
                    continue
                if raw:
                    return (enable, raw)
            return (enable, "")
    except OSError:
        return (None, "")
