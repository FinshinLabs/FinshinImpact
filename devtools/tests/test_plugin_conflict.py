"""插件抢命令名判定的单元测试

- 只有在场的插件拿走命令名，随包件恒在场，外部件看启用集
- 插件任一命令名被拿走即整只不放行
- 同一命令名多只外部插件同时在场整组作废且不记冲突
- 装载序列与面板读到的命令名同源
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SRC_DIR = Path(__file__).resolve().parents[2] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.domain import CommandTaken, PluginClaim
from services.env_setup import deps_manifest
from system import plugin_manifest
from system.plugin_roster import resolve_claims
from utils.plugin import _manifest

_HEAD = """from finshin_sdk.contracts import CommandHelp, PluginDeclaration, SectionHelp
{priority_import}
DECLARATION = PluginDeclaration(
    title="{name}",
    summary="命令名抢占用例",
    assets=(),
    help=(SectionHelp(section="样例", commands=({commands})),){priority},
)
"""
_COMMAND = 'CommandHelp(cmd="{cmd}", desc="回一声"),'


def _write(
    root: Path,
    kind: str,
    name: str,
    cmds: tuple[str, ...],
    *,
    priority: str = "",
) -> None:
    """在源码仓根下造一只声明命令名的插件"""
    repo = root / "finshin" / kind / name
    code = repo / "src"
    code.mkdir(parents=True)
    (repo / "pyproject.toml").write_text(
        "[project]\n"
        f'name = "finshin-{kind}-{name}"\n'
        'version = "0"\n'
        'dependencies = ["finshin-sdk>=0.4.0,<0.5.0"]\n',
        encoding="utf-8",
    )
    commands = "".join(_COMMAND.format(cmd=cmd) for cmd in cmds)
    (code / "declaration.py").write_text(
        _HEAD.format(
            name=name,
            commands=commands,
            priority_import=(
                "from finshin_sdk.domain import PluginPriority\n" if priority else ""
            ),
            priority=f", priority=PluginPriority.{priority}" if priority else "",
        ),
        encoding="utf-8",
    )
    (code / "entry.py").write_text(
        "from finshin_sdk.contracts import (\n"
        "    BasePlugin,\n"
        "    PluginContract,\n"
        "    SourceDeclaration,\n"
        ")\n\n\n"
        "class EmptyPlugin(BasePlugin):\n"
        "    def contract(self) -> PluginContract:\n"
        '        return PluginContract(source=SourceDeclaration(title="", sections=()))\n\n\n'
        "Plugin = EmptyPlugin\n",
        encoding="utf-8",
    )


def _claim(name: str, *cmds: str, bundled: bool = False) -> PluginClaim:
    """造一条判定入参"""
    return PluginClaim(name=name, commands=cmds, bundled=bundled)


def _command_map(manifests: list) -> dict[str, tuple[str, ...]]:
    """按加载记录取命令名集合"""
    return {
        manifest.name: tuple(
            command.cmd
            for section in manifest.declaration.help
            for command in section.commands
        )
        for manifest in manifests
    }


class TestClaimPolicy(unittest.TestCase):
    """判定本身：谁拿走、谁作废、谁记冲突"""

    def test_single_present_keeps_own_commands(self) -> None:
        """命令名没人抢时自己拿走，也不记冲突"""
        allowed, conflicts = resolve_claims(
            [_claim("extra", "ping")], frozenset({"extra"})
        )

        self.assertEqual(allowed, frozenset({"extra"}))
        self.assertEqual(conflicts, {})

    def test_two_externals_present_together_void_group(self) -> None:
        """同一命令名两只表外插件同时在场整组作废且不记冲突

        - 这条挡的是用户手改状态文件把互斥的两只一起勾上
        """
        allowed, conflicts = resolve_claims(
            [_claim("first", "ping"), _claim("second", "ping")],
            frozenset({"first", "second"}),
        )

        self.assertEqual(allowed, frozenset())
        self.assertEqual(conflicts, {})

    def test_command_taken_from_other_plugin(self) -> None:
        """随包件或先在场那只拿走同名命令，后来者整只不放行并记冲突"""
        cases = (
            (
                [_claim("help", "history", bundled=True), _claim("extra", "history")],
                frozenset({"extra"}),
                "help",
                "extra",
            ),
            (
                [_claim("first", "ping"), _claim("later", "ping")],
                frozenset({"first"}),
                "first",
                "later",
            ),
        )
        for claims, present, winner, loser in cases:
            with self.subTest(winner=winner):
                allowed, conflicts = resolve_claims(claims, present)
                self.assertEqual(allowed, frozenset({winner}))
                self.assertEqual(
                    conflicts,
                    {loser: (CommandTaken(claims[0].commands[0], claimant=winner),)},
                )

    def test_bundled_internal_clash_not_marked(self) -> None:
        """随包表内两只抢同一个命令名属本体自己的账，两只都放行也不记冲突"""
        allowed, conflicts = resolve_claims(
            [
                _claim("help", "clear", bundled=True),
                _claim("grant", "clear", bundled=True),
            ],
            None,
        )

        self.assertEqual(allowed, frozenset({"help", "grant"}))
        self.assertEqual(conflicts, {})

    def test_one_taken_command_voids_whole_plugin(self) -> None:
        """多条命令里只有一条被拿走，整只也不放行"""
        allowed, conflicts = resolve_claims(
            [
                _claim("help", "history", bundled=True),
                _claim("extra", "ping", "history"),
            ],
            frozenset({"extra"}),
        )

        self.assertNotIn("extra", allowed)
        self.assertEqual(
            conflicts, {"extra": (CommandTaken("history", claimant="help"),)}
        )


class TestLoaderRefusal(unittest.TestCase):
    """装载序列：判定挡住的插件不进序列"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        _write(self.root, "bundled", "help", ("history",), priority="FIRST")
        _write(self.root, "plugin", "first", ("ping",))
        _write(self.root, "plugin", "second", ("ping",))
        patcher = patch.object(plugin_manifest, "ROOT_DIR", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        installed = patch.object(plugin_manifest, "_installed_plugins", list)
        installed.start()
        self.addCleanup(installed.stop)
        self.state = self.root / "profile.json"

    def _picked(self) -> list[str]:
        """取本次装载序列的插件名"""
        return [m.name for m in _manifest._enabled_manifests(self.state)]

    def test_clashing_pair_neither_loads(self) -> None:
        """状态文件同时勾上互斥的两只，两只都不装载"""
        self.state.write_text(
            '{"plugins": {"enabled": ["first", "second"]}}', encoding="utf-8"
        )

        self.assertEqual(self._picked(), ["help"])

    def test_single_side_loads(self) -> None:
        """只勾其中一只即正常装载"""
        self.state.write_text('{"plugins": {"enabled": ["first"]}}', encoding="utf-8")

        self.assertEqual(self._picked(), ["help", "first"])

    def test_bundled_command_beats_external(self) -> None:
        """表外插件声明了随包件已拿走的命令名，勾上也不装载"""
        _write(self.root, "plugin", "shadow", ("history",))
        self.state.write_text('{"plugins": {"enabled": ["shadow"]}}', encoding="utf-8")

        self.assertEqual(self._picked(), ["help"])


class TestTwoReadersAgree(unittest.TestCase):
    """命令名集合：面板与装载序列同源"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)
        patcher = patch.object(plugin_manifest, "ROOT_DIR", self.root)
        patcher.start()
        self.addCleanup(patcher.stop)
        installed = patch.object(plugin_manifest, "_installed_plugins", list)
        installed.start()
        self.addCleanup(installed.stop)
        self.state = self.root / "profile.json"

    def test_same_commands_on_good_manifest(self) -> None:
        _write(self.root, "bundled", "help", ("history", "clear"), priority="FIRST")
        _write(self.root, "plugin", "extra", ())
        self.state.write_text('{"plugins": {"enabled": ["extra"]}}', encoding="utf-8")

        rows = _command_map(deps_manifest.load_manifests())
        picked = _command_map(_manifest._enabled_manifests(self.state))

        self.assertEqual(rows, picked)
        self.assertEqual(rows["help"], ("history", "clear"))

    def test_both_skip_declaration_with_bad_shape(self) -> None:
        """命令缺说明时整只拒收，两份读取都不会只在一侧成立"""
        _write(self.root, "bundled", "help", ("history",))
        target = self.root / "finshin" / "bundled" / "help" / "src" / "declaration.py"
        target.write_text(
            target.read_text(encoding="utf-8").replace(
                'CommandHelp(cmd="history", desc="回一声")',
                'CommandHelp(cmd="history", desc="")',
            ),
            encoding="utf-8",
        )

        rows = _command_map(deps_manifest.load_manifests())
        picked = _command_map(_manifest._enabled_manifests(self.state))

        self.assertEqual(rows, {})
        self.assertEqual(picked, {})


if __name__ == "__main__":
    unittest.main()
