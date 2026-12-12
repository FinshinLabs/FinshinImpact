"""error_guard 装饰器单元测试

- fatal 异常走 request_notice(critical=True) 且不上抛
- 能落到字段的配置错误走 request_force_setup，其余 BotError 按未预期异常处理
- 非 BotError 原样抛出
- async 函数形态同样生效
- 文案查询沿继承链找最近一句，缺字段与认不出的都有确定落点
"""

import asyncio
import sys
import unittest
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parents[2] / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from system.profile_env import set_profile

set_profile("tg.000000")

from bot.error_guard import error_guard
from exceptions import (
    ConfigInputError,
    ConfigMissingError,
    FontMissingError,
    PluginsError,
    PluginsMissingError,
    describe_error,
)
from finshin_sdk.exceptions import (
    ConfigError,
    ConfigPathMissingError,
    ConnectivityError,
    HTTPStatusError,
    PluginError,
)
from ui import gui_bridge
from utils.error_guard import guard
from utils.network._client import _cause_of


class TestErrorGuard(unittest.TestCase):
    """error_guard 路由行为"""

    def setUp(self) -> None:
        """复位关闭标志并记录信号"""
        gui_bridge._is_shutdown_pending = False
        self.received: dict = {}
        gui_bridge.request_notice.connect(
            lambda msg, critical: self.received.update(notice=(msg, critical)),
            tag="test-notice",
        )
        gui_bridge.request_force_setup.connect(
            lambda errors: self.received.update(setup=errors), tag="test-setup"
        )

    def tearDown(self) -> None:
        """摘除测试槽避免泄漏到后续用例"""
        gui_bridge.request_notice.disconnect(tag="test-notice")
        gui_bridge.request_force_setup.disconnect(tag="test-setup")

    def test_fatal_routes_to_fatal_dialog(self) -> None:
        """致命异常路由致命弹窗

        - 发 request_notice 且 critical 为真
        - 不上抛异常
        """

        @error_guard("测试")
        def boom() -> None:
            raise ConfigInputError()

        boom()
        self.assertIn("notice", self.received)
        self.assertTrue(self.received["notice"][1])
        self.assertNotIn("setup", self.received)

    def test_path_missing_carries_field_error(self) -> None:
        """缺键异常发向导时带字段身份与必填文案

        - 供面板按同一身份标红
        """
        from finshin_sdk.domain.config import ConfigPath

        item = ConfigPath(source="plugin.ai", section="api", key="key")

        @error_guard("测试")
        def boom() -> None:
            raise ConfigPathMissingError(item, "key")

        boom()
        self.assertEqual(list(self.received["setup"]), [item])
        self.assertIn("必填", self.received["setup"][item])

    def test_attr_error_carries_field_identity(self) -> None:
        """取值类型不符也按字段标红

        - 键是配置项身份，悬浮文案取异常那句
        """
        from finshin_sdk.domain.config import ConfigPath
        from finshin_sdk.exceptions import ConfigAttrError

        item = ConfigPath(source="adapter.tg", section="proxy", key="url")

        @error_guard("测试")
        def boom() -> None:
            raise ConfigAttrError(item, str, ["auto"])

        boom()
        self.assertEqual(list(self.received["setup"]), [item])
        self.assertIn("期望类型：str", self.received["setup"][item])

    def test_missing_section_error_carries_identity(self) -> None:
        """整段缺失场景

        - 向导错误表的键是配置项身份
        """
        from finshin_sdk.domain.config import ConfigPath

        item = ConfigPath(source="plugin.ai", section="chat", key="triggers")

        @error_guard("测试")
        def boom() -> None:
            raise ConfigPathMissingError(item, "chat")

        boom()
        self.assertEqual(list(self.received["setup"]), [item])

    def test_plain_exception_propagates(self) -> None:
        """非 BotError 原样上抛"""

        @error_guard("测试")
        def boom() -> None:
            raise ValueError("other")

        with self.assertRaises(ValueError):
            boom()

    def test_async_coroutine_guarded(self) -> None:
        """协程函数形态

        - 异常被接住路由
        """
        loop = asyncio.new_event_loop()

        @error_guard("测试")
        async def boom() -> None:
            raise ConfigError()

        try:
            loop.run_until_complete(boom())
        finally:
            loop.close()
        self.assertIn("notice", self.received)

    def test_shutdown_pending_suppresses_all(self) -> None:
        """关闭流程中全部静默吞掉

        - 不发任何信号
        """
        gui_bridge._is_shutdown_pending = True

        @error_guard("测试")
        def boom() -> None:
            raise ConfigMissingError()

        boom()
        self.assertEqual(self.received, {})

    def test_catch_all_routes_unknown_as_fatal(self) -> None:
        """catch_all 模式

        - 非 BotError 按致命路由
        """

        @error_guard("测试", catch_all=True)
        def boom() -> None:
            raise ValueError("unexpected")

        boom()
        self.assertIn("notice", self.received)

    def test_reraise_emits_and_propagates(self) -> None:
        """重抛模式

        - 发信号后异常继续上抛
        """

        @error_guard("测试", reraise=True)
        def boom() -> None:
            raise ConfigError()

        with self.assertRaises(ConfigError):
            boom()
        self.assertIn("notice", self.received)


