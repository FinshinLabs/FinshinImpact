"""扫描器自检的单元测试

- 十四个分节各备一份故意违规的样本，防判据空转与包路径搬家后静默失效
- 违规条目的分节名必须在 SECTIONS 内，防字面量改写错位
- 每个分节名在 coding-style 都有同名开头的小节标题，防文档改节名后命令行与豁免指空
- 回调形参四条判据各命中一次，业务协程与已合规写法不误报
- 日志消息串留占位往后传参判硬性，就地拼好与百分号当单位不误报
- CHANGELOG 载体三类判据各命中一次，合规样张零条目
- 文档写法两条判据各命中一次，代码区里的链接字面不报
- 分号只放行 docstring 里单个分号的引用形状，md 围栏与行内代码段照报
- 文案类判据只收 XxxMessage，同文件的行为枚举不按文案查
- 插件裸写话术只查非文案模块，定义 XxxMessage 类的文件不报
- 模块级别名按消费者定私有性，类型构造与被他模块取用的别名不判
- 门面出口六类硬性各命中一次：私有模块转发公开符号、惰性表指向公开模块、包外经门面取公开子模块符号、声明 `__all__`、门面裸导入、包外取门面私有名
- 门面自用导入未在本文件引用报硬性，字符串注解里的前向引用算已用
- 门面再导出无包外生产消费者报待核，取用方与惰性表键都算出口面
- 枚举 auto 只在进入排序比较时提示写死数字，只判相等不报
- 连续裸常量只按大写名成组，小写对象赋值会断开分组
- 协议类体声明的属性注解与方法名禁 `_` 起头，公开成员不误报
- 豁免清单只罩待核，路径可写通配符，本轮装载到的路径没命中才判失效转硬性
- devtools 树可直连私有模块：不报越界，其引用不把 src 公共名算成对外
- 扫描目标路径写错即报错退出
"""

import io
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import check_coding_style
from _style_checks import (
    SECTIONS,
    Finding,
    ImportGraph,
    Waiver,
    load_files,
    load_waivers,
    run_checks,
)
from check_coding_style import _filter_findings, _judged_dead

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent.parent


def _skeleton(rel: str) -> str:
    """按规范写好的文件头，样本只留本分节那一处违规"""
    return f'# {rel}\n"""定位\n\n- 说明\n"""\n\n'


_CLASS_DOC = '    """定位\n\n    - 说明\n    """\n\n'
_METHOD_DOC = '        """定位\n\n        - 说明\n        """\n'
_FUNC_DOC = '    """定位\n\n    - 说明\n    """\n'

# 样本里的模块级符号一律带 `_` 前缀，避开命名分节的连带条目
_USE = "_USE = None\n"

# 临时树按主仓形状带一份改名声明，样本里的点分模块名才与现码同形
_PYPROJECT_REL = "pyproject.toml"
_ROOT_DECLARATION = '[tool.setuptools]\npackage-dir = {"" = "src"}\n'


def _message_enum(rel: str, cls: str, member: str, text: str) -> tuple[str, str]:
    """造一份文案域样本，成员与使用位注释齐全"""
    return (
        rel,
        _skeleton(rel)
        + "from enum import StrEnum\n\n\n"
        + f"class {cls}(StrEnum):\n{_CLASS_DOC}\n"
        + f'    # 使用位置\n    {member} = "{text}"\n',
    )


# 每个分节一组样本，键必须是 SECTIONS 里的分节名
_SAMPLES: dict[str, tuple[tuple[str, str], ...]] = {
    "文件骨架": (
        ("src/ui/_probe_skel.py", '# _other.py\n"""定位\n\n- 说明\n"""\n' + _USE),
    ),
    "拆分粒度": (
        (
            "src/ui/_probe_split.py",
            _skeleton("src/ui/_probe_split.py")
            + "class _Wide:\n"
            + _CLASS_DOC
            + "".join(
                f"    def m{i}(self) -> None:\n{_METHOD_DOC}\n        pass\n"
                for i in range(13)
            ),
        ),
    ),
    "Docstring": (
        (
            "src/ui/_probe_doc.py",
            _skeleton("src/ui/_probe_doc.py")
            + 'def _go() -> None:\n    """标题：解释\n    没有破折号起头\n    """\n',
        ),
    ),
    "注释": (
        (
            "src/ui/_probe_cmt.py",
            _skeleton("src/ui/_probe_cmt.py")
            + "_VALUE = 1\n\n# 一句话说完；再来一句\n_OTHER = 2\n",
        ),
    ),
    "命名与门面导出": (
        (
            "src/ui/_probe_a.py",
            _skeleton("src/ui/_probe_a.py") + "class _Hidden:\n" + _CLASS_DOC,
        ),
        (
            "src/ui/_probe_b.py",
            _skeleton("src/ui/_probe_b.py")
            + "from ._probe_a import _Hidden\n\n_USE = _Hidden\n",
        ),
        (
            "src/ui/_probe_protocol.py",
            _skeleton("src/ui/_probe_protocol.py")
            + "from typing import Protocol\n\n\n"
            + "class _Store(Protocol):\n"
            + _CLASS_DOC
            + "    _config: object\n",
        ),
    ),
    "魔法数字与字符串": (
        (
            "src/ui/_probe_magic.py",
            _skeleton("src/ui/_probe_magic.py")
            + f"def _go() -> int:\n{_FUNC_DOC}    return 42\n",
        ),
        (
            "src/ui/_probe_link.py",
            _skeleton("src/ui/_probe_link.py")
            + '_URL = "https://example.invalid/page"\n',
        ),
    ),
    "枚举": (
        (
            "src/core/_probe_enum.py",
            _skeleton("src/core/_probe_enum.py")
            + "from enum import IntEnum\n\n\nclass _Level(IntEnum):\n"
            + _CLASS_DOC
            + "    LOW = 10\n    HIGH = 10\n",
        ),
    ),
    "日志与文案": (
        (
            "src/ui/_probe_text.py",
            _skeleton("src/ui/_probe_text.py")
            + 'from utils import get_logger\n\n_logger = get_logger("Probe")\n\n\n'
            + f"def _go() -> None:\n{_FUNC_DOC}"
            + '    _logger.warning("注意一下")\n',
        ),
    ),
    "文案类": (
        ("src/skin/__init__.py", _skeleton("src/skin/__init__.py")),
        (
            "src/skin/messages/__init__.py",
            _skeleton("src/skin/messages/__init__.py")
            + "from ._extra import ExtraMessage\nfrom ._other import OtherMessage\n",
        ),
        _message_enum("src/skin/messages/_other.py", "OtherMessage", "START", "启动"),
        _message_enum("src/skin/messages/_extra.py", "ExtraMessage", "GO", "启动"),
    ),
    "回调形参": (
        (
            "src/ui/_probe_cb.py",
            _skeleton("src/ui/_probe_cb.py")
            + "from aiogram.types import Message\n\n\n"
            + f"async def _go(message: Message) -> None:\n{_FUNC_DOC}",
        ),
    ),
    "类型注解": (
        (
            "src/ui/_probe_type.py",
            _skeleton("src/ui/_probe_type.py")
            + "_VALUE = 1  # type: ignore\n\n\n"
            + f"def _go(x):\n{_FUNC_DOC}    return x\n",
        ),
    ),
    "导入": (
        (
            "src/ui/_probe_imp.py",
            _skeleton("src/ui/_probe_imp.py")
            + "from ui._probe_other import Thing\n\n_USE = Thing\n",
        ),
    ),
    "文档写法": (
        ("docs/_probe_semi.md", "- 一句话说完；再来一句\n"),
        ("docs/_probe_fence.md", '```powershell\npy -3 -c "a=1; b=2"\n```\n'),
        (
            "docs/_probe_link.md",
            "[文字](_probe_link_target.md)\n`[文字](no_such_file.md)`\n",
        ),
        ("docs/_probe_link_target.md", "被活链指向的样张。\n"),
        ("docs/_probe_dead.md", "[文字](_no_such_target.md)\n"),
    ),
    "按钮样式": (
        (
            "src/skin/qss/_probe_btn.py",
            'QSS = """\nQPushButton#probe {\n    color: #FFFFFF;\n}\n"""\n',
        ),
    ),
}

