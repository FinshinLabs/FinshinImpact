"""帮助服务

- 按插件清单与实例启用集聚合菜单数据源
- 单命令解析与图片渲染
"""

import threading
from pathlib import Path

from finshin_sdk import LogLevel, host_paths, lines_digest, log, plugin_catalog
from finshin_sdk.contracts import CommandHelp, FlagHelp
from finshin_sdk.domain import CommandFlag, CommandRole

from .._shared.messages import BotMessage
from ._render import HelpRenderConfig, draw_menu

# 菜单行三元组：行类型、行文本、命令清单项（非命令行留空）
_MenuRow = tuple[str, str, CommandHelp | None]

# 菜单条目三元组：行类型、左列文本、右列说明
_MenuEntry = tuple[str, str, str]

# 段与段之间的空行，只撑开留白，不参与文字宽度
_MENU_GAP: _MenuRow = ("gap", "", None)

_RENDER_LOCK = threading.Lock()
_HELP = HelpRenderConfig()


# 帮助图首尾两段全局说明，不挂任何插件
_MENU_HEAD: list[_MenuRow] = [
    ("section", "Finshin Impact 功能列表", None),
    (
        "note",
        "注：所有命令可带 -h 查看可用输入，请不要随意删除提示消息",
        None,
    ),
]
_MENU_TAIL: list[_MenuRow] = [_MENU_GAP, ("section", "未完待续", None)]

# 权限档在菜单描述尾部追加的说明，用户档不写
_ROLE_NOTE: dict[CommandRole, str] = {
    CommandRole.OWNER: "（仅主人）",
    CommandRole.ADMIN: "（需授权）",
}


def _flag_label(flag: FlagHelp) -> str:
    """拼开关在帮助图与回执上的左列文本

    - 带默认值的开关在名后跟默认值
    - 纯开关只列名
    """
    return flag.name if flag.default is None else f"{flag.name} {flag.default}"


def _build_menu_data() -> list[_MenuRow]:
    """聚合帮助菜单数据源

    - 插件段按启用序列拼接
    - 段名或说明为空时省略对应行
    - 命令行带上清单原条目
    - 每个有内容的插件块之前插一行空行
    """
    rows: list[_MenuRow] = [*_MENU_HEAD]
    for manifest in plugin_catalog():
        block: list[_MenuRow] = []
        for section in manifest.declaration.help:
            if section.section:
                block.append(("section", section.section, None))
            if section.note:
                block.append(("note", section.note, None))
            for command in section.commands:
                block.append(("command", command.cmd, command))
        if block:
            rows.append(_MENU_GAP)
            rows.extend(block)
    rows.extend(_MENU_TAIL)
    return rows


def _build_help_menu() -> tuple[
    dict[str, str], dict[str, CommandHelp], list[_MenuEntry]
]:
    """构建帮助菜单数据

    - 登记的开关每个单占一条，紧跟所属命令条目
    - 权限档说明追加在描述尾部，用户档不带
    """
    help_list: dict[str, str] = {}
    command_specs: dict[str, CommandHelp] = {}
    display_order: list[_MenuEntry] = []

    for item_type, content, command in _build_menu_data():
        if command is None:
            display_order.append((item_type, content, ""))
            continue
        desc = f"{command.desc}{_ROLE_NOTE.get(command.role, '')}"
        help_list[command.cmd] = desc
        command_specs[command.cmd] = command
        display_order.append(("command", command.cmd, desc))
        display_order.extend(
            ("flag", _flag_label(flag), flag.desc) for flag in command.flags
        )

    return help_list, command_specs, display_order


help_list, command_specs, _display_order = _build_help_menu()


def _menu_digest() -> str:
    """计算菜单内容指纹

    - 启用集与帮助文案全量参与，行序影响摘要
    - 排版参数一并参与
    """
    lines = [f"{item_type}|{label}|{note}" for item_type, label, note in _display_order]
    lines.insert(0, _layout_stamp())
    return lines_digest(lines)


