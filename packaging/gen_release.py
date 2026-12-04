"""在线目录的远端取数

- 账号名取检出环境，仓清单与 release 清单按账号下各仓取
- 按默认分支声明里的分发名认接口包、适配器与插件，仓名不参与判定
- 内置件显式跳过，不进在线目录
- 平台码或插件短名、分发名与版本取自声明，直链与指纹取 release 附件自报的值
- 每只发行件交一行，行内是最新一版，随段带可装的旧版本清单
"""

import base64
import os
import tomllib
from typing import Any

import net_channel
import pack_spec
from pack_spec import PROJECT_MANIFEST_FILE

from finshin_sdk import BUNDLED_KIND, PROJECT_NAME_PATTERN, SDK_DISTRIBUTION

_TIMEOUT = 20.0  # 单次请求超时 20 秒
_PER_PAGE = 100  # 列仓与列 release 的单页条数
_RELEASE_MAX_PAGES = 10  # 翻页保护，与本体版本比对那侧同值，两处改名必须同步
_ACCEPT = "application/vnd.github+json"  # 取件要的响应格式
_WHEEL_PARTS = 5  # wheel 文件名的段数，版本是第二段

# 目录行与版本条目的键位，与本体读目录那侧同值，两处改名必须同步
KEY_PLATFORM = "platform"
KEY_PLUGIN = "plugin"
KEY_DISTRIBUTION = "distribution"
KEY_VERSION = "version"
KEY_URL = "url"
KEY_SHA256 = "sha256"
KEY_VERSIONS = "versions"
KEY_SDK_REQUIRES = "sdk_requires"

# 一条版本条目的键序，sdk_requires 可选，只对适配器与插件写
VERSION_KEYS = (KEY_VERSION, KEY_URL, KEY_SHA256, KEY_SDK_REQUIRES)

_DECL_PROJECT = "project"  # 声明里的段名，与各仓 pyproject 同值
_DECL_NAME = "name"
_DECL_DEPENDENCIES = "dependencies"
_WHEEL_SUFFIX = ".whl"
_DIGEST_SEP = ":"
_MARKER_SEP = ";"


def owner() -> str:
    """取仓库所属账号"""
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    name, slash, _ = repo.partition("/")
    if not slash or not name:
        raise RuntimeError("GITHUB_REPOSITORY 没给出账号名")
    return name


def _headers() -> dict[str, str]:
    """拼请求头"""
    table = {pack_spec.HDR_USER_AGENT: "finshin-catalog", "Accept": _ACCEPT}
    token = os.environ.get("GITHUB_TOKEN", "")
    if token:
        table[pack_spec.HDR_AUTHORIZATION] = f"Bearer {token}"
    return table


def _get(url: str) -> Any:
    """按干净通道取一份 JSON，重发次数用完交出 None"""
    return net_channel.fetch_json(url, net_channel.openers(), _headers(), _TIMEOUT)


def repos(account: str) -> list[dict[str, Any]]:
    """列出账号下未归档的仓"""
    data = _get(f"{pack_spec.API_HOST}/users/{account}/repos?per_page={_PER_PAGE}")
    if not isinstance(data, list):
        raise RuntimeError(f"取不到账号 {account} 的仓清单")

    rows = [row for row in data if isinstance(row, dict) and not row.get("archived")]
    return [row for row in rows if isinstance(row.get("default_branch"), str)]


def _release(name: str) -> dict[str, Any] | None:
    """取指定仓的最新 release"""
    data = _get(f"{pack_spec.API_HOST}/repos/{name}/releases/latest")
    return data if isinstance(data, dict) else None