class TestReraiseIf(unittest.TestCase):
    """按异常本体决定要不要再抛"""

    def setUp(self) -> None:
        self.seen: list[Exception] = []

    def _report(self, exc: Exception, stage: str) -> None:
        self.seen.append(exc)

    def _boom(self, exc: Exception):
        def inner() -> None:
            raise exc

        return inner

    def test_false_predicate_swallows_after_report(self) -> None:
        """判据回假即记完吞掉"""
        guarded = guard(
            "测试", self._report, catch_all=True, reraise_if=lambda exc: False
        )(self._boom(ValueError("logic")))

        self.assertIsNone(guarded())
        self.assertEqual(len(self.seen), 1)

    def test_true_predicate_reraises_after_report(self) -> None:
        """判据回真即记完继续上抛"""
        guarded = guard(
            "测试",
            self._report,
            catch_all=True,
            reraise_if=lambda exc: isinstance(exc, ConnectivityError),
        )(self._boom(ConnectivityError()))

        with self.assertRaises(ConnectivityError):
            guarded()
        self.assertEqual(len(self.seen), 1)

    def test_reraise_flag_wins_over_predicate(self) -> None:
        """reraise 为真时一律抛，判据不再看"""
        guarded = guard(
            "测试",
            self._report,
            catch_all=True,
            reraise=True,
            reraise_if=lambda exc: False,
        )(self._boom(ValueError("logic")))

        with self.assertRaises(ValueError):
            guarded()

    def test_async_predicate_swallows(self) -> None:
        """协程形态同样按判据吞掉"""

        async def boom() -> None:
            raise ValueError("logic")

        guarded = guard(
            "测试", self._report, catch_all=True, reraise_if=lambda exc: False
        )(boom)
        loop = asyncio.new_event_loop()
        try:
            self.assertIsNone(loop.run_until_complete(guarded()))
        finally:
            loop.close()
        self.assertEqual(len(self.seen), 1)


class TestDescribeError(unittest.TestCase):
    """异常文案查询的那只手"""

    def test_unlisted_subclass_uses_parent_text(self) -> None:
        """族里新加的子类没点名，落到父类那一句

        - 这条红了说明查找退回按类硬查，新子类只能露类名
        """

        class OddConnectivityError(ConnectivityError):
            """表里没点名的临时子类"""

        self.assertIn("连接失败", describe_error(OddConnectivityError()))

    def test_unlisted_plugin_subclass_uses_base_text(self) -> None:
        """插件族未点名子类落到基类那句

        - 这条红了说明插件族没给基类兜底，新子类只能露英文类名
        """

        class OddPluginError(PluginsError):
            """表里没点名的临时子类"""

        self.assertEqual(describe_error(PluginsError()), "插件功能出问题")
        self.assertEqual(describe_error(OddPluginError()), "插件功能出问题")

    def test_sdk_plugin_error_shows_generic_text(self) -> None:
        """SDK 插件运行期基类单独进表，与本体基类同句"""
        self.assertEqual(describe_error(PluginError()), "插件功能出问题")

    def test_missing_field_returns_template_as_is(self) -> None:
        """模板要的字段异常上没有即退回模板原文

        - 这条红了说明查表那步会把 KeyError 顶回调用方
        """

        class NoFieldConfigError(ConfigPathMissingError):
            """不填键路径的临时子类"""

            def __init__(self) -> None:
                Exception.__init__(self)

        self.assertIn("{key_path}", describe_error(NoFieldConfigError()))

    def test_unmapped_error_reports_class_name(self) -> None:
        """表外异常报类名，细节归调试日志"""
        self.assertEqual(describe_error(ValueError("内部消息")), "ValueError")

    def test_http_status_body_stays_out_of_notice(self) -> None:
        """状态码异常上屏那句带码与归类原因，整页响应不进界面

        - 这条红了说明映射表又把整页响应塞回界面
        - 认不出原因的状态码仍只报码，别编一句出来
        """
        missing = "<html>页面不存在</html>"
        self.assertEqual(
            describe_error(
                HTTPStatusError(404, missing, cause=_cause_of(404, missing))
            ),
            "HTTP 状态码：404（GitHub 上没找到那份内容）",
        )
        blocked = "<html>法律原因屏蔽</html>"
        self.assertEqual(
            describe_error(
                HTTPStatusError(451, blocked, cause=_cause_of(451, blocked))
            ),
            "HTTP 状态码：451",
        )

    def test_http_status_names_the_anonymous_quota(self) -> None:
        """匿名额度用完那句要点名是次数用完，不许只报状态码

        - 只报码会让人去查链接，实际拒的是这台机器的出口地址
        """
        body = '{"message":"API rate limit exceeded for 1.2.3.4"}'
        self.assertEqual(
            describe_error(HTTPStatusError(403, body, cause=_cause_of(403, body))),
            "HTTP 状态码：403（这台机器一小时内问 GitHub 的次数用完了，稍后再试）",
        )

    def test_newly_mapped_families_have_text(self) -> None:
        """插件全灭与字体族那几条给出中文文案

        - 认不出模板才会退化成报异常类名，这条红了说明文案表漏了条目
        """
        self.assertEqual(
            describe_error(PluginsMissingError()), "一只插件都没装上，程序无法运行"
        )
        self.assertTrue(
            describe_error(FontMissingError(Path("font.ttf"))).startswith(
                "找不到字体文件"
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
