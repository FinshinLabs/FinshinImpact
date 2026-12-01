"""待办戳派发流程

- 写配置前先落待办戳，写失败恢复旧戳
- 重放派发后清戳，或恢复原有的待重启账
"""

from collections.abc import Awaitable, Callable
from typing import Literal

from finshin_sdk.contracts import Moment
from finshin_sdk.domain.config import ConfigRef
from utils.config import discard_pending, load_pending, save_pending

_PendingState = tuple[Literal["restart", "dispatch"], tuple[ConfigRef, ...]]
_DispatchConfigApplied = Callable[[Moment, frozenset[ConfigRef]], Awaitable[bool]]


class PendingStampFlow:
    """待办戳账本"""

    def __init__(self, dispatch: _DispatchConfigApplied) -> None:
        # 派发能力由宿主注入，本类不持引擎子管理器引用
        self._dispatch = dispatch

    def combine(
        self, action: Literal["restart", "dispatch"], changed: tuple[ConfigRef, ...]
    ) -> tuple[_PendingState, _PendingState | None]:
        """把新动作并入尚未结清的待办"""
        previous = load_pending()
        items = set(changed)
        if previous is not None:
            items.update(previous[1])
        ordered = tuple(sorted(items, key=lambda item: (item.section, item.key)))
        if action == "restart" or (previous is not None and previous[0] == "restart"):
            return ("restart", ordered), previous
        return ("dispatch", ordered), previous

    def stamp(self, pending: _PendingState) -> None:
        """落待办戳"""
        save_pending(*pending)

    def clear(self) -> None:
        """清待办戳"""
        discard_pending()

    def restore(self, previous: _PendingState | None) -> None:
        """写失败后把待办恢复成本批之前的账"""
        if previous is None:
            discard_pending()
        else:
            save_pending(*previous)

    async def replay(self, refs: tuple[ConfigRef, ...]) -> bool:
        """按时机订阅重放同一批改动"""
        return await self._dispatch(Moment.CONFIG_APPLIED, frozenset(refs))

    async def replay_now(
        self,
        pending: _PendingState,
        previous: _PendingState | None,
        changed: tuple[ConfigRef, ...],
    ) -> bool:
        """立即重放本批改动，成后清待办或恢复原来的待重启"""
        immediate = (
            pending
            if previous is None or previous[0] == "dispatch"
            else ("dispatch", changed)
        )
        if not await self.replay(immediate[1]):
            return False
        if previous is None or previous[0] == "dispatch":
            self.clear()
        else:
            self.stamp(previous)
        return True
