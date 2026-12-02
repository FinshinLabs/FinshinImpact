"""仓储装配

- 在同一连接上组装四个仓储
"""

from dataclasses import dataclass

import aiosqlite

from core import (
    GrantRepository,
    MediaRepository,
    PrincipalRepository,
    TaskRepository,
)

from ._grant import SqliteGrantRepository
from ._media import SqliteMediaRepository
from ._principal import SqlitePrincipalRepository
from ._task import SqliteTaskRepository


@dataclass(frozen=True, slots=True)
class Repositories:
    """同一连接下的仓储集合"""

    principal: PrincipalRepository
    task: TaskRepository
    media: MediaRepository
    grant: GrantRepository


def build_repositories(conn: aiosqlite.Connection) -> Repositories:
    """组装四个仓储实例"""
    return Repositories(
        principal=SqlitePrincipalRepository(conn),
        task=SqliteTaskRepository(conn),
        media=SqliteMediaRepository(conn),
        grant=SqliteGrantRepository(conn),
    )