# 样本共用的包门面，只为把点分模块名解析出来
_PKG_INITS: tuple[str, ...] = (
    "src/ui/__init__.py",
    "src/core/__init__.py",
    "src/ui/__init__.py",
    "src/skin/__init__.py",
    "src/skin/messages/__init__.py",
)

# 分节名到细则册小节标题的对应，多个分节可落同一步
_SECTION_DOCS: dict[str, str] = {
    "文件骨架": "1. 骨架",
    "拆分粒度": "2. 拆分",
    "Docstring": "7. 注释与 docstring",
    "注释": "7. 注释与 docstring",
    "命名与门面导出": "5. 命名",
    "魔法数字与字符串": "10. 枚举与常量",
    "枚举": "10. 枚举与常量",
    "日志与文案": "8. 文案",
    "文案类": "8. 文案",
    "回调形参": "6. 注解",
    "类型注解": "6. 注解",
    "导入": "9. 导入",
    "文档写法": "12. 收尾",
    "按钮样式": "11. 按钮",
}


def _scan(
    samples: list[tuple[str, str]], targets: tuple[str, ...] = ("src",)
) -> dict[str, list[str]]:
    """在临时树里落样本并跑全量检查，按分节归名"""
    tree: dict[str, str] = {rel: _skeleton(rel) for rel in _PKG_INITS}
    tree[_PYPROJECT_REL] = _ROOT_DECLARATION
    tree.update(dict(samples))
    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw)
        for rel, source in tree.items():
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, encoding="utf-8")
        files = load_files(root, [root / part for part in targets])
        findings = run_checks(files, ImportGraph(files))
    bucket: dict[str, list[str]] = {}
    for item in findings:
        bucket.setdefault(item.section, []).append(item.message)
    return bucket


class TestSectionLive(unittest.TestCase):
    """每个分节都真的能出条目"""

    def test_fixture_keys_match_sections(self) -> None:
        """样本表与分节名单双向对齐，改名即红"""
        self.assertEqual(set(_SAMPLES), set(SECTIONS))

    def test_every_section_fires(self) -> None:
        """逐分节断言样本命中，判据脱节即红"""
        for section in SECTIONS:
            with self.subTest(section=section):
                bucket = _scan(list(_SAMPLES[section]))
                self.assertTrue(
                    bucket.get(section),
                    f"分节「{section}」的样本没有命中，判据可能已脱节",
                )

    def test_link_home_rule_fires(self) -> None:
        """链接归家细则单独也能出条目，判据脱节即红"""
        samples = [
            item for item in _SAMPLES["魔法数字与字符串"] if "_probe_link" in item[0]
        ]
        bucket = _scan(samples)
        messages = [msg for items in bucket.values() for msg in items]
        self.assertTrue(
            [msg for msg in messages if "在线地址裸写在家外" in msg],
            f"链接归家细则没命中：{messages}",
        )

    def test_section_names_have_doc_headings(self) -> None:
        """分节名与细则册小节标题对得上"""
        self.assertEqual(set(_SECTION_DOCS), set(SECTIONS))
        headings = {
            line.removeprefix("## ").strip()
            for line in (_ROOT / "docs/coding-style-details.md")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.startswith("## ")
        }
        for section, title in _SECTION_DOCS.items():
            self.assertIn(title, headings, f"分节 {section} 找不到小节 {title}")

    def test_section_names_are_known(self) -> None:
        """条目分节名必须在名单内，防字面量改写错位"""
        fired: set[str] = set()
        for samples in _SAMPLES.values():
            fired.update(_scan(list(samples)))
        for section in fired:
            with self.subTest(section=section):
                self.assertIn(section, SECTIONS)


