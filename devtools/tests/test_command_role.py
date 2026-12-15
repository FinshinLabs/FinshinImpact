"""命令权限声明的单元测试

- 覆盖帮助图描述尾部的权限说明
- 覆盖装配期的代码声明与守卫比对
- 随仓三只插件的声明与守卫对得上
"""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk import bind_plugin_catalog
from utils.plugin import _manifest

bind_plugin_catalog(_manifest.instance_enabled_manifests)

from exceptions import PluginRoleError
from finshin_bundled_help._internal.menu import data
from finshin_sdk import CommandMatch, require_role
from finshin_sdk.contracts import (
    BundledTools,
    CommandHelp,
    MessageRoute,
    PluginDeclaration,
    PluginManifestDTO,
    SectionHelp,
)
from finshin_sdk.domain import CommandRole
from finshin_sdk.domain.ids import PrincipalKey, UserId
from utils.plugin import _register


def _manifest_of(cmd: str, role: CommandRole) -> PluginManifestDTO:
    """造一份只含单条命令声明的加载记录"""
    declaration = PluginDeclaration(
        title="演示",
        summary="演示",
        assets=(),
        help=(
            SectionHelp(
                section="工具",
                commands=(CommandHelp(cmd=cmd, desc="演示命令", role=role),),
            ),
        ),
    )
    return PluginManifestDTO(
        name="demo",
        deps=(),
        declaration=declaration,
        entry="finshin_bundled_help",
    )


def _routes(name: str, limit: CommandRole | None) -> tuple[MessageRoute, ...]:
    """造一条带命令头的路由，limit 为空即不带守卫"""

    async def handler(raw: object, ctx: object) -> None:
        """占位处理函数"""

    guarded = handler if limit is None else require_role(limit)(handler)
    return (MessageRoute(CommandMatch(name), guarded),)


class TestMenuRoleNote(unittest.TestCase):
    """帮助图描述尾部的权限说明"""

    def setUp(self) -> None:
        self.addCleanup(bind_plugin_catalog, _manifest.instance_enabled_manifests)

    def _desc(self, role: CommandRole) -> str:
        manifest = _manifest_of("md", role)
        bind_plugin_catalog(lambda: [manifest])
        help_list, specs, _ = data._build_help_menu()
        self.assertEqual(specs["md"].role, role)
        return help_list["md"]

    def test_role_note_in_desc(self) -> None:
        """主人与需授权两档各带说明，成员档不写"""
        cases = (
            (CommandRole.OWNER, "演示命令（仅主人）"),
            (CommandRole.ADMIN, "演示命令（需授权）"),
            (CommandRole.MEMBER, "演示命令"),
        )
        for role, want in cases:
            with self.subTest(role=role):
                self.assertEqual(self._desc(role), want)


class TestRoleCheck(unittest.TestCase):
    """装配期的代码声明与守卫比对"""

    def test_declared_owner_with_owner_guard_passes(self) -> None:
        _register._check_roles(
            _manifest_of("wipe", CommandRole.OWNER),
            _routes("wipe", CommandRole.OWNER),
        )

    def test_declared_owner_without_guard_fails(self) -> None:
        with self.assertRaises(PluginRoleError):
            _register._check_roles(
                _manifest_of("wipe", CommandRole.OWNER), _routes("wipe", None)
            )

    def test_guard_mismatch_fails(self) -> None:
        """守卫档低于声明或成员命令带守卫都报错"""
        cases = (
            (CommandRole.OWNER, CommandRole.ADMIN),
            (CommandRole.MEMBER, CommandRole.ADMIN),
        )
        for declared, guard in cases:
            with self.subTest(declared=declared, guard=guard):
                with self.assertRaises(PluginRoleError):
                    _register._check_roles(
                        _manifest_of("wipe", declared), _routes("wipe", guard)
                    )

    def test_undeclared_route_without_guard_passes(self) -> None:
        _register._check_roles(
            _manifest_of("wipe", CommandRole.MEMBER), _routes("other", None)
        )


class _NoopGrants:
    """不落任何数据的授权仓储"""

    async def grant(
        self, user: UserId, granted_by: PrincipalKey, expires_at: float | None = None
    ) -> bool:
        return False

    async def revoke(self, user: UserId) -> bool:
        return False

    async def list_active(self) -> tuple[UserId, ...]:
        return ()


async def _repo_of(repo: _NoopGrants) -> _NoopGrants:
    """授权仓储的异步取值替身"""
    return repo


class TestBuiltinManifests(unittest.TestCase):
    """随仓三只插件的声明与守卫对得上"""

    def test_builtin_plugins_pass_the_check(self) -> None:
        tools = BundledTools(grants=lambda: _repo_of(_NoopGrants()))
        for manifest in _manifest._enabled_manifests(Path("unused")):
            plugin = _register._load_plugin(manifest)
            plugin.bind_config(SimpleNamespace(data_dir=Path("data")))
            plugin.bind_bundled_tools(tools)
            _register._check_roles(manifest, plugin.contract().routes)


if __name__ == "__main__":
    unittest.main()
