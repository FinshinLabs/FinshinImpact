"""按串行键分串的热队列"""

import asyncio

from finshin_sdk.contracts import TaskItem


def serial_key(item: TaskItem) -> str:
    """串行键由主体键与任务类型拼成"""
    return f"{item.principal_key}.{item.kind}"


class HotQueue:
    """串行队列

    - 同一串多项排一串，按到达先后消费
    - 串排空即释放该串的键
    """

    def __init__(self) -> None:
        self._by_serial: dict[str, list[TaskItem]] = {}
        self._lock = asyncio.Lock()

    async def push(self, item: TaskItem) -> TaskItem:
        """按到达顺序入队"""
        async with self._lock:
            self._by_serial.setdefault(serial_key(item), []).append(item)
            return item

    async def pop_next(self, key: str) -> TaskItem | None:
        """取出该串队首任务"""
        async with self._lock:
            rows = self._by_serial.get(key)
            if not rows:
                self._release(key)
                return None
            nxt = rows.pop(0)
            if not rows:
                self._release(key)
            return nxt

    def size(self, key: str) -> int:
        """该串当前排队条数"""
        return len(self._by_serial.get(key, ()))

    async def discard_all(self) -> int:
        """丢弃全部串的排队项"""
        async with self._lock:
            count = sum(len(rows) for rows in self._by_serial.values())
            for key in list(self._by_serial):
                self._release(key)
            return count

    def _release(self, key: str) -> None:
        """清掉一个串的排队项

        - 调用方必须持锁
        """
        self._by_serial.pop(key, None)