class TestEnumAuto(unittest.TestCase):
    """auto 只在枚举进入排序比较时才提示写死数字"""

    def _messages(self, compare: str) -> list[str]:
        source = (
            _skeleton("src/core/_probe_enum_auto.py")
            + "from enum import IntEnum, auto\n\n\n"
            + "class _Level(IntEnum):\n"
            + _CLASS_DOC
            + "    LOW = auto()\n    HIGH = auto()\n\n\n"
            + "def _pick(level: _Level) -> bool:\n"
            + _FUNC_DOC
            + f"    return {compare}\n"
        )
        return _scan([("src/core/_probe_enum_auto.py", source)]).get("枚举", [])

    def test_equality_keeps_auto(self) -> None:
        """只判相等不算比大小，auto 不提示"""
        messages = self._messages("level == _Level.LOW")
        self.assertEqual([m for m in messages if "auto()" in m], [])

    def test_ordering_flags_auto(self) -> None:
        """进入小于比较才算比大小，两个 auto 成员都提示"""
        messages = self._messages("level < _Level.HIGH")
        self.assertEqual(len([m for m in messages if "auto()" in m]), 2)


class TestConstantScatter(unittest.TestCase):
    """连续裸常量只按大写名成组"""

    def _messages(self, body: str) -> list[str]:
        source = _skeleton("src/ui/_probe_constant_scatter.py") + body
        return _scan([("src/ui/_probe_constant_scatter.py", source)]).get(
            "命名与门面导出", []
        )

    def test_lowercase_assignment_breaks_group(self) -> None:
        """小写对象赋值不算常量，不把相邻常量接成连续组"""
        messages = self._messages("_logger = object()\n_A = 1\n\n_B = 2\n")
        self.assertEqual([m for m in messages if "裸常量" in m], [])

    def test_three_upper_constants_flag(self) -> None:
        """三个未分组大写常量仍报堆积"""
        messages = self._messages("_A = 1\n_B = 2\n_C = 3\n")
        self.assertEqual(len([m for m in messages if "裸常量" in m]), 1)


class TestProtocolMembers(unittest.TestCase):
    """协议类体声明的成员禁 `_` 起头"""

    def _messages(self, body: str) -> list[str]:
        source = (
            _skeleton("src/ui/_probe_protocol.py")
            + "from typing import Protocol\n\n\n"
            + "class _Store(Protocol):\n"
            + _CLASS_DOC
            + body
        )
        return _scan([("src/ui/_probe_protocol.py", source)]).get("命名与门面导出", [])

    def test_private_annotation_flags_once(self) -> None:
        """旧协议形状的私有属性注解命中一次"""
        messages = self._messages("    _config: object\n")
        self.assertEqual(len([m for m in messages if "协议类" in m]), 1)

    def test_private_method_flags_once(self) -> None:
        """私有方法名同判，命中一次"""
        messages = self._messages("    def _load(self) -> None: ...\n")
        self.assertEqual(len([m for m in messages if "协议类" in m]), 1)

    def test_dunder_magic_name_silent(self) -> None:
        """双下划线包边的魔术方法名零条目"""
        messages = self._messages("    def __len__(self) -> int: ...\n")
        self.assertEqual([m for m in messages if "协议类" in m], [])

    def test_double_leading_underscore_flags_once(self) -> None:
        """前双后单的双下划线私有名仍命中一次"""
        messages = self._messages("    __secret: object\n")
        self.assertEqual(len([m for m in messages if "协议类" in m]), 1)

    def test_public_members_silent(self) -> None:
        """公开属性与方法零条目"""
        messages = self._messages(
            "    config: object\n\n    def load(self) -> None: ...\n"
        )
        self.assertEqual([m for m in messages if "协议类" in m], [])


class TestMessageClasses(unittest.TestCase):
    """文案类判据只收 XxxMessage"""

    def test_behavior_enum_not_checked_as_message(self) -> None:
        """同文件的行为枚举不触发文案命名与成员注释检查"""
        source = (
            _skeleton("src/skin/messages/_misc.py")
            + "from enum import StrEnum\n\n\n"
            + "class ToolbarKey(StrEnum):\n"
            + _CLASS_DOC
            + '    CLEAR = "clear"\n\n\n'
            + "class MiscMessage:\n"
            + _CLASS_DOC
            + '    # 使用位置\n    LABEL = "标签"\n'
        )
        bucket = _scan([("src/skin/messages/_misc.py", source)])
        self.assertFalse(bucket.get("文案类"))

    def test_message_naming_still_checked(self) -> None:
        """XxxMessage 仍按类名核对文件名"""
        source = (
            _skeleton("src/skin/messages/_misc.py")
            + "class OtherMessage:\n"
            + _CLASS_DOC
        )
        hits = _scan([("src/skin/messages/_misc.py", source)]).get("文案类", [])
        self.assertTrue(any("期望 `_other.py`" in text for text in hits), hits)