def _releases(name: str) -> list[dict[str, Any]]:
    """列指定仓的 release，草稿与预发布不进目录

    - 每页取满一页即接着取下一页，短页即到底
    """
    found: list[dict[str, Any]] = []
    for page in range(1, _RELEASE_MAX_PAGES + 1):
        data = _get(
            f"{pack_spec.API_HOST}/repos/{name}/releases"
            f"?per_page={_PER_PAGE}&page={page}"
        )
        if not isinstance(data, list):
            raise RuntimeError(f"取不到 {name} 的 release 清单")
        found.extend(data)
        if len(data) < _PER_PAGE:
            break

    return [
        item
        for item in found
        if isinstance(item, dict)
        and not item.get("draft")
        and not item.get("prerelease")
    ]


def _declaration(name: str, ref: str) -> dict[str, Any] | None:
    """取指定仓某个检出点的声明

    - 走 contents 口，与 release 同一个 host
    """
    data = _get(
        f"{pack_spec.API_HOST}/repos/{name}/contents/{PROJECT_MANIFEST_FILE}?ref={ref}"
    )
    body = data.get("content") if isinstance(data, dict) else None
    if not isinstance(body, str):
        return None
    try:
        return tomllib.loads(base64.b64decode(body).decode("utf-8"))
    except (ValueError, tomllib.TOMLDecodeError):
        return None


def _project_value(data: dict[str, Any] | None, key: str) -> str:
    """取声明项目段里的文本值"""
    project = (data or {}).get(_DECL_PROJECT)
    value = project.get(key) if isinstance(project, dict) else None
    return value if isinstance(value, str) else ""


def _family_of(distribution: str) -> str:
    """分发名属于哪一族，陌生仓交空串"""
    if distribution == SDK_DISTRIBUTION:
        return "sdk"
    match = PROJECT_NAME_PATTERN.fullmatch(distribution)
    return match.group("kind") if match else ""


def _short_of(data: dict[str, Any] | None, kind: str) -> str:
    """取声明项目名里某一族的短名"""
    match = PROJECT_NAME_PATTERN.fullmatch(_project_value(data, _DECL_NAME))
    if match is None or match.group("kind") != kind:
        return ""
    return match.group("short")


def _sdk_requires(data: dict[str, Any] | None) -> str:
    """取声明里对接口包的版本要求，没写即交空串

    - 只认以接口包分发名开头的那一条，包名之后剩下的约束串原样交出
    - 附加功能名与 `;` 之后的环境条件不算版本要求
    """
    project = (data or {}).get(_DECL_PROJECT)
    pins = project.get(_DECL_DEPENDENCIES) if isinstance(project, dict) else None
    if not isinstance(pins, list):
        return ""

    for pin in pins:
        text = str(pin).strip()
        if not text.startswith(SDK_DISTRIBUTION):
            continue
        spec = text[len(SDK_DISTRIBUTION) :].strip()
        if spec.startswith("["):
            _, _, spec = spec.partition("]")
            spec = spec.strip()
        return spec.partition(_MARKER_SEP)[0].strip()

    return ""


def _wheel_of(release: dict[str, Any], distribution: str) -> tuple[str, str, str]:
    """取 release 里属于这只分发名的 wheel 文件名、直链与指纹

    - 直链整串取附件自己报的地址
    - 指纹取附件的 digest，算法名不是 sha256 即不算
    """
    stem = distribution.replace("-", "_")
    for asset in release.get("assets") or []:
        name = str(asset.get("name") or "") if isinstance(asset, dict) else ""
        if not name.startswith(f"{stem}-") or not name.endswith(_WHEEL_SUFFIX):
            continue
        url = str(asset.get("browser_download_url") or "")
        scheme, sep, value = str(asset.get("digest") or "").partition(_DIGEST_SEP)
        if url and sep and scheme == KEY_SHA256:
            return name, url, value

    return "", "", ""


def _version_in_name(name: str) -> str:
    """取 wheel 文件名第二段版本号，段数不对交出空串"""
    parts = name.split("-")
    return parts[1] if len(parts) >= _WHEEL_PARTS else ""


