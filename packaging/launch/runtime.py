"""运行环境补齐

- 接口包按钉死的版本取件，指纹对 GitHub 附件自报值
- 断网时随包那份按自身指纹收
- 内置三只与接口包同放 `_finshin`，一次装齐
- 解压嵌入式 Python、放开 site、部署 uv、装依赖
- 已装且清单未变即免装，失败保缓存供续装命中
- 接口件同版本照装，本机更高的版本不许被压回去
- 内置件装完再核一次，缺一只即报名字并停启动
"""

import shutil
import subprocess
import zipfile
from pathlib import Path
from typing import NoReturn

import net_channel
from pack_spec import (
    SDK_RELEASE_URL,
    PackLayout,
    dependencies,
    release_mirrors,
    remote_sdk_digest,
    require_setting,
    sdk_version,
    sdk_wheel_name,
)
from packaging.version import InvalidVersion, Version
from unpack import unpack_all, unpack_entry

from . import console, dialogs

# 换源与缓存的配置键，接口件的文件名形态
_SETTING_INDEX = "uv-index-urls"
_SETTING_CACHE = "uv-cache-dir"
_WHEEL_SUFFIX = ".whl"
_WHEEL_GLOB = f"*{_WHEEL_SUFFIX}"
_SDK_FILE_PREFIX = "finshin_sdk-"
_SDK_WHEEL_GLOB = f"{_SDK_FILE_PREFIX}*{_WHEEL_SUFFIX}"

# 随包内置件，发布包必须装齐三只，缺一只即停启动
_BUNDLED_DISTS = (
    "finshin-bundled-help",
    "finshin-bundled-grant",
    "finshin-bundled-ai",
)
_BUNDLED_PREFIX = "finshin-bundled-"
_BUNDLED_FILE_PREFIX = "finshin_bundled_"

# 运行环境里已装件的落点与命名形态
_SITE_PACKAGES = Path(PackLayout.SITE_PACKAGES)
_DIST_INFO_GLOB = "*.dist-info"
_DIST_INFO_SUFFIX = ".dist-info"


def _fail_install(text: str) -> NoReturn:
    """失败详情留在控制台，看完再弹提示退出"""
    console.hold_console()
    dialogs.fail_exit(text)


def _seed_wheels(root: Path) -> list[Path]:
    """待装 wheel，含接口包与内置件，按文件名升序

    - 启动器取件与构建组装都落在包根 `_finshin`
    """
    return sorted((root / PackLayout.SEED_WHEEL_DIR).glob(_WHEEL_GLOB))


def _bundled_wheels(root: Path) -> list[Path]:
    """`_finshin` 里的内置件 wheel，按文件名升序"""
    return [
        wheel
        for wheel in _seed_wheels(root)
        if wheel.name.startswith(_BUNDLED_FILE_PREFIX)
    ]


def _name_and_version(stem: str) -> tuple[str, str]:
    """文件名头两段读成发行件名与版本，下划线归回连字符"""
    parts = stem.split("-")
    if len(parts) < 2:
        return "", ""
    return parts[0].replace("_", "-"), parts[1]


def _installed_versions(runtime: Path) -> dict[str, str]:
    """运行环境里已装的发行件名与版本，按 dist-info 目录名读"""
    found: dict[str, str] = {}
    for info in (runtime / _SITE_PACKAGES).glob(_DIST_INFO_GLOB):
        name, version = _name_and_version(info.name[: -len(_DIST_INFO_SUFFIX)])
        if name:
            found[name] = version
    return found


def _already_enough(wheel: Path, installed: dict[str, str]) -> bool:
    """接口件要的那版本机已有更高才算够，读不懂版本即算不足

    - 同版本照装：重打不抬版本号的件只靠这一步换掉
    """
    name, wanted = _name_and_version(wheel.stem)
    have = installed.get(name, "")
    if not have:
        return False
    try:
        return Version(have) > Version(wanted)
    except InvalidVersion:
        return False


def _sdk_dist(version: str) -> str:
    """接口包的发行件名"""
    wheel = sdk_wheel_name(version)
    return _name_and_version(wheel[: -len(_WHEEL_SUFFIX)])[0]


def _dist_line(distribution: str, version: str, digest: str) -> str:
    """发行件在免装指纹里的那一行

    - 版本与指纹一并记下，供下次启动比对
    """
    return f"{distribution}=={version}#{digest}"


def _sdk_line(version: str, digest: str) -> str:
    """接口包在免装指纹里的那一行"""
    return _dist_line(_sdk_dist(version), version, digest)


def _installed_sdk_digest(lines: list[str], version: str) -> str:
    """已装标记里接口包那一行的指纹，没有同版本那行交出空串"""
    prefix = f"{_sdk_dist(version)}=={version}#"
    for line in lines:
        if line.startswith(prefix):
            return line[len(prefix) :]

    return ""