class TestCallbackParams(unittest.TestCase):
    """回调形参四条判据的命中与对照"""

    def test_event_param_must_be_first_and_named_raw(self) -> None:
        """事件形参不在首位或改名都判硬性"""
        source = (
            _skeleton("src/ui/_probe_cb.py")
            + "from aiogram.types import Message\n\n\n"
            + "async def _go(ctx: object, message: Message) -> None:\n"
            + '    """定位\n\n    - 说明\n    """\n'
        )
        hits = _scan([("src/ui/_probe_cb.py", source)]).get("回调形参", [])
        self.assertEqual(len(hits), 2, hits)

    def test_middleware_signature(self) -> None:
        """中间件 __call__ 形参序列不对即判硬性"""
        source = (
            _skeleton("src/ui/_probe_cb.py")
            + "from aiogram import BaseMiddleware\n\n\n"
            + "class _EchoMiddleware(BaseMiddleware):\n"
            + _CLASS_DOC
            + "    async def __call__(self, event: object, handler: object) -> None:\n"
            + '        """定位\n\n        - 说明\n        """\n'
        )
        hits = _scan([("src/ui/_probe_cb.py", source)]).get("回调形参", [])
        self.assertTrue(any("handler, event, data" in text for text in hits), hits)

    def test_callback_param_shapes_flagged(self) -> None:
        """上下文改名或原始件按平台类型标注都判硬性"""
        cases = (
            (
                "async def _go(raw: Message, host: HandlerContext) -> None:\n",
                "改名 `ctx`",
            ),
            (
                "async def _go(platform_raw: Message, ctx: HandlerContext) -> None:\n",
                "注解应写 `object`",
            ),
        )
        for signature, want in cases:
            with self.subTest(signature=signature):
                source = (
                    _skeleton("src/ui/_probe_cb.py")
                    + "from aiogram.types import Message\n"
                    + "from services import HandlerContext\n\n\n"
                    + signature
                    + '    """定位\n\n    - 说明\n    """\n'
                )
                hits = _scan([("src/ui/_probe_cb.py", source)]).get("回调形参", [])
                self.assertTrue(any(want in text for text in hits), hits)

    def test_platform_raw_ctx_rename(self) -> None:
        """首位收 object 也算回调，上下文改名照样查得到"""
        source = (
            _skeleton("src/ui/_probe_cb.py")
            + "from services import HandlerContext\n\n\n"
            + "async def _go(platform_raw: object, host: HandlerContext) -> None:\n"
            + '    """定位\n\n    - 说明\n    """\n'
        )
        hits = _scan([("src/ui/_probe_cb.py", source)]).get("回调形参", [])
        self.assertTrue(any("改名 `ctx`" in text for text in hits), hits)

    def test_swappable_optional_pair(self) -> None:
        """必填后紧跟同型可选参数提示加星号，属待核"""
        source = (
            _skeleton("src/ui/_probe_panel.py")
            + "class _Panel:\n"
            + _CLASS_DOC
            + "    def open(self, code: str, mode: str = '') -> None:\n"
            + '        """定位\n\n        - 说明\n        """\n'
        )
        hits = _scan([("src/ui/_probe_panel.py", source)]).get("回调形参", [])
        self.assertTrue(any("加 `*` 隔开" in text for text in hits), hits)

    def test_business_coroutine_not_flagged(self) -> None:
        """业务协程收上下文对象当数据不算注入位，不报"""
        source = (
            _skeleton("src/ui/_probe_cb.py")
            + "from services import HandlerContext\n\n\n"
            + "async def _push(task: HandlerContext) -> None:\n"
            + '    """定位\n\n    - 说明\n    """\n'
        )
        self.assertEqual(
            _scan([("src/ui/_probe_cb.py", source)]).get("回调形参", []), []
        )


class TestLazyLogArgs(unittest.TestCase):
    """日志消息串留占位往后传参判硬性，就地拼好的写法不误报"""

    def test_placeholder_with_args_flagged(self) -> None:
        """两种占位写法都命中"""
        head = (
            _skeleton("src/ui/_probe_lazy.py")
            + "from utils import get_logger\n\n_logger = get_logger('Probe')\n\n\n"
        )
        bucket = _scan(
            [
                (
                    "src/ui/_probe_lazy.py",
                    head
                    + f"def _a() -> None:\n{_FUNC_DOC}    _logger.info('按下 %s', n)\n",
                ),
                (
                    "src/ui/_probe_lazy2.py",
                    _skeleton("src/ui/_probe_lazy2.py")
                    + "from utils import get_logger\n\n_logger = get_logger('P')\n\n\n"
                    + f"def _b() -> None:\n{_FUNC_DOC}    _logger.debug('窗 %(t)s 空', t)\n",
                ),
            ]
        )
        self.assertEqual(len(bucket.get("日志与文案", [])), 2)

    def test_compliant_calls_pass(self) -> None:
        """f-string 现拼、百分号只当单位、非日志器调用都不报"""
        bucket = _scan(
            [
                (
                    "src/ui/_probe_ok.py",
                    _skeleton("src/ui/_probe_ok.py")
                    + "from utils import get_logger\n\n_logger = get_logger('Probe')\n\n\n"
                    + f"def _a(x: int) -> None:\n{_FUNC_DOC}"
                    + "    _logger.info(f'占用 {x}%')\n"
                    + "    _logger.debug('按下', x)\n"
                    + "    _logger.info('占用 80%')\n"
                    + "    box.warning(self, '标题 %s', x)\n",
                )
            ]
        )
        self.assertIsNone(bucket.get("日志与文案"))


class TestBotTextModules(unittest.TestCase):
    """插件裸写话术查业务文件，文案模块按类名自动豁免"""

    def test_naked_copy_in_plugin_flagged(self) -> None:
        """业务文件里的长中文提示照报"""
        bucket = _scan(
            [
                (
                    "finshin/bundled/help/pyproject.toml",
                    "[tool.setuptools]\n"
                    'package-dir = { "finshin_bundled_help" = "src" }\n',
                ),
                (
                    "finshin/bundled/help/src/_probe_bot.py",
                    _skeleton("finshin/bundled/help/src/_probe_bot.py")
                    + f"def _go() -> None:\n{_FUNC_DOC}"
                    + "    _send('请重启程序后再试一次。')\n",
                ),
            ],
            targets=("finshin/bundled/help",),
        )
        self.assertTrue(
            any("插件内裸写对话话术" in text for text in bucket.get("日志与文案", []))
        )

    def test_message_module_exempt(self) -> None:
        """定义 XxxMessage 类的文件不按裸写查"""
        source = (
            _skeleton("finshin/bundled/help/src/_probe_msg.py")
            + "class ProbeMessage:\n"
            + _CLASS_DOC
            + '    # 使用位置\n    RETRY = "请重启程序后再试一次。"\n'
        )
        bucket = _scan(
            [
                (
                    "finshin/bundled/help/pyproject.toml",
                    "[tool.setuptools]\n"
                    'package-dir = { "finshin_bundled_help" = "src" }\n',
                ),
                ("finshin/bundled/help/src/_probe_msg.py", source),
            ],
            targets=("finshin/bundled/help",),
        )
        self.assertFalse(
            any("插件内裸写对话话术" in text for text in bucket.get("日志与文案", []))
        )