def _layout_stamp() -> str:
    """把排版参数与落盘编码档拼成指纹的一段"""
    sizes = (
        _HELP.font_size,
        _HELP.line_spacing,
        _HELP.padding,
        _HELP.column_gap,
        _HELP.flag_indent,
    )
    head = "layout|" + "|".join(str(size) for size in sizes)
    return f"{head}|enc|P{_HELP.palette_colors}"


def _cache_hit(digest: str) -> bool:
    """判断帮助图缓存是否命中

    - 图片与指纹文件同在且内容一致才算命中
    """
    paths = host_paths()
    if not paths.help_image.is_file() or not paths.help_digest.is_file():
        return False
    try:
        return paths.help_digest.read_text(encoding="utf-8").strip() == digest
    except OSError:
        return False


def resolve_single_help(name: str) -> str:
    """取单命令帮助文案

    - 名字不在清单里即回格式错误
    - 开关与参数各占描述下面的一行
    """
    desc = help_list.get(name)
    if desc is None:
        return BotMessage.CMD_FORMAT_ERROR
    spec = command_specs.get(name)
    if spec is None:
        return desc
    return f"{desc}\n{_usage_lines(spec)}"


def resolve_usage_hint(name: str) -> str:
    """取单命令的用法提示

    - 头一行点命令名，其下是参数行与开关块
    - 清单没这条命令时退回格式错误
    """
    spec = command_specs.get(name)
    if spec is None:
        return BotMessage.CMD_FORMAT_ERROR
    return f"{BotMessage.CMD_USAGE_HINT.format(cmd=name)}\n{_usage_lines(spec)}"


def _usage_lines(spec: CommandHelp) -> str:
    """拼单命令的可用参数与可用开关

    - 参数行在前，开关行在后
    - -h 全命令默认支持，清单 flag 追加其后
    - 开关各占一行，名与默认值后跟清单里的说明
    - 清单没登记位置参数就不出参数行
    """
    switches = [
        f"{CommandFlag.HELP} {BotMessage.CMD_FLAG_HELP_DESC}",
        *(f"{_flag_label(flag)} {flag.desc}" for flag in spec.flags),
    ]
    lines: list[str] = []
    if spec.args:
        lines.append(BotMessage.CMD_USAGE_ARGS.format(args=spec.args))
    lines.append(BotMessage.CMD_USAGE_FLAGS.format(flags="\n".join(switches)))
    return "\n".join(lines)


def prewarm() -> None:
    """启动前按菜单指纹决定是否重画帮助图

    - 指纹相同即复用现图
    - 重画失败不阻断，首次请求时补画
    """
    digest = _menu_digest()
    try:
        with _RENDER_LOCK:
            if _cache_hit(digest):
                log("Plg.Help", LogLevel.DEBUG, "帮助菜单未变，复用缓存图片")
                return
            _render_menu(digest)
        log("Plg.Help", LogLevel.DEBUG, "帮助菜单图片已刷新")
    except Exception as e:
        log("Plg.Help", LogLevel.ERROR, "帮助菜单预热失败，首次请求时重试", e)


def generate_image() -> Path:
    """获取帮助菜单图片"""
    digest = _menu_digest()
    if _cache_hit(digest):
        return host_paths().help_image
    with _RENDER_LOCK:
        # 锁内再判一次，防两个线程都从没命中挤进来重复画图
        if _cache_hit(digest):
            return host_paths().help_image
        return _render_menu(digest)


def _render_menu(digest: str) -> Path:
    """按菜单行序出图并写指纹文件

    - 图与指纹成对落盘，缺一即判缓存未命中
    """
    paths = host_paths()
    draw_menu(_menu_cells(), _HELP, paths.font_file, paths.help_image)
    paths.help_digest.write_text(digest, encoding="utf-8")
    return paths.help_image


def _menu_cells() -> list[tuple[str, str | None]]:
    """把菜单行序转成画图的左右两列"""
    cells: list[tuple[str, str | None]] = []
    for item_type, label, note in _display_order:
        if item_type == "command":
            cells.append((f"/{label}", note))
        elif item_type == "flag":
            cells.append((f"{'':<{_HELP.flag_indent}}{label}", note))
        else:
            cells.append((label, None))
    return cells
