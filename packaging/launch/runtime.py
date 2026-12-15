"""运行环境补齐

- `_finshin` 带指定版本的接口包 wheel 或本机版本、指纹不满足要求时取件
- 取件时同版重装，本机更高的接口包版本保留
- 指纹核对 GitHub 附件自报值，断网时按随包 wheel 自身指纹收
- 随包插件只提供推荐版本，已装且兼容接口包的任何版本都保留
- 插件缺失或不兼容才补装，对应 wheel 缺失或与接口包不兼容即停启动
- 解压嵌入式 Python、放开 site、部署 uv、装依赖
"""

import shutil
import subprocess
import zipfile
from pathlib import Path
from typing import NoReturn

import net_channel
from pack_spec import (
    SDK_DIST,
    SDK_RELEASE_URL,
    PackLayout,
    dependencies,
    metadata_supports_sdk,
    release_mirrors,
    remote_sdk_digest,
    require_setting,
    sdk_version,
    sdk_wheel_name,
    wheel_name_parts,
    wheel_supports_sdk,
)
from unpack import unpack_all, unpack_entry

from . import console, dialogs

# 换源与缓存的配置键，接口件的文件名形态
_SETTING_INDEX = "uv-index-urls"
_SETTING_CACHE = "uv-cache-dir"
_WHEEL_SUFFIX = ".whl"
_WHEEL_GLOB = f"*{_WHEEL_SUFFIX}"
_SDK_WHEEL_GLOB = sdk_wheel_name("*")

# 兼容的已装插件保留，需补装时若对应 wheel 缺失或与接口包不兼容则停启动
_BUNDLED_DISTS = (
    "finshin-bundled-help",
    "finshin-bundled-grant",
    "finshin-bundled-ai",
)

# 运行环境里已装件的落点与命名形态
_SITE_PACKAGES = Path(PackLayout.SITE_PACKAGES)
_DIST_INFO_GLOB = "*.dist-info"


def _fail_install(text: str) -> NoReturn:
    """失败详情留在控制台，看完再弹提示退出"""
    console.hold_console()
    dialogs.fail_exit(text)


def _seed_wheels(root: Path) -> list[Path]:
    """随包携带的接口包与插件推荐 wheel，按文件名升序

    - 启动器取件与构建组装都落在包根 `_finshin`
    """
    return sorted((root / PackLayout.SEED_WHEEL_DIR).glob(_WHEEL_GLOB))


def _installed(runtime: Path) -> dict[str, Path]:
    """运行环境里接口包与随包插件的元数据目录"""
    found: dict[str, Path] = {}
    for info in (runtime / _SITE_PACKAGES).glob(_DIST_INFO_GLOB):
        name, version = wheel_name_parts(info.stem)
        if version and (name == SDK_DIST or name in _BUNDLED_DISTS):
            found[name] = info
    return found


def _local_sdk(installed: dict[str, Path]) -> str:
    """运行环境里的接口包版本"""
    info = installed.get(SDK_DIST)
    return wheel_name_parts(info.stem)[1] if info else ""


def _dist_line(distribution: str, version: str, digest: str) -> str:
    """发行件在免装指纹里的那一行

    - 版本与指纹一并记下，供下次启动比对
    """
    return f"{distribution}=={version}#{digest}"


def _sdk_line(version: str, digest: str) -> str:
    """接口包在免装指纹里的那一行"""
    return _dist_line(SDK_DIST, version, digest)


def _installed_sdk_digest(lines: list[str], version: str) -> str:
    """已装标记里接口包那一行的指纹，没有同版本那行交出空串"""
    prefix = f"{SDK_DIST}=={version}#"
    for line in lines:
        if line.startswith(prefix):
            return line[len(prefix) :]

    return ""


def _missing_bundled(installed: dict[str, Path], targets: tuple[str, ...]) -> list[str]:
    """缺失或与接口包不兼容的随包插件"""
    missing: list[str] = []
    for name in _BUNDLED_DISTS:
        info = installed.get(name)
        try:
            metadata = (info / "METADATA").read_bytes() if info else b""
        except OSError:
            metadata = b""
        if not metadata_supports_sdk(metadata, targets):
            missing.append(name)
    return missing