class TestChangelogCarrier(unittest.TestCase):
    """CHANGELOG 载体三类判据的命中与对照"""

    _COMPLIANT = (
        "# Changelog\n"
        "\n"
        "本项目的所有重要更改都记录在此文件中。\n"
        "\n"
        "## [Unreleased]\n"
        "\n"
        "### ✨ Added\n"
        "\n"
        "- **跨平台**：QQ 平台实装。\n"
        "\n"
        "## [1.0.0-alpha.7.dev7] - 2026-11-17\n"
        "\n"
        "### 🔧 Changed\n"
        "\n"
        "- 一条改动，句末带句号。\n"
        "  - 缩进子项一行。\n"
    )

    def _hits(self, body: str) -> list[str]:
        """扫一份 CHANGELOG 样张，取日志与文案分节条目"""
        return _scan([("CHANGELOG.md", body)]).get("日志与文案", [])

    def test_compliant_body_passes(self) -> None:
        """合规样张零条目"""
        self.assertEqual(self._hits(self._COMPLIANT), [])

    def test_bad_shapes_flagged(self) -> None:
        """全角分号、版本段坏形状、裸 dev 串与缺句号子项都报出"""
        cases = (
            ("- 一句话说完；再来一句。\n", "全角分号", 1),
            (
                "## [1.0] - 2026-11-18\n"
                "\n"
                "## [1.2.3] 2026-11-18\n"
                "\n"
                "## [Unreleased] - 2026-11-18\n",
                "版本段标题形状不符",
                3,
            ),
            ("## [1.0.1.dev0] - 2026-11-18\n", "版本段标题形状不符", 1),
            ("- 缺句号的子项\n- **主题**：\n", "子项行末缺句号", 1),
        )
        for body, marker, want in cases:
            with self.subTest(body=body):
                hits = self._hits(body)
                self.assertEqual(len([t for t in hits if marker in t]), want, hits)

    def test_prerelease_heading_accepted(self) -> None:
        """alpha、beta 与 rc 各带 dev 实录后缀的段标题都放行"""
        hits = self._hits(
            "## [1.0.0-alpha.7.dev7] - 2026-11-17\n"
            "\n"
            "## [1.0.0-beta.2.dev3] - 2026-11-17\n"
            "\n"
            "## [1.0.0-rc.1] - 2026-11-17\n"
        )
        self.assertEqual(hits, [])


class TestSemicolonScope(unittest.TestCase):
    """分号的放行形状与 md 全行覆盖"""

    def _doc_hits(self, line: str) -> list[str]:
        """造一条 docstring 详情行，取本分节条目"""
        rel = "src/ui/_probe_semi.py"
        source = (
            _skeleton(rel)
            + "def _go() -> None:\n"
            + '    """定位\n\n    - 说明\n'
            + f"    {line}\n"
            + '    """\n'
        )
        return _scan([(rel, source)]).get("Docstring", [])

    def _md_hits(self, body: str) -> list[str]:
        """落一份 md 样张，取本分节条目"""
        return _scan([("docs/_probe_semi.md", body)]).get("文档写法", [])

    def test_docstring_single_semicolon_literal_passes(self) -> None:
        """反引号与双引号包住的单个分号当字面量，零条目"""
        for line in ("- 标记 `;` 表示并列", '- 标记 ";" 表示并列'):
            with self.subTest(line=line):
                self.assertEqual(
                    [text for text in self._doc_hits(line) if "含分号" in text], []
                )

    def test_docstring_title_literal_passes(self) -> None:
        """标题行同样放行单分号字面量"""
        rel = "src/ui/_probe_semi.py"
        source = (
            _skeleton(rel)
            + 'def _go() -> None:\n    """分号 `;` 的写法\n\n    - 说明\n    """\n'
        )
        hits = _scan([(rel, source)]).get("Docstring", [])
        self.assertEqual([text for text in hits if "含分号" in text], [])

    def test_docstring_semicolon_flagged(self) -> None:
        """反引号里不止一个字面量或普通分号都照报"""
        for line in ("- 代码 `a(); b` 表示两句", "- 一句话说完；再来一句"):
            with self.subTest(line=line):
                hits = self._doc_hits(line)
                self.assertTrue([text for text in hits if "含分号" in text], hits)

    def test_md_semicolon_flagged(self) -> None:
        """围栏代码块与行内代码段里的分号都照报"""
        for body in (
            '```powershell\npython -c "a=1; b=2"\n```\n',
            "- 行内写 `a=1; b=2` 也照报\n",
        ):
            with self.subTest(body=body):
                hits = self._md_hits(body)
                self.assertTrue([text for text in hits if "含分号" in text], hits)

    def test_md_link_inside_code_not_checked(self) -> None:
        """相对链接检查维持只看围栏外正文"""
        hits = self._md_hits("`[文字](no_such_file.md)`\n")
        self.assertEqual([text for text in hits if "相对链接" in text], [])


class TestAliasPrivacy(unittest.TestCase):
    """模块级别名按消费者定私有性"""

    def _naming(self, samples: list[tuple[str, str]]) -> list[str]:
        """取命名分节的条目文本"""
        return _scan(samples).get("命名与门面导出", [])

    def test_unused_alias_flagged(self) -> None:
        """无人导入的别名提示加前缀"""
        rel = "src/ui/_probe_alias.py"
        found = self._naming([(rel, _skeleton(rel) + "HolderName = tuple[str, str]\n")])
        self.assertTrue(any("HolderName" in text for text in found), found)

    def test_imported_alias_passes(self) -> None:
        """被他模块导入的别名算对外，不报"""
        holder = "src/ui/_probe_holder.py"
        user = "src/ui/_probe_user.py"
        found = self._naming(
            [
                (holder, _skeleton(holder) + "WidgetSet = dict[str, str]\n"),
                (
                    user,
                    _skeleton(user)
                    + "from ._probe_holder import WidgetSet\n\n_USE = WidgetSet\n",
                ),
            ]
        )
        self.assertFalse(any("WidgetSet" in text for text in found), found)

    def test_type_constructor_exempt(self) -> None:
        """类型构造的别名不判，标识类型集中定义处按设计公开"""
        rel = "src/ui/_probe_newtype.py"
        source = (
            _skeleton(rel)
            + "from typing import NewType\n\nSlotId = NewType('SlotId', str)\n"
        )
        self.assertFalse(
            any("SlotId" in text for text in self._naming([(rel, source)]))
        )

    def test_styled_assignment_not_duplicated(self) -> None:
        """大写常量档归 _s5c_constants，别名档不重复报同一条"""
        rel = "src/ui/_probe_styled.py"
        found = self._naming([(rel, _skeleton(rel) + "WIDGET_SET = 1\n")])
        self.assertEqual(len([text for text in found if "WIDGET_SET" in text]), 1)


