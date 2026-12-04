"""在线目录生成

- 一次扫描聚合账号下属于本体这一族的发行件，接口包一段，适配器按平台码升序逐段
- 插件按短名升序逐段，与适配器共用同一份接口包段
- 内置件不进目录，也不误占接口包段位
- 一只发行件一段，段内先写最新一版，再逐版写版本清单
- 已发版却取不到声明、wheel 或指纹的仓当场报错，不出半截目录
"""

import json
import sys
from typing import Any

from gen_release import (
    KEY_DISTRIBUTION,
    KEY_PLATFORM,
    KEY_PLUGIN,
    KEY_SDK_REQUIRES,
    KEY_SHA256,
    KEY_URL,
    KEY_VERSION,
    KEY_VERSIONS,
    SDK_DISTRIBUTION,
    VERSION_KEYS,
    owner,
    release_row,
    repos,
)

# 目录里的段名，与本体读目录那侧同值，两处改名必须同步
_SECTION_SDK = "sdk"
_SECTION_ADAPTER = "adapter"
_SECTION_PLUGIN = "plugin"

_SDK_ORDER = (KEY_DISTRIBUTION, KEY_VERSION, KEY_URL, KEY_SHA256)
_ADAPTER_ORDER = (KEY_PLATFORM, *_SDK_ORDER, KEY_SDK_REQUIRES)
_PLUGIN_ORDER = (KEY_PLUGIN, *_SDK_ORDER, KEY_SDK_REQUIRES)


def _lines(row: dict[str, Any], order: tuple[str, ...]) -> list[str]:
    """按固定键序把一行写成键值串"""
    return [f"{key} = {json.dumps(row[key])}" for key in order if key in row]


def _version_lines(section: str, row: dict[str, Any]) -> list[str]:
    """把版本清单写成父段下的缩进子段"""
    lines: list[str] = []
    for item in row[KEY_VERSIONS]:
        body = [f"  {line}" for line in _lines(item, VERSION_KEYS)]
        lines.extend(["", f"  [[{section}.{KEY_VERSIONS}]]", *body])

    return lines


def _dump(sdk: dict[str, Any], adapters: list[dict[str, Any]]) -> str:
    """把适配器目录写成 TOML 文本"""
    blocks = [
        f"[{_SECTION_SDK}]",
        *_lines(sdk, _SDK_ORDER),
        *_version_lines(_SECTION_SDK, sdk),
    ]
    for row in adapters:
        blocks.append("")
        blocks.append(f"[[{_SECTION_ADAPTER}]]")
        blocks.extend(_lines(row, _ADAPTER_ORDER))
        blocks.extend(_version_lines(_SECTION_ADAPTER, row))

    return "\n".join(blocks) + "\n"


def _dump_plugins(sdk: dict[str, Any], plugins: list[dict[str, Any]]) -> str:
    """把插件目录写成 TOML 文本"""
    blocks = [
        f"[{_SECTION_SDK}]",
        *_lines(sdk, _SDK_ORDER),
        *_version_lines(_SECTION_SDK, sdk),
    ]
    for row in plugins:
        blocks.append("")
        blocks.append(f"[[{_SECTION_PLUGIN}]]")
        blocks.extend(_lines(row, _PLUGIN_ORDER))
        blocks.extend(_version_lines(_SECTION_PLUGIN, row))

    return "\n".join(blocks) + "\n"


def _scan() -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    """扫描账号下所有属于本体这一族的发行件

    - 接口包一只，适配器与插件各按码升序
    """
    account = owner()
    sdk: dict[str, Any] | None = None
    adapters: list[dict[str, Any]] = []
    plugins: list[dict[str, Any]] = []
    for repo in repos(account):
        name = str(repo.get("full_name") or "")
        ref = str(repo.get("default_branch") or "")
        row, reason = release_row(name, ref)
        if row is None:
            print(f"跳过 {reason}", file=sys.stderr)
            continue
        if KEY_PLUGIN in row:
            plugins.append(row)
        elif KEY_PLATFORM in row:
            adapters.append(row)
        elif row.get(KEY_DISTRIBUTION) == SDK_DISTRIBUTION and sdk is None:
            sdk = row

    if sdk is None:
        raise RuntimeError(f"账号 {account} 下取不到 {SDK_DISTRIBUTION} 的发行件")
    if not adapters:
        raise RuntimeError(f"账号 {account} 下一只适配器都没取到")

    adapters.sort(key=lambda item: str(item[KEY_PLATFORM]))
    plugins.sort(key=lambda item: str(item[KEY_PLUGIN]))
    return sdk, adapters, plugins


def _build_all() -> tuple[str, str]:
    """生成适配器与插件两份目录文本"""
    sdk, adapters, plugins = _scan()
    return _dump(sdk, adapters), _dump_plugins(sdk, plugins)


def _build() -> str:
    """生成适配器目录文本"""
    return _build_all()[0]


def _build_plugins() -> str:
    """生成插件目录文本"""
    return _build_all()[1]


def main() -> None:
    """生成两份目录并写到指定文件"""
    if len(sys.argv) < 3:
        raise RuntimeError("用法：gen_catalog.py <适配器输出路径> <插件输出路径>")

    adapters_text, plugins_text = _build_all()
    for path, text in ((sys.argv[1], adapters_text), (sys.argv[2], plugins_text)):
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    print(
        f"目录写出：接口包见 {_SECTION_SDK} 段，"
        f"适配器见 {_SECTION_ADAPTER} 段，插件见 {_SECTION_PLUGIN} 段"
    )


if __name__ == "__main__":
    main()