def _bundled_plan(
    wheels: list[Path], missing: list[str], targets: tuple[str, ...], lines: list[str]
) -> tuple[list[Path], list[str]]:
    """核待装插件的接口包要求并更新对应的种子指纹"""
    from system.digest import file_digest

    stamps = {
        name: line
        for line in lines
        if (name := line.partition("==")[0]) in _BUNDLED_DISTS and "#" in line
    }
    seeds = {wheel_name_parts(wheel.stem)[0]: wheel for wheel in wheels}
    absent = [name for name in missing if name not in seeds]
    if absent:
        _fail_install(
            "内置插件缺失或不兼容，缺少对应 wheel："
            + "、".join(absent)
            + "\n请到 Releases 页重新下载发布包"
        )
    pending: list[Path] = []
    for name in missing:
        wheel = seeds[name]
        if not wheel_supports_sdk(wheel, targets):
            _fail_install(
                f"内置插件 {name} 缺接口包版本要求或与 SDK {'、'.join(targets)} 不兼容"
            )
        digest = file_digest(wheel)
        if not digest:
            _fail_install(f"无法读取内置插件 {name} 的 wheel 指纹")
        _, version = wheel_name_parts(wheel.stem)
        stamps[name] = _dist_line(name, version, digest)
        pending.append(wheel)
    return pending, sorted(stamps.values())


def _install_plan(
    core: list[str], sdk: Path, targets: tuple[str, ...], bundled: list[Path]
) -> list[str]:
    """只点名重装待补的 wheel

    - 同版重打也生效
    - 只补插件时向装单追加 `finshin-sdk=={targets[-1]}`，锁定本机保留的接口包版本
    """
    pending = bundled.copy()
    deps = core.copy()
    if len(targets) == 1 and sdk.is_file():
        pending.append(sdk)
    elif bundled:
        # 限住依赖解析，避免 uv 换掉本机保留的接口包
        deps.append(f"{SDK_DIST}=={targets[-1]}")
    for wheel in pending:
        name, _ = wheel_name_parts(wheel.stem)
        deps.extend((f"--reinstall-package={name}", str(wheel)))
    return deps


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
    - 免装时核核心依赖清单、接口包版本与指纹、三个随包插件的兼容性
    - 兼容的插件保留，缺失或不兼容的插件从随包 wheel 补装
    - 补装所需的 wheel 缺失或与接口包不兼容即停启动
    - 只追加安装，删掉的库由引导层同步环境收口
    - 装包缓存不在此清，留到引导层同步落定后收口
    - 随包 wheel 装成功即整目录删掉，装失败留着下次续装命中
    - 安装详情留在控制台，等待由启动主流程统一收口
    """
    from system.versions import is_upgrade, same_version

    runtime = root / PackLayout.RUNTIME_DIR

    # 装包期缓存放包内，不落用户目录
    cache = runtime / str(require_setting(root, _SETTING_CACHE))
    core = dependencies(root)
    version = sdk_version(root)
    lines = _installed_lines(runtime)
    installed = _installed(runtime)
    local = _local_sdk(installed)
    targets = (version, local) if is_upgrade(version, local) else (version,)
    missing = _missing_bundled(installed, targets)
    wheels = _seed_wheels(root)
    sdk = root / PackLayout.SEED_WHEEL_DIR / sdk_wheel_name(version)
    digest = _installed_sdk_digest(lines, version)
    remote = remote_sdk_digest(version)
    sdk_ok = (
        same_version(local, targets[-1])
        and bool(digest)
        and (not remote or remote == digest)
    )
    if (
        not wheels
        and (runtime / PackLayout.PYTHON_EXE).exists()
        and lines[: len(core) + 1] == [*core, _sdk_line(version, digest)]
        and sdk_ok
        and not missing
    ):
        return
    console.open_console()
    try:
        pending, stamps = _bundled_plan(wheels, missing, targets, lines)
        print("[1/4] 获取接口包…")
        if sdk.is_file() or not sdk_ok:
            digest = _fetch_sdk(root, version, remote)
        else:
            print(f"接口包 {version} 已装，跳过下载")
        deps = _install_plan(core, sdk, targets, pending)
        print("[2/4] 解压嵌入式 Python…")
        if not (runtime / PackLayout.PYTHON_EXE).exists():
            _extract_embed(runtime)
        print("[3/4] 放开 site-packages…")
        _enable_site(runtime)
        print("[4/4] 准备安装器 uv 并装依赖（下方为 uv 实时输出）…")
        uv = _place_uv(root, runtime)
        _uv_with_index_retry(root, uv, runtime / PackLayout.PYTHON_EXE, deps, cache)
        missing = _missing_bundled(_installed(runtime), targets)
        if missing:
            _fail_install(
                "内置插件没装齐或与接口包不兼容："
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

    stamp = [*core, _sdk_line(version, digest), *stamps]
    (runtime / PackLayout.INSTALL_STAMP).write_text("\n".join(stamp))
    _drop_seeds(root)