class TestFacadeOutlets(unittest.TestCase):
    """门面出口判据"""

    _LAZY = (
        "import importlib\n\n"
        "_SYMBOL_MODULES = {\n"
        '    "Thing": ".thing",\n'
        "}\n\n\n"
        "def __getattr__(name: str) -> object:\n"
        '    """按名取子模块符号"""\n'
        "    module = importlib.import_module(_SYMBOL_MODULES[name], __name__)\n"
        "    return getattr(module, name)\n"
    )

    def _naming(
        self, samples: list[tuple[str, str]], targets: tuple[str, ...] = ("src",)
    ) -> list[str]:
        """取命名分节的条目文本"""
        return _scan(samples, targets).get("命名与门面导出", [])

    def test_lazy_public_target_flagged(self) -> None:
        """惰性表指向公开模块报硬性"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (facade, _skeleton(facade) + self._LAZY),
                (
                    "src/ui/thing.py",
                    _skeleton("src/ui/thing.py") + "class Thing:\n" + _CLASS_DOC,
                ),
            ]
        )
        self.assertTrue(any("指向公开模块" in text for text in found), found)

    def test_lazy_private_target_passes(self) -> None:
        """惰性表指向私有模块不报"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (
                    facade,
                    _skeleton(facade) + self._LAZY.replace('".thing"', '"._thing"'),
                ),
                (
                    "src/ui/_thing.py",
                    _skeleton("src/ui/_thing.py") + "class Thing:\n" + _CLASS_DOC,
                ),
            ]
        )
        self.assertFalse(any("指向公开模块" in text for text in found), found)

    def test_all_declared_flagged(self) -> None:
        """门面声明 `__all__` 报硬性"""
        facade = "src/ui/__init__.py"
        found = self._naming([(facade, _skeleton(facade) + "__all__ = []\n")])
        self.assertTrue(any("不再声明 `__all__`" in text for text in found), found)

    def test_private_module_forwarding_flagged(self) -> None:
        """私有模块替公开符号当导入路径报硬性"""
        provider = "src/ui/_forward.py"
        user = "src/ui/use.py"
        found = self._naming(
            [
                (provider, _skeleton(provider) + "from enum import StrEnum\n"),
                (
                    user,
                    _skeleton(user)
                    + "from ui._forward import StrEnum\n\n_USE = StrEnum\n",
                ),
            ]
        )
        self.assertTrue(any("转发公开符号 `StrEnum`" in text for text in found), found)

    def test_public_module_forwarding_rule(self) -> None:
        """包外经门面取公开子模块符号报硬性，直连公开子模块不报"""
        facade = "src/ui/__init__.py"
        for use_line, flagged in (
            ("from ui import Thing\n\n_USE = Thing\n", True),
            ("from ui.thing import Thing\n\n_USE = Thing\n", False),
        ):
            with self.subTest(flagged=flagged):
                found = self._naming(
                    [
                        (facade, _skeleton(facade) + "from .thing import Thing\n"),
                        (
                            "src/ui/thing.py",
                            _skeleton("src/ui/thing.py")
                            + "class Thing:\n"
                            + _CLASS_DOC,
                        ),
                        (
                            "src/core/use.py",
                            _skeleton("src/core/use.py") + use_line,
                        ),
                    ]
                )
                self.assertEqual(
                    any("门面代发公开子模块符号" in text for text in found),
                    flagged,
                    found,
                )

    def test_facade_import_requires_explicit_alias(self) -> None:
        """门面在 TYPE_CHECKING 里裸导入相对模块符号也报硬性"""
        facade = "src/ui/__init__.py"
        source = (
            _skeleton(facade)
            + "from typing import TYPE_CHECKING\n\n"
            + "if TYPE_CHECKING:\n"
            + "    from ._thing import Thing\n"
        )
        found = self._naming([(facade, source)])
        self.assertTrue(any("门面导入 `Thing` 必须写" in text for text in found), found)

    def test_facade_import_explicit_aliases_pass(self) -> None:
        """代发、自用、子模块导入与 future 导入不误报"""
        facade = "src/ui/__init__.py"
        source = (
            _skeleton(facade)
            + "from __future__ import annotations\n\n"
            + "from . import _thing\n"
            + "from ._thing import Other as Other, Thing as _Thing\n"
        )
        found = self._naming([(facade, source)])
        self.assertFalse(any("门面导入" in text for text in found), found)

    def test_unused_private_facade_import_flagged(self) -> None:
        """门面自用导入在本文件没被引用即报硬性"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [(facade, _skeleton(facade) + "from ._thing import Thing as _Thing\n")]
        )
        self.assertTrue(
            any("门面自用导入 `_Thing` 未在本文件引用" in text for text in found),
            found,
        )

    def test_private_facade_import_used_passes(self) -> None:
        """自用导入在文件里被取值即通过"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (
                    facade,
                    _skeleton(facade)
                    + "from ._thing import Thing as _Thing\n\n_USE = _Thing\n",
                )
            ]
        )
        self.assertFalse(any("门面自用导入" in text for text in found), found)

    def test_private_facade_import_annotation_string_passes(self) -> None:
        """字符串注解里的前向引用算已用"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (
                    facade,
                    _skeleton(facade)
                    + 'from ._thing import Thing as _Thing\n\n_USE: "_Thing" = None\n',
                )
            ]
        )
        self.assertFalse(any("门面自用导入" in text for text in found), found)

    def test_orphan_public_reexport_flagged(self) -> None:
        """显式代发但包外没人取用报待核"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [(facade, _skeleton(facade) + "from ._thing import Thing as Thing\n")]
        )
        self.assertTrue(
            any("门面再导出 `Thing` 包外无生产消费者" in text for text in found),
            found,
        )

    def test_orphan_lazy_table_key_flagged(self) -> None:
        """惰性表键也算再导出，包外没人取用同样报待核"""
        facade = "src/ui/__init__.py"
        source = _skeleton(facade) + self._LAZY.replace('".thing"', '"._thing"')
        found = self._naming([(facade, source)])
        self.assertTrue(
            any("门面再导出 `Thing` 包外无生产消费者" in text for text in found),
            found,
        )

    def test_reexport_with_outside_consumer_passes(self) -> None:
        """包外生产代码经门面取用即算有消费者"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (facade, _skeleton(facade) + "from ._thing import Thing as Thing\n"),
                (
                    "src/core/use.py",
                    _skeleton("src/core/use.py")
                    + "from ui import Thing\n\n_USE = Thing\n",
                ),
            ]
        )
        self.assertFalse(any("门面再导出" in text for text in found), found)

    def test_private_facade_import_outside_package_flagged(self) -> None:
        """包外生产代码在 TYPE_CHECKING 里取门面私有名也报硬性"""
        """包外生产代码在 TYPE_CHECKING 里取门面私有名也报硬性"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (facade, _skeleton(facade) + "from ._thing import Thing as _Thing\n"),
                (
                    "src/core/_use.py",
                    _skeleton("src/core/_use.py")
                    + "from typing import TYPE_CHECKING\n\n"
                    + "if TYPE_CHECKING:\n"
                    + "    from ui import _Thing\n",
                ),
            ]
        )
        self.assertTrue(
            any("包外不得经门面 `ui` 取用私有符号 `_Thing`" in text for text in found),
            found,
        )

    def test_private_facade_import_same_package_passes(self) -> None:
        """同一包内取门面私有名不报"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (facade, _skeleton(facade) + "from ._thing import Thing as _Thing\n"),
                (
                    "src/ui/_use.py",
                    _skeleton("src/ui/_use.py")
                    + "from . import _Thing\n\n_USE = _Thing\n",
                ),
            ]
        )
        self.assertFalse(any("包外不得经门面" in text for text in found), found)

    def test_private_facade_import_test_and_subrepo_skipped(self) -> None:
        """测试目录与挂载子仓不参与包外私有名检查"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (facade, _skeleton(facade) + "from ._thing import Thing as _Thing\n"),
                (
                    "devtools/tests/_probe_use.py",
                    _skeleton("devtools/tests/_probe_use.py")
                    + "from ui import _Thing\n\n_USE = _Thing\n",
                ),
                (
                    "finshin/sdk/src/_probe_use.py",
                    _skeleton("finshin/sdk/src/_probe_use.py")
                    + "from ui import _Thing\n\n_USE = _Thing\n",
                ),
            ],
            ("src", "devtools", "finshin/sdk/src"),
        )
        self.assertFalse(any("包外不得经门面" in text for text in found), found)

    def test_private_facade_import_devtools_production_flagged(self) -> None:
        """devtools 非测试代码仍算包外生产消费者"""
        facade = "src/ui/__init__.py"
        found = self._naming(
            [
                (facade, _skeleton(facade) + "from ._thing import Thing as _Thing\n"),
                (
                    "devtools/_probe_use.py",
                    _skeleton("devtools/_probe_use.py")
                    + "from ui import _Thing\n\n_USE = _Thing\n",
                ),
            ],
            ("src", "devtools"),
        )
        self.assertTrue(any("包外不得经门面" in text for text in found), found)

    def test_private_module_own_definition_passes(self) -> None:
        """私有模块自己定义的名字被取用不报"""
        provider = "src/ui/_own.py"
        user = "src/ui/use.py"
        found = self._naming(
            [
                (provider, _skeleton(provider) + "class Holder:\n" + _CLASS_DOC),
                (
                    user,
                    _skeleton(user) + "from ui._own import Holder\n\n_USE = Holder\n",
                ),
            ]
        )
        self.assertFalse(any("转发公开符号" in text for text in found), found)


