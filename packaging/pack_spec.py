"""打包共享规格

- 产物身份名、发布地址与 Windows 协议值的常量表
- 版本页、发布说明、接口包附件指纹与依赖清单的读取入口
- 包根 src 接入导入路径的入口
"""

import sys
import tomllib
from pathlib import Path
from typing import Any

import net_channel

# 启动器要在接口包装好之前读项目声明，文件名不能从接口包取
PROJECT_MANIFEST_FILE = "pyproject.toml"

# 仓库根与产物目录（_cache 存放重复构建可复用的原料）
ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
APP_NAME = "FinshinImpact"  # 产物与启动器共用的应用名
EXE_NAME = f"{APP_NAME}.exe"
STAGE = DIST / APP_NAME  # 组装发布物的暂存目录
CACHE = DIST / "_cache"

_TIMEOUT_VERSION_PAGE = 10.0  # 版本页请求超时 10 秒
_TIMEOUT_RELEASE = 10.0  # release 正文请求超时 10 秒

HDR_CONTENT_LENGTH = "Content-Length"  # 探测与下载共用的响应头名

BYTES_PER_MB = 1024 * 1024  # 1 MB
HDR_USER_AGENT = "User-Agent"  # 请求头名，取件与目录生成两侧共用
HDR_AUTHORIZATION = "Authorization"  # 令牌请求头名

# 在线地址的家，启动器与构建脚本只在这一处写
_ACCOUNT = "FinshinLabs"
_MAIN_REPO = "FinshinImpact"
_SDK_REPO = "FinshinSDK"
_PAGES_HOST = f"https://{_ACCOUNT}.github.io"
API_HOST = "https://api.github.com"
DOWNLOAD_HOST = "https://github.com"


class PackLayout:
    """包内布局名与工具名

    - 定义这份发布包里的目录名、脚本名、可执行名与临时件名
    - 成员只写语义本体，类名已表达域义
    """

    RUNTIME_DIR = "runtime"
    SITE_PACKAGES = "Lib/site-packages"
    PAYLOAD_DIR = "payload"
    SEED_WHEEL_DIR = "_finshin"
    MAIN_SCRIPT = "main.py"
    LAUNCHER_SCRIPT = "launcher.py"
    PACK_SPEC_SCRIPT = "pack_spec.py"
    ICON = "app.ico"
    EMBED_ZIP = "python-embed.zip"
    UV_ZIP = "uv.zip"
    UV_EXE = "uv.exe"
    PYTHON_EXE = "python.exe"
    PYTHONW_EXE = "pythonw.exe"
    STAGE_ZIP = "package.zip"
    INSTALL_STAMP = ".installed"
    ICON_REFRESH_TOOL = "ie4uinit.exe"
    PYTHON_PTH_GLOB = "python*._pth"


# 版本信息网页
_PAGES_PYPROJECT_URL = f"{_PAGES_HOST}/{_MAIN_REPO}/{PROJECT_MANIFEST_FILE}"
_RELEASE_API_URL = API_HOST + f"/repos/{_ACCOUNT}/{_MAIN_REPO}/releases/tags/{{ver}}"
_SDK_RELEASE_API_URL = API_HOST + f"/repos/{_ACCOUNT}/{_SDK_REPO}/releases/tags/{{ver}}"
_API_USER_AGENT = "Python-Script"  # GitHub API 认 UA，缺头即拒

# 附件自报指纹的取法，算法名与十六进制值以冒号分隔
_DIGEST_SCHEME = "sha256"
_DIGEST_SEP = ":"

# 发布包直链所在行的标记
_DOWNLOAD_MARK = "releases/download/"

# 发布包下载地址，build 自检与启动器升级共用
RELEASE_ZIP_URL = (
    DOWNLOAD_HOST
    + f"/{_ACCOUNT}/{_MAIN_REPO}/releases/download/{{ver}}/{APP_NAME}-{{ver}}.zip"
)