def _stamped_bundled(lines: list[str]) -> list[tuple[str, str, str]]:
    """已装标记里记下的内置件行，按名升序

    - 只认三只内置件名，标记里缺的那只不补
    """
    found: list[tuple[str, str, str]] = []
    for line in lines:
        dist, sep, rest = line.partition("==")
        version, marker, digest = rest.partition("#")
        if sep and marker and dist in _BUNDLED_DISTS:
            found.append((dist, version, digest))
    return sorted(found)


def _bundled_plan(root: Path, lines: list[str]) -> list[tuple[str, str, str]]:
    """本次该装的内置件名、版本与指纹

    - `_finshin` 里有内置 wheel 时以它们为准，指纹现算
    - 装成后目录已删，沿用上次装成的标记行
    """
    wheels = _bundled_wheels(root)
    if not wheels:
        return _stamped_bundled(lines)
    from system.digest import file_digest

    plan: list[tuple[str, str, str]] = []
    for wheel in wheels:
        name, version = _name_and_version(wheel.stem)
        plan.append((name, version, file_digest(wheel)))
    return plan


def _missing_bundled(
    installed: dict[str, str], plan: list[tuple[str, str, str]]
) -> list[str]:
    """三只内置件里没装上或版本不符的名字"""
    wanted = {name: version for name, version, _ in plan}
    return [
        dist
        for dist in _BUNDLED_DISTS
        if wanted.get(dist) is None or installed.get(dist, "") != wanted[dist]
    ]


def _satisfied(wheel: Path, installed: dict[str, str]) -> bool:
    """这只 wheel 要不要留在装单外

    - 接口包：本机已装更高就不压回去
    - 内置件：版本一致才留下，本机更高也照装
    """
    name, wanted = _name_and_version(wheel.stem)
    if name.startswith(_BUNDLED_PREFIX):
        return installed.get(name, "") == wanted
    return _already_enough(wheel, installed)


def _install_plan(root: Path) -> list[str]:
    """交给 uv 的装单

    - 接口包与内置件按路径喂 uv
    - 接口包本机已装更高、内置件本机同版本才不进装单
    """
    installed = _installed_versions(root / PackLayout.RUNTIME_DIR)
    pending = _seed_wheels(root)
    wanted = [wheel for wheel in pending if not _satisfied(wheel, installed)]

    return [*dependencies(root), *(str(wheel) for wheel in wanted)]


def _drop_seeds(root: Path) -> None:
    """装成功后删掉随包 wheel 目录

    - 整目录删，装过之后没人再读它
    - 失败路径不走到这里，留下的件供下次续装命中
    """
    shutil.rmtree(root / PackLayout.SEED_WHEEL_DIR, ignore_errors=True)


def _installed_lines(runtime: Path) -> list[str]:
    """已装标记里的清单行，没有标记交出空表"""
    stamp = runtime / PackLayout.INSTALL_STAMP
    if not stamp.exists():
        return []
    return stamp.read_text().splitlines()


def _extract_embed(runtime: Path) -> None:
    """解压嵌入式 Python 到 runtime 目录"""
    unpack_all(runtime / PackLayout.EMBED_ZIP, runtime)


def _enable_site(runtime: Path) -> None:
    """放开嵌入式包的 site-packages"""
    pth = next(iter(runtime.glob(PackLayout.PYTHON_PTH_GLOB)))
    text = pth.read_text()

    # 默认那行被注释锁死，uv 装不进第三方包
    if "#import site" in text:
        pth.write_text(text.replace("#import site", "import site"))


def _place_uv(root: Path, runtime: Path) -> Path:
    """复制随包 uv 到 runtime"""
    exe = runtime / PackLayout.UV_EXE
    if not exe.exists():
        # runtime 在升级保留名单、payload 不在，副本取完即删省磁盘
        unpack_entry(
            root / PackLayout.PAYLOAD_DIR / PackLayout.UV_ZIP,
            PackLayout.UV_EXE,
            runtime,
        )
    shutil.rmtree(root / PackLayout.PAYLOAD_DIR, ignore_errors=True)
    return exe


def _uv_with_index_retry(
    root: Path, uv: Path, python: Path, deps: list[str], cache: Path
) -> None:
    """换源重试安装依赖"""
    base = [
        str(uv),
        "pip",
        "install",
        "--python",
        str(python),
        "--link-mode",
        "copy",
        "--no-progress",
        "--cache-dir",
        str(cache),
    ]

    # uv 索引按序轮询国内镜像
    index_urls = list(require_setting(root, _SETTING_INDEX))
    for i, index in enumerate(index_urls):
        if i:
            print(f"换源重试（第 {i} 次）：{index}")
            print("上方报错无需处理，程序正在自动切换镜像源。\n\n")
        try:
            subprocess.run([*base, "--index-url", index, *deps], check=True)
            return
        except subprocess.CalledProcessError:
            print("\n\n")
            if i == len(index_urls) - 1:
                raise