class TestPackageDeclaration(unittest.TestCase):
    """点分模块名按各仓自己的改名声明算"""

    def _naming(self, declared: bool) -> list[str]:
        """造一只子仓与一个按声明名取用它的消费者，回命名分节的相关条目"""
        provider = "mini/src/_log.py"
        user = "src/core/_use_log.py"
        samples: list[tuple[str, str]] = [
            (
                provider,
                _skeleton(provider) + f"def bind_logger() -> None:\n{_FUNC_DOC}",
            ),
            (
                user,
                _skeleton(user)
                + "from mini_pkg._log import bind_logger\n\n_USE = bind_logger\n",
            ),
        ]
        if declared:
            samples.insert(
                0,
                (
                    "mini/pyproject.toml",
                    '[tool.setuptools]\npackage-dir = {"mini_pkg" = "src"}\n',
                ),
            )
        found = _scan(samples, ("src", "mini")).get("命名与门面导出", [])
        return [text for text in found if "bind_logger" in text]

    def test_declared_package_name(self) -> None:
        """子仓声明了改名就按声明算名，取用它的符号不判无消费者"""
        self.assertEqual(self._naming(True), [])

    def test_missing_declaration_falls_back(self) -> None:
        """没有声明才退回按目录上溯，此时声明名那条对不上、照常报出"""
        self.assertTrue(self._naming(False))


