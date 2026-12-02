"""停机交代测试

- 真库往返，替身外发端口只记收到哪一句
- 没欠账即一句不说，也不判死
- 补说按会话收口：同一会话多人欠账只补一句，收件人取首个欠答者
- 配置填了话术即随机取一句，整表空即交模型现写，现写也只按会话各跑一次
- 现写一次给几句候选，行首编号与引号洗掉、长过一句交代的量即不算候选
- 现写的指令并进人设那条系统轮，用户轮只留一句让它开口
- 同一次启动里几个会话各补一句时，说过的候选不再取
- 送不出去与现写失败照常判死，防下次启动重说一遍
"""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from system.profile_env import set_profile

set_profile("tg.000000")

from db_template import copy_migrated_db

from bundled.ai._config import AIConfig
from bundled.ai.services import _receipt
from bundled.ai.services._receipt import report_lost_tasks
from data import (
    build_repositories,
    close_all,
    get_connection,
    purge_dead_tasks,
)
from finshin_sdk.contracts import (
    CapabilityCall,
    Moment,
    MomentEvent,
    TaskItem,
)
from finshin_sdk.domain import TaskStatus
from finshin_sdk.domain.ids import (
    ContainerCode,
    MessageId,
    PlatformCode,
    SessionKey,
    TaskKey,
    UserId,
)
from finshin_sdk.dto import (
    MessageRefDTO,
    PrincipalDTO,
    TaskDTO,
    TaskPatchDTO,
    TaskRequestDTO,
)


class _RepoQueue:
    """真库上的队列替身，未完成清单与判死走真仓储"""

    def __init__(self, repos: object, conn: object) -> None:
        self._repos = repos
        self._conn = conn

    async def enqueue(self, item: TaskItem) -> None:
        raise AssertionError("停机交代不应入队")

    def size(self, container_key: SessionKey) -> int:
        return 0

    async def release(self) -> None:
        return None

    async def pending_items(self) -> tuple[TaskDTO, ...]:
        return await self._repos.task.list_all_unfinished()  # type: ignore[attr-defined]

    async def fail_dead(self) -> int:
        return await purge_dead_tasks(self._conn)  # type: ignore[arg-type]


class _FakeSayer:
    """只记录说出去的话

    - raise_on 点名某个用户 id，发给他的那一句当场抛
    """

    def __init__(self, *, raise_on: str = "") -> None:
        self.sent: list[tuple[str, str]] = []
        self._raise_on = raise_on

    @property
    def call(self) -> CapabilityCall:
        """平台交出去的那份交代，说话这一路换成记录"""
        return CapabilityCall(say=self._say)

    async def _say(self, principal: PrincipalDTO, text: str) -> None:
        if self._raise_on and self._raise_on in principal.user:
            raise ConnectionError("送不出去")
        self.sent.append((principal.dotted, text))


def _fake_client(*, reply: str = "", fail: bool = False):
    """替身模型客户端，回话分两段流出

    - 返回客户端与它收到的请求列表
    - fail 为真即请求当场抛
    """
    seen: list = []

    async def stream_chat(config, msg, usage=None):
        seen.append(msg)
        if fail:
            raise ConnectionError("模型没通")
        yield {"content": reply[:6]}
        yield {"content": reply[6:]}

    return SimpleNamespace(stream_chat=stream_chat), seen


def _principal(user: str, container: str = "g100123") -> PrincipalDTO:
    """构造测试主体"""
    return PrincipalDTO(
        platform=PlatformCode("tg"),
        container=ContainerCode(container),
        user=UserId(user),
    )


def _chat_id(principal: PrincipalDTO) -> TaskKey:
    """取该主体的问答任务行号"""
    return TaskKey(f"{principal.dotted}.demo.chat")


