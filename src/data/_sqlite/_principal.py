"""主体仓储实装

- 按主体键写 principal 表
"""

import time

import aiosqlite

from core import PrincipalRepository
from finshin_sdk.domain.ids import ContainerCode, PlatformCode, UserId
from finshin_sdk.dto import PrincipalDTO

from ._base import SqliteRepositoryBase


class SqlitePrincipalRepository(SqliteRepositoryBase, PrincipalRepository):
    """主体仓储的 SQLite 实装"""

    async def upsert(self, principal: PrincipalDTO) -> PrincipalDTO:
        """写入主体

        - 已存在时原样不动
        """
        await self._conn.execute(
            """
            INSERT INTO principal(key, platform, container, user, created_at)
            VALUES(?, ?, ?, ?, ?)
            ON CONFLICT(key) DO NOTHING
            """,
            (
                principal.dotted,
                principal.platform,
                principal.container,
                principal.user,
                time.time(),
            ),
        )
        await self._conn.commit()
        return principal


def _to_dto(row: aiosqlite.Row) -> PrincipalDTO:
    """行转主体快照"""
    return PrincipalDTO(
        platform=PlatformCode(row["platform"]),
        container=ContainerCode(row["container"]),
        user=UserId(row["user"]),
    )
