"""检查窗放行的线程暂养

- 关窗或换轮时中断线程，解除父级交给模块级集合
- 线程结束自弃，跑完前不销毁
"""

from typing import TypeVar

from PySide6.QtCore import QThread

_ORPHANS: set[QThread] = set()

_Worker = TypeVar("_Worker", bound=QThread)


def abandon(workers: set[_Worker]) -> None:
    """弃用仍在运行的线程

    - 请求中断后移交给暂养集合，finished 时自弃并销毁
    """
    for worker in workers:
        worker.requestInterruption()
        if worker.isRunning():
            worker.setParent(None)
            _ORPHANS.add(worker)
            worker.finished.connect(lambda w=worker: _ORPHANS.discard(w))
            worker.finished.connect(worker.deleteLater)
    workers.clear()
