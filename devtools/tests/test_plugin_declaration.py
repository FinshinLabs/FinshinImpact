"""插件代码声明读取的单元测试

- 代码声明只执行 finshin_sdk 导入、赋值与 def
- 每次重新读取，不执行插件主体，也不缓存
- 缺文件、形状错误与档位类型不对均拒收
- 骨架之外的一切顶层语句都当场报错
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))

from system.profile_env import set_profile

set_profile("tg.000000")

from finshin_sdk.domain import CommandRole, PluginPriority
from finshin_sdk.exceptions import BotError
from system import plugin_declaration

_HEAD = """from finshin_sdk.contracts import CommandHelp, PluginDeclaration, SectionHelp

TITLE = "样例"

DECLARATION = PluginDeclaration(
    title=TITLE,
    summary="代码声明用例",
    assets=(),
    help=(SectionHelp(section="样例", commands=(CommandHelp(cmd="demo", desc="演示"),)),),
)
"""


def _write_code(plugin_dir: Path, source: str = _HEAD) -> Path:
    """写一份插件代码声明并交出文件路径"""
    plugin_dir.mkdir(parents=True, exist_ok=True)
    path = plugin_dir / "declaration.py"
    path.write_text(source, encoding="utf-8")
    return path


class PluginDeclarationCase(unittest.TestCase):
    """代码声明读取的公共脚手架"""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name)

    def _reject(self, source: str, expected: str) -> None:
        path = _write_code(self.root / "demo", source)
        with self.assertRaises(plugin_declaration.PluginDeclarationError) as caught:
            plugin_declaration.read_declaration_file(path)
        message = str(caught.exception)
        self.assertIn("declaration.py:", message)
        self.assertIn(expected, message)


class TestCodePolicy(PluginDeclarationCase):
    """顶层语句、默认值与装饰器的准入规则"""

    def test_sdk_imports_assignments_and_functions_pass(self) -> None:
        """接口包导入、普通赋值与本地函数都可用"""
        source = """from finshin_sdk.contracts import CommandHelp, PluginDeclaration

def mark(value):
    return value

@mark
def default():
    return "默认值"

DECLARATION = PluginDeclaration(title="样例", summary=default(), assets=(), help=())
"""
        path = _write_code(self.root / "demo", source)

        declaration = plugin_declaration.read_declaration_file(path)

        self.assertEqual(declaration.summary, "默认值")

    def test_disallowed_code_shapes_are_refused(self) -> None:
        """非接口包导入、顶层调用、函数内导入、私有名、外部默认值与外部装饰器一律拒收"""
        cases = (
            ("import os\nDECLARATION = None\n", "只许导入 finshin_sdk"),
            ("print('跑一下')\n", "顶层只许"),
            ("def load():\n    import os\n", "只许在顶层导入"),
            ("_hidden = 1\n", "赋值目标只许普通名字"),
            ("def load(value=open('x')):\n    return value\n", "不许调用 open"),
            ("@staticmethod\ndef load():\n    pass\n", "不许访问 staticmethod"),
        )
        for source, expected in cases:
            with self.subTest(expected=expected):
                self._reject(source, expected)


class TestDeclarationShape(PluginDeclarationCase):
    """加载记录各层容器的真实形状"""

    def test_full_shape_is_preserved(self) -> None:
        """标题、资源、命令、开关与权限原样保留"""
        source = """from finshin_sdk.contracts import CommandHelp, FlagHelp, PluginDeclaration, SectionHelp
from finshin_sdk.domain import CommandRole

DECLARATION = PluginDeclaration(
    title="工具",
    summary="一组工具",
    assets=("playwright chromium",),
    help=(SectionHelp(section="样例", note="说明", commands=(CommandHelp(
        cmd="demo",
        desc="演示",
        args="内容",
        role=CommandRole.ADMIN,
        flags=(FlagHelp("-n", "次数", 2), FlagHelp("-i", "开关")),
    ),)),),
)
"""
        path = _write_code(self.root / "demo", source)

        declaration = plugin_declaration.read_declaration_file(path)
        command = declaration.help[0].commands[0]

        self.assertEqual(declaration.assets, ("playwright chromium",))
        self.assertEqual(
            (command.cmd, command.args, command.role),
            ("demo", "内容", CommandRole.ADMIN),
        )
        self.assertEqual(
            [(flag.name, flag.default) for flag in command.flags],
            [("-n", 2), ("-i", None)],
        )

    def test_priority_must_be_the_enum(self) -> None:
        """档位只认枚举，文本与整数都拒收"""
        for value in ('"FIRST"', "0"):
            with self.subTest(value=value):
                self._reject(
                    "from finshin_sdk.contracts import PluginDeclaration\n"
                    f'DECLARATION = PluginDeclaration(title="a", summary="b", '
                    f"assets=(), help=(), priority={value})\n",
                    "priority 必须是 PluginPriority",
                )

        source = """from finshin_sdk.contracts import PluginDeclaration
