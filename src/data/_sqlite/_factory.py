"""仓储装配

- 在同一连接上组装三个仓储
"""

from dataclasses import dataclass

import aiosqlite

from core import PrincipalRepository, TaskRepository
from finshin_sdk.contracts import GrantRepository

from ._grant import SqliteGrantRepository
from ._principal import SqlitePrincipalRepository
from ._task import SqliteTaskRepository


@dataclass(frozen=True, slots=True)
class Repositories:
    """同一连接下的仓储集合"""

    principal: PrincipalRepository
    task: TaskRepository
    grant: GrantRepository


def build_repositories(conn: aiosqlite.Connection) -> Repositories:
    """组装三个仓储实例"""
    return Repositories(
        principal=SqlitePrincipalRepository(conn),
        task=SqliteTaskRepository(conn),
        grant=SqliteGrantRepository(conn),
    )