def _versions(
    name: str, distribution: str, newest_tag: str, newest: dict[str, Any]
) -> list[dict[str, Any]]:
    """排出一只发行件的可装版本清单，最新那一版在最前

    - 旧版的版本号取 wheel 文件名，接口包版本要求回读那一版的声明
    - 旧版缺直链、指纹或文件名读不出版本号的只丢那一版
    - 旧版声明读不出或没写要求即少这一个键，不丢这一版
    """
    listed: list[dict[str, Any]] = [
        {key: newest[key] for key in VERSION_KEYS if key in newest}
    ]
    seen = {str(newest[KEY_VERSION])}
    for release in _releases(name):
        if str(release.get("tag_name") or "") == newest_tag:
            continue
        older = _older_row(name, distribution, release)
        if older is None or older[KEY_VERSION] in seen:
            continue
        seen.add(str(older[KEY_VERSION]))
        listed.append(older)

    return listed


def _older_row(
    name: str, distribution: str, release: dict[str, Any]
) -> dict[str, Any] | None:
    """一版旧件的可装条目，文件名读不出版本号即不交出

    - 适配器与插件回读这一版的声明取接口包版本要求，读不出就少这一个键
    """
    asset, url, sha256 = _wheel_of(release, distribution)
    version = _version_in_name(asset)
    if not version:
        return None

    row = {KEY_VERSION: version, KEY_URL: url, KEY_SHA256: sha256}
    tag = str(release.get("tag_name") or "")
    if distribution != SDK_DISTRIBUTION and tag:
        requires = _sdk_requires(_declaration(name, tag))
        if requires:
            row[KEY_SDK_REQUIRES] = requires

    return row


def release_row(name: str, ref: str) -> tuple[dict[str, Any] | None, str]:
    """读一只仓的发行件与可装版本清单，交出行或跳过原因

    - 默认分支声明里的分发名不属这一族即跳过
    - 内置件不进在线目录，也不占接口包段位
    - 属这一族却没发版即跳过，那是发布者自己的事
    - 最新那一版缺声明、wheel 直链、指纹或平台码／插件短名的，当场报错
    """
    distribution = _project_value(_declaration(name, ref), _DECL_NAME)
    kind = _family_of(distribution)
    if not kind:
        return None, f"{name}：分发名 {distribution or '未写'} 不属本体这一族"
    if kind == BUNDLED_KIND:
        return None, f"{name}：内置件 {distribution} 不进在线目录"

    release = _release(name)
    if release is None:
        return None, f"{name}：{distribution} 还没 release"

    tag = str(release.get("tag_name") or "")
    data = _declaration(name, tag)
    if data is None:
        raise RuntimeError(f"{name}：{tag} 的声明读不出")
    if _project_value(data, _DECL_NAME) != distribution:
        raise RuntimeError(f"{name}：{tag} 的分发名与默认分支不一致")

    version = _project_value(data, KEY_VERSION)
    _, url, sha256 = _wheel_of(release, distribution)
    if not url or not sha256 or not version:
        raise RuntimeError(f"{name}：{tag} 缺 wheel 直链、指纹或版本号")

    row: dict[str, Any] = {
        KEY_DISTRIBUTION: distribution,
        KEY_VERSION: version,
        KEY_URL: url,
        KEY_SHA256: sha256,
    }
    if kind == "adapter":
        code = _short_of(data, "adapter")
        if not code:
            raise RuntimeError(f"{name}：{tag} 的声明里没写平台码")
        row[KEY_PLATFORM] = code
    elif kind == "plugin":
        code = _short_of(data, "plugin")
        if not code:
            raise RuntimeError(f"{name}：{tag} 的声明里没写插件短名")
        row[KEY_PLUGIN] = code
    if kind in ("adapter", "plugin"):
        requires = _sdk_requires(data)
        if requires:
            row[KEY_SDK_REQUIRES] = requires

    row[KEY_VERSIONS] = _versions(name, distribution, tag, row)

    return row, ""