def _fetch_sdk(root: Path, version: str, digest: str) -> str:
    """把钉死的接口包取到 `_finshin`，交出核过的指纹

    - 盘上有件且对得上远端指纹就复用，断网时按随包那份自身指纹收
    - 对不上时只清接口件，内置件不动
    - 逐源下载并核指纹，不符换下一源
    - 指纹取不到或全源坏时提示恢复网络后续装
    """
    from system.digest import file_digest
    from system.links import mirror_sources

    name = sdk_wheel_name(version)
    seed = root / PackLayout.SEED_WHEEL_DIR
    target = seed / name
    if target.is_file():
        local = file_digest(target)
        if local and (not digest or local == digest):
            print(f"接口包 {name} 已在，跳过下载")
            return local
    if not digest:
        _fail_install("取不到接口包附件的指纹\n恢复网络后重新双击即可续装")

    # 旧件留着会和新件一起喂给 uv，同包两版装不进同一个环境
    # 内置件不属接口包，只清接口件
    for old in seed.glob(_SDK_WHEEL_GLOB):
        old.unlink()
    seed.mkdir(parents=True, exist_ok=True)
    print(f"下载接口包 {name}")
    urls = mirror_sources(SDK_RELEASE_URL.format(ver=version), release_mirrors(root))
    try:
        net_channel.download_verified(urls, target, digest)
    except RuntimeError:
        _fail_install(
            "接口包下载失败，请查看进度窗口末尾输出\n恢复网络后重新双击即可续装"
        )
    print(f"接口包指纹核验通过（{digest[:12]}）")
    return digest


def ensure_runtime(root: Path) -> None:
    """补齐运行环境

    - 依次：取接口包、解压嵌入式 Python、放开 site、部署 uv、装依赖
    - 免装要同时核核心依赖、接口包与三只内置件，少一样即重装
    - 只追加安装，删掉的库由引导层同步环境收口
    - 装包缓存不在此清，留到引导层同步落定后收口
    - 随包 wheel 装成功即整目录删掉，装失败留着下次续装命中
    - 安装详情留在控制台，等待由启动主流程统一收口
    """
    runtime = root / PackLayout.RUNTIME_DIR

    # 装包期缓存放包内，不落用户目录
    cache = runtime / str(require_setting(root, _SETTING_CACHE))
    core = dependencies(root)
    version = sdk_version(root)
    lines = _installed_lines(runtime)
    installed = _installed_sdk_digest(lines, version)
    remote = remote_sdk_digest(version)
    sdk_ok = bool(installed) and (not remote or remote == installed)
    bundled = _bundled_plan(root, lines)
    bundled_ok = not _missing_bundled(_installed_versions(runtime), bundled)

    # 待装件在场即说明有一趟待装，指纹相同也要跑
    if (
        not _seed_wheels(root)
        and (runtime / PackLayout.PYTHON_EXE).exists()
        and lines[: len(core)] == core
        and sdk_ok
        and bundled_ok
    ):
        return
    console.open_console()
    try:
        print("[1/4] 获取接口包…")
        digest = installed if sdk_ok else _fetch_sdk(root, version, remote)
        if sdk_ok:
            print(f"接口包 {version} 已装，跳过下载")
        deps = _install_plan(root)
        print("[2/4] 解压嵌入式 Python…")
        if not (runtime / PackLayout.PYTHON_EXE).exists():
            _extract_embed(runtime)
        print("[3/4] 放开 site-packages…")
        _enable_site(runtime)
        print("[4/4] 准备安装器 uv 并装依赖（下方为 uv 实时输出）…")
        uv = _place_uv(root, runtime)
        _uv_with_index_retry(root, uv, runtime / PackLayout.PYTHON_EXE, deps, cache)
        missing = _missing_bundled(_installed_versions(runtime), bundled)
        if missing:
            _fail_install(
                "内置插件没装齐："
                + "、".join(missing)
                + "\n发布包可能损坏，请到 Releases 页重新下载"
            )
        print("环境安装完成")
    except subprocess.CalledProcessError:
        # 失败不删缓存，续装直接命中省下载
        _fail_install(
            "依赖安装失败，请查看进度窗口末尾输出\n恢复网络后重新双击即可续装"
        )
    except FileNotFoundError as e:
        _fail_install(f"安装文件缺失：{e}\n发布包可能损坏，请重新下载")
    except zipfile.BadZipFile:
        _fail_install(
            "内嵌运行环境包损坏（发布包不完整）\n请到 Releases 页重新下载最新发布包"
        )

    stamp = [
        *core,
        _sdk_line(version, digest),
        *(_dist_line(*item) for item in bundled),
    ]
    (runtime / PackLayout.INSTALL_STAMP).write_text("\n".join(stamp))
    _drop_seeds(root)
