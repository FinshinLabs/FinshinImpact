"""网络栈门面

- 代发 HTTP 客户端、GitHub 取数通道、链路状态、系统代理、探测协议键与进度行状态符号
"""

import importlib
from typing import TYPE_CHECKING

from finshin_sdk.contracts import RowStatus as RowStatus

_SYMBOL_MODULES = {
    "BaseClient": "._client",
    "GitClient": "._github",
    "LinkStatus": "._link",
    "link_report": "._link",
    "detect_system_proxy": "._proxy",
    "advice_frame": "._probe",
    "CHECKING": "._probe",
    "FrameKey": "._probe",
    "is_conclusion": "._probe",
    "RowId": "._probe",
    "opening_rows": "._probe",
    "probe_skeleton": "._probe",
    "verify_skeleton": "._probe",
}

if TYPE_CHECKING:
    from ._client import BaseClient as BaseClient
    from ._github import GitClient as GitClient
    from ._link import (
        LinkStatus as LinkStatus,
        link_report as link_report,
    )
    from ._probe import (
        CHECKING as CHECKING,
        FrameKey as FrameKey,
        RowId as RowId,
        advice_frame as advice_frame,
        is_conclusion as is_conclusion,
        opening_rows as opening_rows,
        probe_skeleton as probe_skeleton,
        verify_skeleton as verify_skeleton,
    )
    from ._proxy import detect_system_proxy as detect_system_proxy


def __getattr__(name: str) -> object:
    module_path = _SYMBOL_MODULES.get(name)
    if module_path is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = importlib.import_module(module_path, __name__)
    return getattr(module, name)