# 启动器取件时接口包尚未安装，发行名与 finshin_sdk.SDK_DISTRIBUTION 同值
SDK_DIST = "finshin-sdk"
_SDK_WHEEL_NAME = SDK_DIST.replace("-", "_") + "-{ver}-py3-none-any.whl"
SDK_RELEASE_URL = (
    DOWNLOAD_HOST
    + f"/{_ACCOUNT}/{_SDK_REPO}/releases/download/{{ver}}/{_SDK_WHEEL_NAME}"
)


# 升级保留用户资产（_internal 只装二进制依赖，换壳无需动）
PRESERVE_NAMES = (
    "instances",
    PackLayout.RUNTIME_DIR,
    "_update",
    "_internal",
)

# 换壳：运行中的 exe 不许覆盖但可改名，新壳先暂存、择机换入重启
SHELL_EXE = EXE_NAME
SHELL_PENDING = "_shell_update"
SHELL_BAK_SUFFIX = ".old"

# 与本体身份件是同一份约定，两处改名必须同步：任务栏身份锚定到壳 exe 路径
AUMID_ANCHOR_VAR = "FINSHINIMPACT_EXE_PATH"

# Windows 进程创建标志，协议值与系统语义一致
DETACHED_PROCESS = 0x00000008  # 新壳不继承旧进度窗口，换壳无闪窗
CREATE_NO_WINDOW = 0x08000000  # 后台命令不弹控制台窗口

# 外部可能注入的代理环境变量名，拉起主程序前从子进程环境剔除
PROXY_ENV_VARS = ("HTTP_PROXY", "HTTPS_PROXY")


def attach_source_path(root: Path) -> None:
    """把包根 src 接到导入路径

    - 启动器是冻结 exe，首启时本体源码还没接上
    - 重复调用无副作用
    """
    source = str(root / "src")
    if source not in sys.path:
        sys.path.insert(0, source)


def attach_runtime_site(root: Path) -> None:
    """把装好的运行环境接到导入路径

    - 冻结启动器自带的路径里没有 site-packages
    - 迁移脚本要 import 接口包，装完才接得上
    """
    site = str(root / PackLayout.RUNTIME_DIR / PackLayout.SITE_PACKAGES)
    if site not in sys.path:
        sys.path.append(site)


def _pyproject_data(root: Path) -> dict:
    """读取指定包根内 pyproject 的解析结果

    - 构建期与运行期共用 system.toml_read，启动器接上源码路径前不导入它
    - 读不出即当缺件，不拿空表冒充
    """
    from system.toml_read import read_toml

    data = read_toml(root / PROJECT_MANIFEST_FILE)
    if data is None:
        raise FileNotFoundError(root / PROJECT_MANIFEST_FILE)
    return data


def local_version(root: Path) -> str:
    """指定包根内 pyproject 的版本号"""
    return str(_pyproject_data(root)["project"]["version"])


def project_name(root: Path) -> str:
    """指定包根内 pyproject 的项目名"""
    return str(_pyproject_data(root)["project"]["name"])


def remote_version() -> str | None:
    """读取版本页在线版本号，失败返回 None"""
    body = net_channel.fetch_bytes(
        _PAGES_PYPROJECT_URL, net_channel.openers(), {}, _TIMEOUT_VERSION_PAGE
    )
    if body is None:
        return None
    try:
        return str(tomllib.loads(body.decode("utf-8"))["project"]["version"])
    except (ValueError, KeyError, TypeError):
        return None


def _drop_download_lines(body: str) -> str:
    """release 正文剔掉发布包直链所在行"""
    return "\n".join(
        line for line in body.splitlines() if _DOWNLOAD_MARK not in line
    ).strip()


def remote_release_notes(version: str) -> str:
    """读取指定版本 release 正文，失败返回空串"""
    data = net_channel.fetch_json(
        _RELEASE_API_URL.format(ver=version),
        net_channel.openers(),
        {HDR_USER_AGENT: _API_USER_AGENT},
        _TIMEOUT_RELEASE,
    )
    body = data.get("body") if isinstance(data, dict) else None

    return _drop_download_lines(str(body or ""))