from finshin_sdk.domain import PluginPriority

DECLARATION = PluginDeclaration(
    title="a", summary="b", assets=(), help=(), priority=PluginPriority.LAST
)
"""
        path = _write_code(self.root / "demo", source)

        self.assertEqual(
            plugin_declaration.read_declaration_file(path).priority,
            PluginPriority.LAST,
        )

    def test_wrong_containers_are_refused(self) -> None:
        """列表代替元组、错误段类型与错误命令类型均拒收"""
        sources = (
            'PluginDeclaration(title="a", summary="b", assets=[], help=())',
            'PluginDeclaration(title="a", summary="b", assets=(), help=[SectionHelp(section="x")])',
            'PluginDeclaration(title="a", summary="b", assets=(), help=(None,))',
            'PluginDeclaration(title="a", summary="b", assets=(), help=(SectionHelp(section="x", commands=(None,)),))',
        )
        for expression in sources:
            with self.subTest(expression=expression):
                self._reject(
                    f"from finshin_sdk.contracts import PluginDeclaration, SectionHelp\nDECLARATION = {expression}\n",
                    "必须",
                )

    def test_bad_flag_default_is_refused(self) -> None:
        """真假值、空文本与数组不能当开关默认值"""
        for default in ("True", '""', "[]"):
            with self.subTest(default=default):
                source = f"""from finshin_sdk.contracts import CommandHelp, FlagHelp, PluginDeclaration, SectionHelp

DECLARATION = PluginDeclaration(
    title="a",
    summary="b",
    assets=(),
    help=(SectionHelp(section="x", commands=(CommandHelp(
        cmd="demo", desc="演示", flags=(FlagHelp("-n", "次数", {default}),)
    ),)),),
)
"""
                self._reject(source, "开关默认值")

    def test_bad_flag_name_is_refused(self) -> None:
        """开关名不带短横线即拒收"""
        source = """from finshin_sdk.contracts import CommandHelp, FlagHelp, PluginDeclaration, SectionHelp

DECLARATION = PluginDeclaration(
    title="a",
    summary="b",
    assets=(),
    help=(SectionHelp(section="x", commands=(CommandHelp(
        cmd="demo", desc="演示", flags=(FlagHelp("n", "次数"),)
    ),)),),
)
"""
        self._reject(source, "开关名或说明不合法")


class TestErrorFamily(unittest.TestCase):
    """插件声明异常归入本机自定义异常族"""

    def test_declaration_errors_are_bot_errors(self) -> None:
        """两档声明异常都从自定义异常基类继承，不再是 ValueError"""
        for error_type in (
            plugin_declaration.PluginDeclarationError,
            plugin_declaration.PluginSdkError,
        ):
            with self.subTest(error_type=error_type.__name__):
                self.assertTrue(issubclass(error_type, BotError))
                self.assertFalse(issubclass(error_type, ValueError))
                self.assertEqual(str(error_type("样例详情")), "样例详情")


class TestReadIsolation(PluginDeclarationCase):
    """声明读取不缓存，也不执行插件主体"""

    def test_repeated_reads_see_file_changes(self) -> None:
        """同一文件改过标题后，下一次读取立即拿到新值"""
        path = _write_code(self.root / "demo")

        first = plugin_declaration.read_declaration_file(path)
        _write_code(
            self.root / "demo",
            _HEAD.replace('TITLE = "样例"', 'TITLE = "新标题"'),
        )
        second = plugin_declaration.read_declaration_file(path)

        self.assertEqual((first.title, second.title), ("样例", "新标题"))

    def test_plugin_body_is_not_executed(self) -> None:
        """入口文件故意抛错也不影响代码声明读取"""
        path = _write_code(self.root / "demo")
        (self.root / "demo" / "plugin.py").write_text(
            "raise RuntimeError('不许执行')\n", encoding="utf-8"
        )

        declaration = plugin_declaration.read_declaration_file(path)

        self.assertEqual(declaration.title, "样例")

    def test_runtime_error_reports_source_line(self) -> None:
        """声明执行报错时指出文件内对应行"""
        source = """from finshin_sdk.contracts import PluginDeclaration

def build():
    return 1 / 0

DECLARATION = PluginDeclaration(title=build(), summary="b", assets=(), help=())
"""
        path = _write_code(self.root / "demo", source)
        with self.assertRaises(plugin_declaration.PluginDeclarationError) as caught:
            plugin_declaration.read_declaration_file(path)

        self.assertIn("declaration.py:4:", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
