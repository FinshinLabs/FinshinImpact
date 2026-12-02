"""会话落库

- 按会话键读写消息
- 发模型正文变化后清掉全部会话与落盘记录
- 闲置够久的会话按最后问答时间清除
"""

import asyncio
from collections import defaultdict
from pathlib import Path

from finshin_sdk import LogLevel, log
from finshin_sdk.contracts import MomentEvent
from finshin_sdk.domain.ids import SessionKey
from finshin_sdk.dto import MessageDTO, SessionDTO, SessionPatchDTO

from .._config import AIConfig
from .._utils import matches_prompt
from ._session import SessionTable, get_session_table

# 同会话两路并发写会算出同一个序号，写入按会话键串行
_write_locks: dict[SessionKey, asyncio.Lock] = defaultdict(asyncio.Lock)

# 清理半途断掉的记号，启动扫描按它补完
_PENDING_MARK = ".pending-clear"


async def _table(config: AIConfig) -> SessionTable:
    """取出本实例的会话表"""
    return await get_session_table(config.session_db)


async def _read_session(config: AIConfig, session_key: SessionKey) -> SessionDTO:
    """读会话快照

    - 库里没建过这串会话即返回空快照
    """
    return await (await _table(config)).load(session_key)


async def save_session(
    config: AIConfig, session_key: SessionKey, window: tuple[MessageDTO, ...]
) -> None:
    """覆盖写会话窗口

    - 提示词首行随窗口一起重作，序号从头排
    """
    async with _write_locks[session_key]:
        table = await _table(config)
        await table.apply_patch(
            session_key, SessionPatchDTO(append=window, reset_to_system=True)
        )


async def clear_session(config: AIConfig, session_key: SessionKey) -> None:
    """清空会话消息

    - 提示词首行随后一轮重建
    """
    async with _write_locks[session_key]:
        table = await _table(config)
        await table.apply_patch(session_key, SessionPatchDTO(reset_to_system=True))


async def _purge_history(config: AIConfig) -> None:
    """清空全部会话与落盘记录

    - 先落清理记号，删净后撤记号
    """
    _set_pending_mark(config.record_dir, True)
    await (await _table(config)).delete_all()
    if _purge_records(config.record_dir):
        _set_pending_mark(config.record_dir, False)


async def purge_on_persona_changed(config: AIConfig, event: MomentEvent) -> None:
    """发模型正文变化后清理会话与落盘记录"""
    if not config.prompt_changed():
        return
    await _purge_history(config)
    config.mark_prompt_applied()


async def purge_pending(config: AIConfig) -> None:
    """按记号补完上次没做完的历史清理

    - 记号不在即什么都没断，直接返回
    """
    if not _pending_mark(config.record_dir).exists():
        return
    log("Plg.AI.Store", LogLevel.INFO, "上次历史清理未做完，本次补完")
    await _purge_history(config)


def _pending_mark(record_dir: Path) -> Path:
    """落盘记录目录里的清理记号文件"""
    return record_dir / _PENDING_MARK


def _set_pending_mark(record_dir: Path, pending: bool) -> None:
    """落或撤清理记号

    - 记号自己动不了只记日志，不挡住清理
    """
    mark = _pending_mark(record_dir)
    try:
        if pending:
            mark.parent.mkdir(parents=True, exist_ok=True)
            mark.touch()
        else:
            mark.unlink(missing_ok=True)
    except OSError as e:
        log("Plg.AI.Store", LogLevel.ERROR, f"清理记号动不了: {mark.name}", e)


def _purge_records(record_dir: Path) -> bool:
    """清掉落盘记录并交是否全清

    - 单个删不掉继续删其他的
    """
    cleared = True
    for path in record_dir.glob("*.md"):
        try:
            path.unlink(missing_ok=True)
        except OSError as e:
            cleared = False
            log("Plg.AI.Store", LogLevel.ERROR, f"落盘记录删不掉: {path.name}", e)
    return cleared


async def purge_stale(config: AIConfig, session_key: SessionKey) -> SessionDTO:
    """发模型正文版本不符时的历史清理

    - 首条记录的提示词与当前不符即清空历史与落盘记录
    """
    prompt = config.prompt
    snapshot = await _read_session(config, session_key)
    if snapshot.messages and not matches_prompt(prompt, snapshot.messages):
        log(
            "Plg.AI.Store",
            LogLevel.INFO,
            "库内提示词与当前不符，按兜底清全部历史与记录",
        )
        await _purge_history(config)
        config.mark_prompt_applied()
        snapshot = await _read_session(config, session_key)
    return snapshot


async def purge_sessions(config: AIConfig, session_keys: tuple[SessionKey, ...]) -> int:
    """按会话键清除上下文

    - 逐键删，键不在库内即零
    - 返回清除条数
    """
    table = await _table(config)
    removed = 0
    for key in session_keys:
        removed += await table.delete(key)
    return removed


async def purge_idle_sessions(config: AIConfig, before: float) -> int:
    """清除最后问答时间早于界限的会话

    - 返回清除条数
    """
    return await (await _table(config)).delete_idle(before)
