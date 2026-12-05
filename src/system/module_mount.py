"""外部目录挂包"""

import importlib.machinery
import importlib.util
import sys
from pathlib import Path


def mount_package(pkg: str, code_dir: Path) -> str:
    """把外部目录挂成指定包名

    - 包模块只登记搜索位置，不加载子模块
    - 包内相对引用走得通，跨出目录引不到随包私有件
    - 包名由调用方交出，不取目录名
    """
    if pkg not in sys.modules:
        spec = importlib.machinery.ModuleSpec(pkg, loader=None, is_package=True)
        spec.submodule_search_locations = [str(code_dir)]
        sys.modules[pkg] = importlib.util.module_from_spec(spec)
    return pkg