def dependencies(root: Path) -> list[str]:
    """获取运行依赖清单"""
    return list(_pyproject_data(root)["project"]["dependencies"])


def _tool_settings(root: Path) -> dict:
    """读取 [tool.finshin-impact] 表

    - 换源序列与缓存目录的读取处，引导期装库器读同一张表
    """
    data = _pyproject_data(root)
    return data.get("tool", {}).get(data["project"]["name"], {})


def require_setting(root: Path, key: str) -> Any:
    """取配置表键值，缺键即报错

    - 缺键即报错，代码不写第二份默认值
    """
    settings = _tool_settings(root)

    # 再写一份默认值就会与表里的值不一致
    if key not in settings:
        raise RuntimeError(f"pyproject 缺 [tool.finshin-impact].{key}")
    return settings[key]


_SETTING_MIRRORS = "github-mirrors"
_SETTING_SDK_VERSION = "sdk-version"


def release_mirrors(root: Path = ROOT) -> tuple[str, ...]:
    """取 GitHub 加速镜像序列

    - 名单只在配置表里维护，代码不写第二份
    """
    return tuple(require_setting(root, _SETTING_MIRRORS))


def sdk_version(root: Path = ROOT) -> str:
    """取接口包钉死的版本

    - 版本只在配置表里维护，代码不写第二份
    """
    return str(require_setting(root, _SETTING_SDK_VERSION))


def wheel_name_parts(name: str, *, min_parts: int = 2) -> tuple[str, str]:
    """从文件名读取发行件名与版本

    - min_parts 指定最少段数，完整 wheel 文件名与 dist-info 主名的下限由调用方按用途传入
    """
    parts = name.split("-")
    if len(parts) < min_parts:
        return "", ""
    return parts[0].replace("_", "-"), parts[1]


def sdk_wheel_name(version: str) -> str:
    """接口包指定版本的发行件文件名"""
    return _SDK_WHEEL_NAME.format(ver=version)


def metadata_supports_sdk(metadata: bytes, versions: tuple[str, ...]) -> bool:
    """核元数据中的接口包版本要求

    - 检查环境标记生效的全部 Requires-Dist，接口包要求缺失、无效或冲突时返回 False
    - 未给出版本或任一给定版本不在要求区间内时返回 False
    """
    from system.distributions import metadata_requires
    from system.versions import requires_met

    if not versions:
        return False
    requires = metadata_requires(metadata, SDK_DIST)
    if not requires:
        return False
    return all(requires_met(version, requires) is True for version in versions)


def wheel_supports_sdk(wheel: Path, versions: tuple[str, ...]) -> bool:
    """核随包插件 wheel 的接口包要求

    - 元数据读不出时返回 False
    """
    from system.distributions import wheel_metadata

    return metadata_supports_sdk(wheel_metadata(wheel), versions)


def remote_sdk_digest(version: str) -> str:
    """读取接口包指定版本的附件指纹，失败返回空串

    - 指纹取 release 附件自报的 digest，算法名不是 sha256 即不算
    """
    data = net_channel.fetch_json(
        _SDK_RELEASE_API_URL.format(ver=version),
        net_channel.openers(),
        {HDR_USER_AGENT: _API_USER_AGENT},
        _TIMEOUT_RELEASE,
    )
    assets = data.get("assets") if isinstance(data, dict) else None
    if not isinstance(assets, list):
        return ""

    wanted = sdk_wheel_name(version)
    for asset in assets:
        if not isinstance(asset, dict) or asset.get("name") != wanted:
            continue
        scheme, sep, value = str(asset.get("digest") or "").partition(_DIGEST_SEP)
        if sep and scheme == _DIGEST_SCHEME:
            return value.lower()

    return ""