class TestReportLostTasks(unittest.IsolatedAsyncioTestCase):
    """重启时补那一句"""

    async def asyncSetUp(self) -> None:
        tmp = tempfile.TemporaryDirectory(prefix="finshin-receipt-")
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.db = root / "bot.db"
        await copy_migrated_db(self.db)
        conn = await get_connection(self.db)
        self.addAsyncCleanup(close_all)
        self.repos = build_repositories(conn)
        queue = patch("finshin_sdk._task_queue._queue", _RepoQueue(self.repos, conn))
        queue.start()
        self.addCleanup(queue.stop)
        sink = patch("finshin_sdk._log._sink", lambda source, level, msg, exc: None)
        sink.start()
        self.addCleanup(sink.stop)

        self.cfg = SimpleNamespace(
            lost_lines=("甲句", "乙句"),
            prompt="人设正文",
        )

    async def _owe(
        self, user: str, *, running: bool = False, container: str = "g100123"
    ) -> None:
        """给该主体留一行欠账"""
        principal = _principal(user, container)
        await self.repos.principal.upsert(principal, "张三")
        await self.repos.task.insert(
            TaskRequestDTO(
                principal=principal,
                kind="demo.chat",
                source_ref=MessageRefDTO(
                    platform=principal.platform,
                    container=principal.container,
                    message_id=MessageId("789"),
                ),
            )
        )
        if running:
            await self.repos.task.patch(
                _chat_id(principal), TaskPatchDTO(status=TaskStatus.RUNNING)
            )

    async def test_no_debt_says_nothing(self) -> None:
        """库里干净即一句不说"""
        sayer = _FakeSayer()

        await report_lost_tasks(
            self.cfg, MomentEvent(Moment.ENGINE_STARTING, sayer.call)
        )

        self.assertEqual(sayer.sent, [])

    async def test_same_container_shares_one_line(self) -> None:
        """同群两人各欠一串，只补一句，收件人是先记上的那位"""
        await self._owe("111")
        await self._owe("222", running=True)
        sayer = _FakeSayer()

        await report_lost_tasks(
            self.cfg, MomentEvent(Moment.ENGINE_STARTING, sayer.call)
        )

        self.assertEqual(len(sayer.sent), 1)
        self.assertEqual(sayer.sent[0][0], _principal("111").dotted)
        self.assertIn(sayer.sent[0][1], self.cfg.lost_lines)
        self.assertEqual(await self.repos.task.list_all_unfinished(), ())

    async def test_each_container_gets_a_line(self) -> None:
        """两个会话各欠一串，各补一句"""
        await self._owe("111")
        await self._owe("222", running=True, container="g200456")
        sayer = _FakeSayer()

        await report_lost_tasks(
            self.cfg, MomentEvent(Moment.ENGINE_STARTING, sayer.call)
        )

        self.assertEqual(
            [key for key, _ in sayer.sent],
            [_principal("111").dotted, _principal("222", "g200456").dotted],
        )
        for _, text in sayer.sent:
            self.assertIn(text, self.cfg.lost_lines)

    async def test_empty_config_lets_model_write(self) -> None:
        """话术留空即交模型现写候选，洗掉编号与引号后随机取一句发出"""
        await self._owe("111")
        await self._owe("222")
        self.cfg.lost_lines = ()
        client, seen = _fake_client(
            reply=(
                "1. **刚才我睡过去了**，现在我在呢\n"
                "2. 「我在看草，这就回来啦」\n"
                "3. 刚才不在，现在在呢"
            )
        )
        sayer = _FakeSayer()

        with patch.object(_receipt, "AIClient", client):
            await report_lost_tasks(
                self.cfg, MomentEvent(Moment.ENGINE_STARTING, sayer.call)
            )

        self.assertEqual(len(seen), 1)
        self.assertEqual([key for key, _ in sayer.sent], [_principal("111").dotted])
        self.assertIn(
            sayer.sent[0][1],
            (
                "刚才我睡过去了，现在我在呢",
                "我在看草，这就回来啦",
                "刚才不在，现在在呢",
            ),
        )
        self.assertEqual(seen[0][0]["role"], "system")
        self.assertIn("人设正文", seen[0][0]["content"])
        self.assertIn("每句只说自己回来了", seen[0][0]["content"])
        self.assertIn("不讲刚才去了哪里、做了什么", seen[0][0]["content"])
        self.assertIn("不提程序、断线与故障", seen[0][0]["content"])
        self.assertEqual(seen[0][1], {"role": "user", "content": "把这几句直接说出来"})
        self.assertEqual(await self.repos.task.list_all_unfinished(), ())

    async def test_candidates_not_reused_across_containers(self) -> None:
        """两个会话各跑一次现写，候选说过的不再重复取"""
        await self._owe("111")
        await self._owe("222", running=True, container="g200456")
        self.cfg.lost_lines = ()
        client, seen = _fake_client(reply="甲句\n乙句")
        sayer = _FakeSayer()

        with patch.object(_receipt, "AIClient", client):
            await report_lost_tasks(
                self.cfg, MomentEvent(Moment.ENGINE_STARTING, sayer.call)
            )

        self.assertEqual(len(seen), 2)
        self.assertEqual({text for _, text in sayer.sent}, {"甲句", "乙句"})

    async def test_compose_failure_still_marks_dead(self) -> None:
        """模型没通即那句不说，照常判死"""
        await self._owe("111")
        self.cfg.lost_lines = ()
        client, _ = _fake_client(fail=True)
        sayer = _FakeSayer()

        with patch.object(_receipt, "AIClient", client):
            await report_lost_tasks(
                self.cfg, MomentEvent(Moment.ENGINE_STARTING, sayer.call)
            )

        self.assertEqual(sayer.sent, [])
        dead = await self.repos.task.find(_chat_id(_principal("111")))
        assert dead is not None
        self.assertEqual(dead.status, TaskStatus.FAILED)

    async def test_send_failure_still_marks_dead(self) -> None:
        """送不出去也判死，下次启动不重说"""
        await self._owe("111")
        sayer = _FakeSayer(raise_on="111")

        await report_lost_tasks(
            self.cfg, MomentEvent(Moment.ENGINE_STARTING, sayer.call)
        )

        self.assertEqual(sayer.sent, [])
        dead = await self.repos.task.find(_chat_id(_principal("111")))
        assert dead is not None
        self.assertEqual(dead.status, TaskStatus.FAILED)


class TestCandidateSplit(unittest.TestCase):
    """候选拆行的清洗"""

    def test_overlong_line_dropped(self) -> None:
        """长过一句交代的量即不算候选，拒答与铺陈整段就此丢掉"""
        short = "刚才不在，现在回来啦"
        overlong = "整段拒答的说明会一直写下去，" * 20
        self.assertEqual(_receipt._split_candidates(f"{short}\n{overlong}"), [short])


class TestLostLinesConfig(unittest.TestCase):
    """交代话术读配置的回归点

    - 只填了空白的条目即没填
    """

    def _read(self, value: list[str]) -> tuple[str, ...]:
        """把配置中心的这一项读成话术元组"""
        view = SimpleNamespace(get=lambda _item, _expected: value)
        return AIConfig(view).lost_lines

    def test_blank_entries_dropped(self) -> None:
        """留白的那几条不进话术"""
        self.assertEqual(self._read(["有字的一句", "  ", ""]), ("有字的一句",))

    def test_all_blank_gives_empty(self) -> None:
        """整表空白即空元组，运行期走现写"""
        self.assertEqual(self._read(["", "   "]), ())


if __name__ == "__main__":
    unittest.main(verbosity=2)