class TestWaiverFile(unittest.TestCase):
    """豁免清单自身的完整性"""

    def test_hard_finding_not_waivable(self) -> None:
        """清单只罩待核，硬性违规一律照常报出"""
        waiver = Waiver(
            section="注释", path="src/ui/_probe.py", reason="探针", match="分号"
        )
        message = "注释含分号：`一句话说完；再来一句`"
        self.assertFalse(
            waiver.covers(Finding("注释", "src/ui/_probe.py", 9, message, True))
        )
        self.assertTrue(
            waiver.covers(Finding("注释", "src/ui/_probe.py", 9, message, False))
        )

    def test_file_size_not_waivable(self) -> None:
        """单文件行数超限只认拆或抬常量，清单罩不住"""
        rel = "src/ui/_probe_size.py"
        source = _skeleton(rel) + "_USE = None\n" * 300
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            target = root / rel
            target.parent.mkdir(parents=True)
            target.write_text(source, encoding="utf-8")
            files = load_files(root, [root / "src"])
            sized = [
                item
                for item in run_checks(files, ImportGraph(files))
                if item.section == "拆分粒度" and item.rel == rel
            ]
        self.assertTrue(sized, "样本没造出单文件行数超限")
        waiver = Waiver(section="拆分粒度", path=rel, reason="探针")
        self.assertEqual(
            [item.message for item in sized if waiver.covers(item)],
            [],
            "行数阈值被清单罩住了",
        )

    def test_waiver_needs_no_line_number(self) -> None:
        """行号漂移不影响罩住，清单不许靠行号续命"""
        waiver = Waiver(section="注释", path="src/ui/_probe.py", reason="探针")
        message = "注释含分号：`一句话说完；再来一句`"
        self.assertTrue(
            waiver.covers(Finding("注释", "src/ui/_probe.py", 9, message, False))
        )
        self.assertTrue(
            waiver.covers(Finding("注释", "src/ui/_probe.py", 480, message, False))
        )

    def test_glob_path_covers_family(self) -> None:
        """路径可写通配符，一族同形文件共用一条豁免"""
        waiver = Waiver(
            section="命名与门面导出",
            path="src/ui/*/declaration.py",
            reason="声明件同形",
            match="DECLARATION",
        )
        message = "符号 `DECLARATION` 无任何消费者，应加 `_` 前缀"
        self.assertTrue(
            waiver.covers(
                Finding(
                    "命名与门面导出",
                    "src/ui/help/declaration.py",
                    9,
                    message,
                    False,
                )
            )
        )
        self.assertFalse(
            waiver.covers(
                Finding(
                    "命名与门面导出",
                    "src/ui/help/_other.py",
                    9,
                    message,
                    False,
                )
            )
        )

    def test_glob_waiver_needs_matching_loaded(self) -> None:
        """通配路径命中本轮装载的文件才判失效"""
        waiver = Waiver(
            section="命名与门面导出",
            path="src/ui/*/declaration.py",
            reason="声明件同形",
        )
        sections = list(SECTIONS)
        self.assertEqual(
            _judged_dead((waiver,), sections, {"src/ui/help/declaration.py"}),
            (waiver,),
        )
        self.assertEqual(
            _judged_dead((waiver,), sections, {"src/ui/help/_other.py"}), ()
        )

    def test_entries_carry_reason(self) -> None:
        """每条豁免都要写理由，缺理由即读不出来"""
        waivers = load_waivers(_HERE.parent / "style_waivers.toml")
        self.assertTrue(waivers)
        for waiver in waivers:
            with self.subTest(path=waiver.path):
                self.assertTrue(waiver.reason.strip(), "豁免理由为空")

    def test_hard_only_keeps_live_waivers(self) -> None:
        """只输出硬性时不许把在用的豁免判成失效"""
        rel = "src/ui/_probe.py"
        soft = Finding("注释", rel, 9, "注释含分号：`一句话说完；再来一句`", False)
        waiver = Waiver(section="注释", path=rel, reason="探针", match="分号")
        ordered, waived = _filter_findings(
            [soft], (waiver,), list(SECTIONS), hard_only=True, loaded={rel}
        )
        self.assertEqual(waived, 1)
        self.assertEqual(
            [f.message for f in ordered if "失效豁免" in f.message],
            [],
            "硬性过滤排在豁免匹配之前，清单条目会全被判死",
        )

    def test_dead_waiver_needs_path_loaded(self) -> None:
        """失效判据按本轮装载的路径与分节覆盖面算，漏改会让失效检测静默停摆"""
        src_waiver = Waiver("命名与门面导出", "src/ui/_probe.py", "理由")
        sub_waiver = Waiver("命名与门面导出", "finshin/sdk/src/x.py", "理由")
        dead = (src_waiver, sub_waiver)
        loaded = {"src/ui/_probe.py", "CHANGELOG.md"}
        sections = list(SECTIONS)
        cases = (
            (dead, sections, loaded, (src_waiver,)),
            (dead, sections[:2], loaded, ()),
            (dead, sections, set(), ()),
            ((), sections, loaded, ()),
        )
        for want_dead, want_sections, want_loaded, expected in cases:
            with self.subTest(sections=len(want_sections), loaded=sorted(want_loaded)):
                self.assertEqual(
                    _judged_dead(want_dead, want_sections, want_loaded), expected
                )


class TestDevtoolsWhiteBox(unittest.TestCase):
    """devtools 树可直连私有模块，但引用不给公共名转正"""

    # 工具跨包取 src 的私有模块，模块内一个只被工具用的公共名
    _SAMPLE = [
        (
            "src/ui/_probe_white.py",
            _skeleton("src/ui/_probe_white.py") + "class Public:\n" + _CLASS_DOC,
        ),
        (
            "devtools/_probe_tool.py",
            _skeleton("devtools/_probe_tool.py")
            + "from ui._probe_white import Public\n\n_RUN = Public\n",
        ),
    ]
    _TARGETS = ("src", "devtools")

    def test_tool_references_do_not_count(self) -> None:
        """工具直连私有模块不报越界，只被工具引用的公共名照样提示加下划线"""
        messages = _scan(self._SAMPLE, self._TARGETS).get("命名与门面导出", [])
        self.assertFalse([m for m in messages if "跨包访问私有模块" in m], messages)
        self.assertTrue([m for m in messages if "Public" in m], messages)


class TestMissingTarget(unittest.TestCase):
    """扫描目标不在场时的取径"""

    def _run_main(self, target: Path) -> tuple[int, str]:
        sink = io.StringIO()
        with redirect_stderr(sink):
            code = check_coding_style.main([str(target)])
        return code, sink.getvalue()

    def test_wrong_path_still_errors(self) -> None:
        """路径写错即报错退出"""
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        absent = Path(holder.name) / "typo_dir"
        code, text = self._run_main(absent)
        self.assertEqual(code, 2, text)


if __name__ == "__main__":
    unittest.main()
