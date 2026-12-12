"""迁移执行器

- 按登记表 VERSIONS 元组顺序加载宿主与插件迁移
- 配置计划、根档案脚本与库结构声明按此顺序执行
- 计划形状不对即跳过这份实例，磁盘保持原样
"""

import ast
import copy
import importlib.util
import json
import re
import shutil
import sqlite3
import sys
import tomllib
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any, Protocol, cast

from finshin_sdk.migration import (
    ConfigAddress,
    ConfigChange,
    DbChange,
    DbTarget,
    MigrationInstance,
    MigrationPlan,
    PathChange,
    load_version_modules,
)

from ..atomic_write import write_text_atomic
from ..plugin_state import PLUGINS_BLOCK_KEY, StateKeys
from ..profile_env import INSTANCE_PROFILE_NAME
from ._toml import render

if TYPE_CHECKING:
    import aiosqlite

# 迁移对象与备份后缀
_CONFIG_NAME = "config.toml"
_CONFIG_DIR_NAME = "config"
_BACKUP_SUFFIX = ".bak"
_NOTES_KEY = "notes"
_RESERVED_NAMES = frozenset({_NOTES_KEY, "id"})

# 插件短名拼迁移包名用，非标识符字符一律换成下划线
_MODULE_NAME_UNSAFE = re.compile(r"[^0-9A-Za-z_]")

# 版本串与登记表的安全字符，拦截路径分隔与控制字符
_VERSION_CHARS = re.compile(r"[0-9A-Za-z._-]+")

# 库结构标识符只许裸名，空串、引号与空白都在拼 SQL 之前拦下
_DB_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

# 登记包与版本目录
_MIGRATION_DIR_NAME = "migration"
_MIGRATION_PACKAGE = "migration"

_BACKUP_KEEP = 3  # 超出份数即删最旧

# 含微秒，同一秒内连续迁移才不会互相覆盖
_BACKUP_STAMP = "%Y%m%d-%H%M%S-%f"

_DB_BACKUP_SUFFIX = ".db"

_CONFIG_BACKUP_DIR = "backups"
_CONFIG_BACKUP_SUFFIX = ".bak"

# 每只插件每进程只跑一次配置迁移，True 成功、False 失败
_CONFIG_MIGRATED: dict[str, bool] = {}

# 失败那次的异常，供后续库迁移与调试日志还原原因
_CONFIG_FAILURES: dict[str, BaseException] = {}

# 插件迁移源码的导入白名单：标准库与接口包，其余一律拦
_ALLOWED_IMPORT_ROOTS = frozenset(sys.stdlib_module_names) | {
    "__future__",
    "finshin_sdk",
}


class PluginMigrationFailure(Exception):  # noqa: N818
    """插件配置或库迁移失败

    - system 私有异常，不引 exceptions，调用方包成 PluginMigrationError
    """


class MigrationAborted(Exception):  # noqa: N818
    """迁移冲突没人拍板或覆盖备份、覆盖写入失败

    - 抛到启动入口即停下本次启动，已写的配置留给下次
    """


class ConflictDecision(StrEnum):
    """同名文件的冲突选择

    - 保留新件、覆盖旧件、整份停下
    """

    KEEP_NEW = "keep_new"
    OVERWRITE = "overwrite"
    ABORT = "abort"


# 问人入口交出实例名、迁移账键、旧路径与新路径
_ConflictResolver = Callable[[str, str, str, str], ConflictDecision | str]


@dataclass(slots=True)
class _Instance:
    """一份实例上可动的东西

    - root 是实例目录，脚本要搬的文件都从它下面找
    - document 是 config.toml 读出的表，文件不在即空表
    """

    root: Path
    document: dict[str, Any]

    def read_profile(self) -> dict[str, Any]:
        """读自描述文件，文件不在或读不出都交空表"""
        return _read_json_object(self.root / INSTANCE_PROFILE_NAME)

    def write_profile(self, fields: Mapping[str, Any]) -> None:
        """合并顶层字段写回自描述文件

        - 写前留 `.bak`，已有则保留首次那份
        - 文件在但解析不出即抛，原文件保持原样
        """
        path = self.root / INSTANCE_PROFILE_NAME
        data: dict[str, Any] = {}
        if path.is_file():
            data = _parse_json_object(path)
            backup = path.with_name(path.name + _BACKUP_SUFFIX)
            if not backup.exists():
                shutil.copyfile(path, backup)
        data.update(fields)
        write_text_atomic(path, json.dumps(data, ensure_ascii=False, indent=2))

    def write_plugin_state(self, enabled: Sequence[str], catalog: str) -> None:
        """写自描述文件的插件状态块，块已在时保持原样"""
        data = self.read_profile()
        if PLUGINS_BLOCK_KEY in data:
            return
        self.write_profile(
            {
                PLUGINS_BLOCK_KEY: {
                    StateKeys.ENABLED.value: list(enabled),
                    StateKeys.CATALOG.value: catalog,
                }
            }
        )


class _MigrationScript(Protocol):
    """一份根档案或根配置脚本对外要交的东西"""

    def matches(self, instance: MigrationInstance) -> bool: ...

    def apply(self, instance: MigrationInstance) -> tuple[bool, list[str]]:
        """应用迁移，交出「有没有动成」与逐条说明"""
        ...


def _report_line(line: str) -> None:
    """往控制台播一句，没有控制台时丢弃"""
    if sys.stdout is not None:
        print(line)


def load_versions() -> tuple[ModuleType, ...]:
    """按登记表顺序加载版本目录并交出各自门面

    - 先接登记表包再读 VERSIONS，只加载登记过的版本
    - 加载顺序取 VERSIONS 元组顺序
    """
    # 版本目录与执行器分两棵，从 _migration_runner 上两级才到 src，勿改回 .parent
    versions_dir = Path(__file__).resolve().parents[2] / _MIGRATION_DIR_NAME
    package = _load_package(_MIGRATION_PACKAGE, versions_dir)
    return load_version_modules(package, _registered_versions(package))


def run_all(
    instances_dir: Path,
    report: Callable[[str], None] = _report_line,
    *,
    resolve_conflict: _ConflictResolver | None = None,
) -> int:
    """扫过 instances 下每个实例，返回有改动的份数

    - 任何一份按停即抛 MigrationAborted，整轮中断，已跑过的改动留在盘上
    """
    if not instances_dir.is_dir():
        return 0
    return sum(
        1
        for entry in sorted(instances_dir.iterdir())
        if entry.is_dir()
        and run_instance(entry, report=report, resolve_conflict=resolve_conflict)
    )


def run_instance(
    instance_dir: Path,
    *,
    report: Callable[[str], None] = _report_line,
    resolve_conflict: _ConflictResolver | None = None,
) -> bool:
    """迁移一份实例，返回是否动过盘

    - 版本目录或声明形状失败即这份实例停下，磁盘保持原样
    - 根档案脚本出错或配置写回失败即交 False，此前已搬的文件与已写的 `profile.json` 不回滚
    - 同名文件冲突交问人入口，没人拍板即抛 MigrationAborted
    """
    config = _current_config(instance_dir)
    document: dict[str, Any] = {}
    if config.is_file():
        try:
            document = tomllib.loads(config.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as e:
            report(f"{instance_dir.name}：配置读不出，未动（{e}）")
            return False

    plan = _migration_plan(instance_dir.name, report)
    if plan is None:
        return False
    declarations, scripts = plan

    original = copy.deepcopy(document)
    instance = cast(MigrationInstance, _Instance(root=instance_dir, document=document))
    name = instance_dir.name
    moved = apply_plan(
        instance,
        declarations,
        lambda line: report(f"{name}：{line}"),
        resolve_conflict,
        ledger=name,
    )

    for script in scripts:
        try:
            if not script.matches(instance):
                continue
            changed, notes = script.apply(instance)
        except Exception as e:  # noqa: BLE001  单份脚本出错不拦启动
            label = getattr(script, "__name__", "迁移脚本")
            report(f"{name}：{label} 未跑成，整份跳过（{e}）")
            return False
        if changed:
            moved = True
        for line in notes:
            report(f"{name}：{line}")

    target = _config_target(instance_dir)
    if document == original and config == target:
        return moved

    try:
        text = render(document)
        if tomllib.loads(text) != document:
            raise ValueError("渲染读回与原数据不一致")
        target.parent.mkdir(parents=True, exist_ok=True)
        backup = target.with_name(target.name + _BACKUP_SUFFIX)
        if not backup.exists() and config.is_file():
            shutil.copyfile(config, backup)
        write_text_atomic(target, text)
        if config != target:
            config.unlink()
    except (OSError, TypeError, ValueError) as e:
        report(f"{name}：未写盘（{e}）")
        return False

    report(f"{name}：已写回，备份 {target.name}{_BACKUP_SUFFIX}")
    return True


def apply_plan(
    instance: MigrationInstance,
    plan: MigrationPlan,
    report: Callable[[str], None] = _report_line,
    resolve_conflict: _ConflictResolver | None = None,
    *,
    ledger: str = "",
) -> bool:
    """按顺序应用一份配置与文件计划，交出是否动过

    - 先校验整份计划形状，不合规即抛
    - 文件冲突先整份预检，任何一步按停都不落盘
    - 配置只改内存里的表，写回由调用方统一做
    """
    for change in plan:
        if not _valid_plan_entry(change):
            raise ValueError("迁移计划里有形状不对的声明")
    decisions = _preflight_paths(instance.root, plan, resolve_conflict, ledger)
    moved = False
    for index, change in enumerate(plan):
        if isinstance(change, ConfigChange):
            moved = _apply_config_change(instance.document, change, report) or moved
        else:
            moved = (
                _apply_path_change(
                    instance.root, change, decisions.get(index, "skip"), report
                )
                or moved
            )
    return moved


def _preflight_paths(
    root: Path,
    plan: MigrationPlan,
    resolve_conflict: _ConflictResolver | None,
    ledger: str,
) -> dict[int, str]:
    """先把文件搬移的冲突全部问清，任何一步按停即抛"""
    decisions: dict[int, str] = {}
    for index, change in enumerate(plan):
        if not isinstance(change, PathChange) or change.after is None:
            continue
        before = cast(str, change.before)
        old = root / before
        new = root / change.after
        if not old.is_file():
            decisions[index] = "skip"
            continue
        if not new.exists():
            decisions[index] = "move"
            continue
        if new.is_file() and _same_bytes(old, new):
            decisions[index] = "dedupe"
            continue
        if resolve_conflict is None:
            raise MigrationAborted(f"{before} 与 {change.after} 冲突，没人拍板")
        raw = resolve_conflict(root.name, ledger, before, change.after)
        try:
            choice = ConflictDecision(raw)
        except ValueError:
            choice = ConflictDecision.ABORT
        if choice == ConflictDecision.ABORT:
            raise MigrationAborted(f"{before} 与 {change.after} 冲突，本次启动停下")
        decisions[index] = choice.value
    return decisions


def _apply_path_change(
    root: Path,
    change: PathChange,
    decision: str,
    report: Callable[[str], None],
) -> bool:
    """按预检结果搬移或删除一份文件"""
    before = cast(str, change.before)
    old = root / before
    if change.after is None:
        return _delete_path(old, before, report)
    after = change.after
    new = root / after
    if decision == "skip":
        if old.is_file():
            report(f"{before} 未搬，没有同内容目标可认")
        return False
    if decision == "dedupe":
        try:
            old.unlink()
        except OSError as e:
            report(f"{before} 与目标同内容，旧件未删（{e}）")
            return False
        report(f"{before} 与 {after} 同内容，旧件已删")
        return True
    if decision == ConflictDecision.KEEP_NEW.value:
        try:
            old.unlink()
        except OSError as e:
            report(f"{before} 未删（{e}）")
            return False
        report(f"{after} 保留新内容，{before} 已删")
        return True
    if decision == ConflictDecision.OVERWRITE.value:
        return _overwrite_path(old, new, before, after, report)
    return _move_path(old, new, before, after, report)


def _move_path(
    old: Path,
    new: Path,
    before: str,
    after: str,
    report: Callable[[str], None],
) -> bool:
    """复制到新位置并逐字节核对，再删旧件"""
    try:
        new.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(old, new)
        if not _same_bytes(old, new):
            new.unlink(missing_ok=True)
            report(f"{before} 复制后核对不一致，旧件保留")
            return False
    except OSError as e:
        report(f"{before} 未搬成（{e}）")
        return False
    try:
        old.unlink()
    except OSError as e:
        report(f"{before} 已复制，旧件未删（{e}）")
        return False
    report(f"{before} -> {after}")
    return True


def _overwrite_path(
    old: Path,
    new: Path,
    before: str,
    after: str,
    report: Callable[[str], None],
) -> bool:
    """先备份目标再覆盖，备份或覆盖核对失败即抛 MigrationAborted"""
    backup = _next_backup(new)
    try:
        shutil.copyfile(new, backup)
        if not _same_bytes(new, backup):
            raise OSError("备份后核对不一致")
    except OSError as e:
        raise MigrationAborted(f"覆盖前备份 {after} 失败（{e}）") from e
    try:
        shutil.copyfile(old, new)
        if not _same_bytes(old, new):
            raise OSError("覆盖后核对不一致")
    except OSError as e:
        raise MigrationAborted(f"覆盖 {after} 失败（{e}）") from e
    try:
        old.unlink()
    except OSError as e:
        report(f"{before} 已覆盖，旧件未删（{e}）")
        return True
    report(f"{before} 覆盖 {after}，旧件已删，备份 {backup.name}")
    return True


def _delete_path(path: Path, before: str, report: Callable[[str], None]) -> bool:
    """删文件或空目录，非空目录跳过"""
    if not path.exists():
        return False
    if path.is_dir():
        try:
            if any(path.iterdir()):
                report(f"{before} 目录非空，未删")
                return False
            path.rmdir()
        except OSError as e:
            report(f"{before} 未删（{e}）")
            return False
        report(f"{before} 空目录已删")
        return True
    try:
        path.unlink()
    except OSError as e:
        report(f"{before} 未删（{e}）")
        return False
    report(f"{before} 已删")
    return True


async def run_database(
    conn: "aiosqlite.Connection",
    db_path: Path,
    backup_dir: Path,
    apply_schema: Callable[["aiosqlite.Connection"], Awaitable[None]],
) -> None:
    """把宿主库结构补到最新形状

    - 先探全部声明目标，一个都不在即不备份、不删，直接按最新建表语句补表
    - 有目标先备份整库，再按版本顺序逐版本一个事务
    - 收尾按最新形状补齐缺的表与索引
    """
    plans = _database_version_plans(load_versions())
    if not any(
        [
            await _db_target_exists(conn, change.target)
            for _, plan in plans
            for change in plan
        ]
    ):
        await apply_schema(conn)
        await conn.commit()
        return

    await _backup(db_path, backup_dir, conn)
    for _version, plan in plans:
        if not plan:
            continue
        try:
            for change in plan:
                await _drop_target(conn, change.target)
            await conn.commit()
        except Exception:
            await conn.rollback()
            raise

    await apply_schema(conn)
    await conn.commit()


def run_plugin_database(short: str, migration_root: Path, data_dir: Path) -> None:
    """同步跑一只插件的私有库迁移

    - 配置迁移记为失败时直接抛，库保持原样
    - 按登记表 VERSIONS 元组顺序逐版本一个事务
    - 加载前先扫迁移源码的导入范围
    - 库路径取相对名并做解析逃逸检查，库文件不在即跳过
    - 任何失败统一包成 PluginMigrationFailure
    """
    if _CONFIG_MIGRATED.get(short) is False:
        raise PluginMigrationFailure("配置迁移此前已失败") from _CONFIG_FAILURES.get(
            short
        )
    try:
        _run_plugin_database(short, migration_root, data_dir)
    except PluginMigrationFailure:
        raise
    except Exception as e:
        raise PluginMigrationFailure() from e


def run_plugin_config(
    short: str,
    migration_root: Path,
    instance_root: Path,
    resolve_conflict: _ConflictResolver | None = None,
) -> None:
    """同步跑一只插件或适配器的配置迁移

    - 每只每进程跑一次，成功与失败都记账
    - 已记失败直接抛，同进程再调照抛
    - 登记表缺省即跳过并记成功
    - 任何失败统一包成 PluginMigrationFailure
    """
    state = _CONFIG_MIGRATED.get(short)
    if state is True:
        return
    if state is False:
        raise PluginMigrationFailure("配置迁移此前已失败") from _CONFIG_FAILURES.get(
            short
        )
    try:
        _run_plugin_config(short, migration_root, instance_root, resolve_conflict)
    except (PluginMigrationFailure, MigrationAborted) as e:
        _CONFIG_MIGRATED[short] = False
        _CONFIG_FAILURES[short] = e
        raise
    except Exception as e:
        _CONFIG_MIGRATED[short] = False
        _CONFIG_FAILURES[short] = e
        raise PluginMigrationFailure() from e
    _CONFIG_MIGRATED[short] = True


def _run_plugin_database(short: str, migration_root: Path, data_dir: Path) -> None:
    if not (migration_root / "__init__.py").is_file():
        return
    _scan_migration_sources(migration_root)
    package = _load_package(_plugin_package_name(short), migration_root)
    versions = load_version_modules(package, _registered_versions(package))
    plans = _database_version_plans(versions)
    if not any(plan for _, plan in plans):
        return
    database = getattr(package, "DATABASE", None)
    db_path = _database_path(database, data_dir)
    if not db_path.is_file():
        return

    backup_dir = data_dir / "backups"
    conn = sqlite3.connect(db_path)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        if not any(
            _sync_db_target_exists(conn, change.target)
            for _, plan in plans
            for change in plan
        ):
            return
        backup_dir.mkdir(parents=True, exist_ok=True)
        _sync_backup(db_path, backup_dir)
        for _version, plan in plans:
            if not plan:
                continue
            try:
                for change in plan:
                    _sync_drop_target(conn, change.target)
                conn.commit()
            except Exception:
                conn.rollback()
                raise
    finally:
        conn.close()


def _run_plugin_config(
    short: str,
    migration_root: Path,
    instance_root: Path,
    resolve_conflict: _ConflictResolver | None,
) -> None:
    if not (migration_root / "__init__.py").is_file():
        return
    _scan_migration_sources(migration_root)
    package = _load_package(_plugin_package_name(short), migration_root)
    versions = load_version_modules(package, _registered_versions(package))
    plan: MigrationPlan = tuple(
        change for version in versions for change in _version_plan(version)
    )
    if not plan:
        return

    config = _current_config(instance_root)
    document: dict[str, Any] = {}
    if config.is_file():
        try:
            document = tomllib.loads(config.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as e:
            raise PluginMigrationFailure() from e
    original = copy.deepcopy(document)
    instance = cast(MigrationInstance, _Instance(root=instance_root, document=document))
    apply_plan(
        instance,
        plan,
        lambda line: _report_line(f"{short}：{line}"),
        resolve_conflict,
        ledger=short,
    )

    if document == original:
        return
    try:
        text = render(document)
        if tomllib.loads(text) != document:
            raise ValueError("渲染读回与原数据不一致")
        target = _config_target(instance_root)
        target.parent.mkdir(parents=True, exist_ok=True)
        if config.is_file():
            _config_backup(config, target)
        write_text_atomic(target, text)
        if config != target and config.is_file():
            config.unlink()
    except (OSError, TypeError, ValueError) as e:
        raise PluginMigrationFailure() from e


def _config_backup(config: Path, target: Path) -> None:
    """复制配置备份，留最近三份"""
    backup_dir = target.parent / _CONFIG_BACKUP_DIR
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime(_BACKUP_STAMP)
    backup = backup_dir / f"{target.stem}-{stamp}{_CONFIG_BACKUP_SUFFIX}"
    try:
        shutil.copyfile(config, backup)
    except OSError as e:
        raise PluginMigrationFailure() from e
    pattern = f"{target.stem}-*{_CONFIG_BACKUP_SUFFIX}"
    for old in sorted(backup_dir.glob(pattern), reverse=True)[_BACKUP_KEEP:]:
        old.unlink()


def _migration_plan(
    name: str, report: Callable[[str], None]
) -> tuple[MigrationPlan, tuple[_MigrationScript, ...]] | None:
    """取全部版本的配置计划与根脚本，加载失败报一句后交 None"""
    try:
        versions = load_versions()
        declarations: MigrationPlan = tuple(
            change for version in versions for change in _version_plan(version)
        )
        scripts = tuple(
            cast(_MigrationScript, script)
            for version in versions
            for script in _module_tuple(version, "ROOT_FILE_MIGRATIONS")
        )
    except Exception as e:  # noqa: BLE001  迁移目录本身坏了不拦启动
        report(f"{name}：迁移目录读不出，未动（{e}）")
        return None
    return declarations, scripts


def _database_version_plans(
    versions: Sequence[ModuleType],
) -> tuple[tuple[str, tuple[DbChange, ...]], ...]:
    """按版本取库结构删除声明，顺序即执行顺序"""
    return tuple((version.__name__, _database_plan(version)) for version in versions)


def _version_plan(version: ModuleType) -> MigrationPlan:
    """取一个版本里的迁移计划，并校验形状"""
    value = getattr(version, "MIGRATIONS", ())
    if not isinstance(value, tuple):
        raise ValueError(f"{version.__name__} 的 MIGRATIONS 不是元组")
    for change in value:
        if not _valid_plan_entry(change):
            raise ValueError(f"{version.__name__} 里有形状不对的迁移声明")
    return cast(MigrationPlan, value)


def _database_plan(version: ModuleType) -> tuple[DbChange, ...]:
    """取一个版本里的库结构声明，并校验形状"""
    value = getattr(version, "DATABASE_MIGRATIONS", ())
    if not isinstance(value, tuple):
        raise ValueError(f"{version.__name__} 的 DATABASE_MIGRATIONS 不是元组")
    for change in value:
        if not _valid_db_change(change):
            raise ValueError(f"{version.__name__} 里有形状不对的库结构声明")
    return cast(tuple[DbChange, ...], value)


def _module_tuple(version: ModuleType, field: str) -> tuple[ModuleType, ...]:
    """取一个版本里的脚本元组，缺省空元组，类型不对即抛"""
    value = getattr(version, field, ())
    if not isinstance(value, tuple) or any(
        not isinstance(item, ModuleType) for item in value
    ):
        raise ValueError(f"{version.__name__} 的 {field} 不是模块元组")
    return cast(tuple[ModuleType, ...], value)


def _valid_plan_entry(change: object) -> bool:
    if isinstance(change, ConfigChange):
        return _valid_config_change(change)
    if isinstance(change, PathChange):
        return _valid_path_change(change)
    return False


def _valid_config_change(change: ConfigChange) -> bool:
    """按有无前后地址判定改名、删除或补值，并校验各自条件"""
    before = change.before
    after = change.after
    if before is None and after is None:
        return False
    if before is not None and not _valid_address(before):
        return False
    if after is not None and not _valid_address(after):
        return False
    if not _valid_conditions(change.requires_present, change.requires_absent):
        return False

    if before is not None and after is not None:
        if not _valid_rename(before, after):
            return False
        return (
            change.value is None
            and not change.requires_present
            and not change.requires_absent
        )
    if after is None:
        return (
            before is not None
            and before.key is not None
            and change.value is None
            and not change.requires_present
            and not change.requires_absent
        )
    if after.section is None:
        return False
    return _valid_fill_value(after, change.value)


def _valid_rename(before: ConfigAddress, after: ConfigAddress) -> bool:
    """改名只许同级，层级由段与键的空缺配对"""
    if (before.section is None) != (after.section is None):
        return False
    if (before.key is None) != (after.key is None):
        return False
    if before.section is None:
        return before.source != after.source
    if before.source != after.source:
        return False
    if before.key is not None and before.section != after.section:
        return False
    return (before.section, before.key) != (after.section, after.key)


def _valid_address(address: object) -> bool:
    """来源只须非空，段与键还须避开保留名"""
    if not isinstance(address, ConfigAddress):
        return False
    if not _valid_source_name(address.source):
        return False
    if address.section is None:
        return address.key is None
    if not _valid_section_name(address.section):
        return False
    if address.key is None:
        return True
    return _valid_section_name(address.key)


def _valid_source_name(name: object) -> bool:
    return isinstance(name, str) and bool(name.strip())


def _valid_section_name(name: object) -> bool:
    return isinstance(name, str) and bool(name.strip()) and name not in _RESERVED_NAMES


def _valid_conditions(present: tuple[str, ...], absent: tuple[str, ...]) -> bool:
    if not isinstance(present, tuple) or not isinstance(absent, tuple):
        return False
    for names in (present, absent):
        if len(set(names)) != len(names):
            return False
        if any(not _valid_section_name(name) for name in names):
            return False
    return not set(present) & set(absent)


def _valid_fill_value(address: ConfigAddress, value: Any) -> bool:
    """补值本身不能为空，整段补时还须交出非空表"""
    if address.key is not None:
        return _has_content(value)
    if not isinstance(value, dict) or not value:
        return False
    return all(
        _valid_section_name(key) and _has_content(item) for key, item in value.items()
    )


def _valid_path_change(change: PathChange) -> bool:
    if change.before is None:
        return False
    if not _valid_path(change.before):
        return False
    if change.after is None:
        return True
    return _valid_path(change.after) and change.before != change.after


def _valid_path(path: object) -> bool:
    """路径只许本实例内的相对写法"""
    if not isinstance(path, str) or not path.strip() or "\\" in path:
        return False
    relative = Path(path)
    if relative.is_absolute() or relative.drive or relative.anchor:
        return False
    if not relative.parts:
        return False
    return not any(part in (".", "..") for part in relative.parts)


def _valid_db_change(change: object) -> bool:
    if not isinstance(change, DbChange):
        return False
    target = change.target
    if not isinstance(target, DbTarget):
        return False
    if target.kind not in ("table", "column", "index"):
        return False
    if not _DB_IDENTIFIER.fullmatch(target.name):
        return False
    if target.kind == "column":
        return isinstance(target.table, str) and bool(
            _DB_IDENTIFIER.fullmatch(target.table)
        )
    return target.table is None


def _apply_config_change(
    document: dict[str, Any],
    change: ConfigChange,
    report: Callable[[str], None],
) -> bool:
    """按前后地址分派改名、删除或补值"""
    before = change.before
    after = change.after
    if before is not None and after is not None:
        return _rename_config(document, before, after, report)
    if before is not None:
        return _delete_config(document, before, report)
    if after is not None:
        return _fill_config(document, after, change, report)
    return False


def _source_blocks(
    document: dict[str, Any],
) -> list[Any] | None:
    """取来源块表，缺或形状不对交 None"""
    blocks = document.get("source")
    return blocks if isinstance(blocks, list) else None


def _find_block(blocks: list[Any], source: str) -> dict[str, Any] | None:
    for block in blocks:
        if isinstance(block, dict) and block.get("id") == source:
            return block
    return None


def _rename_config(
    document: dict[str, Any],
    before: ConfigAddress,
    after: ConfigAddress,
    report: Callable[[str], None],
) -> bool:
    """按来源、段、键三级改名"""
    blocks = _source_blocks(document)
    if blocks is None:
        return False
    if before.section is None:
        return _rename_source(blocks, before, after, report)
    block = _find_block(blocks, before.source)
    if block is None:
        return False
    if before.key is None:
        return _rename_section(block, before, after, report)
    return _rename_key(block, before, after, report)


def _rename_source(
    blocks: list[Any],
    before: ConfigAddress,
    after: ConfigAddress,
    report: Callable[[str], None],
) -> bool:
    old = _find_block(blocks, before.source)
    if old is None:
        return False
    new = _find_block(blocks, after.source)
    if new is None:
        old["id"] = after.source
        report(f"{before.source} -> {after.source}")
        return True
    _merge_block(new, old)
    _remove_block(blocks, old)
    _clean_empty_notes(new)
    report(f"{before.source} 并入 {after.source}，旧来源已删")
    return True


def _rename_section(
    block: dict[str, Any],
    before: ConfigAddress,
    after: ConfigAddress,
    report: Callable[[str], None],
) -> bool:
    section = cast(str, before.section)
    target = cast(str, after.section)
    source = block.get(section)
    if not isinstance(source, dict):
        return False
    existing = block.get(target)
    if existing is None:
        block[target] = source
        del block[section]
        report(f"{section} -> {target}")
        return True
    if not isinstance(existing, dict):
        report(f"{target} 不是表，旧段未并")
        return False
    _merge_section(existing, source)
    del block[section]
    _clean_empty_notes(existing)
    report(f"{section} 并入 {target}，旧段已删")
    return True


def _rename_key(
    block: dict[str, Any],
    before: ConfigAddress,
    after: ConfigAddress,
    report: Callable[[str], None],
) -> bool:
    section = cast(str, before.section)
    values = block.get(section)
    if not isinstance(values, dict):
        return False
    old_key = cast(str, before.key)
    new_key = cast(str, after.key)
    if old_key not in values:
        return False
    if new_key in values and not _empty_value(values[new_key]):
        del values[old_key]
        report(f"{section}.{new_key} 已有同键，旧键已删")
        return True
    values[new_key] = values.pop(old_key)
    report(f"{section}.{old_key} -> {section}.{new_key}")
    return True


def _delete_config(
    document: dict[str, Any],
    address: ConfigAddress,
    report: Callable[[str], None],
) -> bool:
    blocks = _source_blocks(document)
    if blocks is None:
        return False
    block = _find_block(blocks, address.source)
    if block is None:
        return False
    values = block.get(cast(str, address.section))
    if not isinstance(values, dict):
        return False
    key = cast(str, address.key)
    if key not in values:
        return False
    del values[key]
    report(f"{address.source}.{address.section}.{key} 旧键已删")
    return True


def _fill_config(
    document: dict[str, Any],
    address: ConfigAddress,
    change: ConfigChange,
    report: Callable[[str], None],
) -> bool:
    """只在已有来源与段里给缺值或空值补默认"""
    blocks = _source_blocks(document)
    if blocks is None:
        return False
    block = _find_block(blocks, address.source)
    if block is None:
        return False
    values = block.get(cast(str, address.section))
    if not isinstance(values, dict):
        return False
    if not _conditions_hold(values, change.requires_present, change.requires_absent):
        return False
    if address.key is not None:
        if not _empty_value(values.get(address.key)):
            return False
        values[address.key] = change.value
        report(f"{address.source}.{address.section}.{address.key} 补值")
        return True

    table = change.value
    if not isinstance(table, dict):
        return False
    filled = False
    for key, value in table.items():
        if _empty_value(values.get(key)):
            values[key] = value
            filled = True
    if filled:
        report(f"{address.source}.{address.section} 补默认值")
    return filled


def _conditions_hold(
    values: dict[str, Any],
    present: tuple[str, ...],
    absent: tuple[str, ...],
) -> bool:
    return all(
        key in values and not _empty_value(values[key]) for key in present
    ) and all(key not in values or _empty_value(values[key]) for key in absent)


def _empty_value(value: Any) -> bool:
    """None、空白串与空容器算空，零与假不算"""
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, dict, set, frozenset)):
        return not value
    return False


def _has_content(value: Any) -> bool:
    return not _empty_value(value)


def _merge_block(target: dict[str, Any], source: dict[str, Any]) -> None:
    for key, value in source.items():
        if key == "id":
            continue
        if key not in target:
            target[key] = value
        elif key == _NOTES_KEY:
            continue
        elif isinstance(target[key], dict) and isinstance(value, dict):
            _merge_section(target[key], value)


def _merge_section(target: dict[str, Any], source: dict[str, Any]) -> None:
    """目标已有键保留，说明子表整块以目标为准"""
    for key, value in source.items():
        if key not in target:
            target[key] = value
        elif key == _NOTES_KEY:
            continue
        elif isinstance(target[key], dict) and isinstance(value, dict):
            _merge_section(target[key], value)


def _clean_empty_notes(container: dict[str, Any]) -> None:
    notes = container.get(_NOTES_KEY)
    if isinstance(notes, dict) and not notes:
        del container[_NOTES_KEY]


def _remove_block(blocks: list[Any], block: dict[str, Any]) -> None:
    for index, element in enumerate(blocks):
        if element is block:
            del blocks[index]
            return


def _same_bytes(first: Path, second: Path) -> bool:
    try:
        return first.read_bytes() == second.read_bytes()
    except OSError:
        return False


def _next_backup(target: Path) -> Path:
    """按 .bak、.bak.1 递增取一个没用过的备份名"""
    first = target.with_name(target.name + _BACKUP_SUFFIX)
    if not first.exists():
        return first
    index = 1
    while True:
        candidate = target.with_name(f"{target.name}{_BACKUP_SUFFIX}.{index}")
        if not candidate.exists():
            return candidate
        index += 1


def _registered_versions(package: ModuleType) -> tuple[str, ...]:
    """版本串为安全字符串，重复即拒"""
    versions = getattr(package, "VERSIONS", None)
    if not isinstance(versions, tuple) or any(
        not isinstance(version, str) or not _safe_version(version)
        for version in versions
    ):
        raise ValueError("迁移登记表缺 VERSIONS 或版本串不安全")
    if len(set(versions)) != len(versions):
        raise ValueError("迁移登记表里有重复版本")
    return cast(tuple[str, ...], versions)


def _safe_version(version: str) -> bool:
    """版本串取字母数字点下划线连字符，单点与双点即拒"""
    return bool(_VERSION_CHARS.fullmatch(version)) and version not in (".", "..")


def _load_package(module_name: str, folder: Path) -> ModuleType:
    """把点号版本目录或登记表目录接成包并执行门面"""
    cached = sys.modules.get(module_name)
    if cached is not None:
        return cached
    if not (folder / "__init__.py").is_file():
        raise ImportError(f"迁移目录读不出：{folder}")
    spec = importlib.util.spec_from_file_location(
        module_name, folder / "__init__.py", submodule_search_locations=[str(folder)]
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"迁移目录无法加载：{folder.name}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(module_name, None)
        raise
    return module


def _plugin_package_name(short: str) -> str:
    """插件迁移包名带短名，与插件真实模块名分开"""
    return f"_plugin_migration_{_MODULE_NAME_UNSAFE.sub('_', short)}"


def _scan_migration_sources(root: Path) -> None:
    """扫迁移目录下全部 py 的导入范围

    - 登记表文件的相对导入即拒
    - 版本脚本接受标准库、finshin_sdk 与同版本目录内一级相对导入
    - 其余绝对导入与跨层相对导入拦在加载前
    """
    registration = (root / "__init__.py").resolve()
    for path in sorted(root.rglob("*.py")):
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except (OSError, SyntaxError) as e:
            raise PluginMigrationFailure() from e
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if node.level:
                    if path.resolve() == registration:
                        raise PluginMigrationFailure("迁移登记表不许相对导入")
                    if node.level != 1:
                        raise PluginMigrationFailure(
                            f"迁移脚本 {path.name} 只许同目录一级相对导入"
                        )
                    continue
                if (
                    node.module
                    and node.module.partition(".")[0] not in _ALLOWED_IMPORT_ROOTS
                ):
                    raise PluginMigrationFailure(
                        f"迁移脚本 {path.name} 引了 {node.module}"
                    )
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.partition(".")[0] not in _ALLOWED_IMPORT_ROOTS:
                        raise PluginMigrationFailure(
                            f"迁移脚本 {path.name} 引了 {alias.name}"
                        )


def _database_path(database: object, data_dir: Path) -> Path:
    """校验插件库相对名并把解析结果落到 data_dir 之下"""
    if not isinstance(database, str) or not database or "\\" in database:
        raise PluginMigrationFailure("登记表 DATABASE 必须是非空相对路径")
    relative = Path(database)
    if relative.is_absolute() or relative.drive or not relative.parts:
        raise PluginMigrationFailure("登记表 DATABASE 必须是相对路径")
    if any(part in (".", "..") for part in relative.parts):
        raise PluginMigrationFailure("登记表 DATABASE 不许含 . 或 .. 段")
    base = data_dir.resolve()
    target = (data_dir / relative).resolve()
    try:
        target.relative_to(base)
    except ValueError as e:
        raise PluginMigrationFailure("登记表 DATABASE 越出插件数据目录") from e
    if target.is_dir():
        raise PluginMigrationFailure("登记表 DATABASE 指向目录")
    return target


async def _db_target_exists(conn: "aiosqlite.Connection", target: DbTarget) -> bool:
    if target.kind == "column":
        table = cast(str, target.table)
        async with conn.execute(f"PRAGMA table_info({table})") as cursor:
            rows = await cursor.fetchall()
        return any(row[1] == target.name for row in rows)
    async with conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = ? AND name = ? LIMIT 1",
        (target.kind, target.name),
    ) as cursor:
        return await cursor.fetchone() is not None


async def _drop_target(conn: "aiosqlite.Connection", target: DbTarget) -> None:
    if target.kind == "table":
        await conn.execute(f"DROP TABLE IF EXISTS {target.name}")
        return
    if target.kind == "index":
        await conn.execute(f"DROP INDEX IF EXISTS {target.name}")
        return
    table = cast(str, target.table)
    async with conn.execute(f"PRAGMA table_info({table})") as cursor:
        rows = await cursor.fetchall()
    if any(row[1] == target.name for row in rows):
        await conn.execute(f"ALTER TABLE {table} DROP COLUMN {target.name}")


def _sync_db_target_exists(conn: sqlite3.Connection, target: DbTarget) -> bool:
    if target.kind == "column":
        table = cast(str, target.table)
        rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
        return any(row[1] == target.name for row in rows)
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type = ? AND name = ? LIMIT 1",
        (target.kind, target.name),
    ).fetchone()
    return row is not None


def _sync_drop_target(conn: sqlite3.Connection, target: DbTarget) -> None:
    if target.kind == "table":
        conn.execute(f"DROP TABLE IF EXISTS {target.name}")
        return
    if target.kind == "index":
        conn.execute(f"DROP INDEX IF EXISTS {target.name}")
        return
    table = cast(str, target.table)
    rows = conn.execute(f"PRAGMA table_info({table})").fetchall()
    if any(row[1] == target.name for row in rows):
        conn.execute(f"ALTER TABLE {table} DROP COLUMN {target.name}")


def _sync_backup(db_path: Path, backup_dir: Path) -> None:
    """同步复制整库备份，留最近三份"""
    stamp = datetime.now().strftime(_BACKUP_STAMP)
    target = backup_dir / f"{db_path.stem}-{stamp}{_DB_BACKUP_SUFFIX}"
    try:
        shutil.copy2(db_path, target)
    except OSError as e:
        raise PluginMigrationFailure() from e
    pattern = f"{db_path.stem}-*{_DB_BACKUP_SUFFIX}"
    for old in sorted(backup_dir.glob(pattern), reverse=True)[_BACKUP_KEEP:]:
        old.unlink()


def _read_json_object(path: Path) -> dict[str, Any]:
    """读一份 JSON 对象，缺失、损坏或形状不对都交空表"""
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def _parse_json_object(path: Path) -> dict[str, Any]:
    """读一份必须可用的 JSON 对象，读不出即抛"""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ValueError(f"{path.name} 读不出") from e
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} 不是对象")
    return data


def _config_target(instance_dir: Path) -> Path:
    """配置文件的落点

    - 实例目录下 `config/config.toml`
    """
    return instance_dir / _CONFIG_DIR_NAME / _CONFIG_NAME


def _current_config(instance_dir: Path) -> Path:
    """迁移期优先读新位置，新位置缺时才认旧根位置"""
    target = _config_target(instance_dir)
    if target.is_file():
        return target
    legacy = instance_dir / _CONFIG_NAME
    return legacy if legacy.is_file() else target


async def _backup(
    db_path: Path, backup_dir: Path, conn: "aiosqlite.Connection"
) -> None:
    """复制整库备份文件

    - 留最近三份
    """
    # WAL 中的已提交内容先落回主文件，复制出的库才完整
    # 这行 pragma 会回一行，不取空就锁着结构，随后的删列当场被拒
    async with conn.execute("PRAGMA wal_checkpoint(FULL)") as cursor:
        await cursor.fetchall()

    stamp = datetime.now().strftime(_BACKUP_STAMP)
    target = backup_dir / f"{db_path.stem}-{stamp}{_DB_BACKUP_SUFFIX}"
    try:
        shutil.copy2(db_path, target)
    except OSError as e:
        raise RuntimeError(f"迁移前备份数据库失败：{e}") from e

    pattern = f"{db_path.stem}-*{_DB_BACKUP_SUFFIX}"
    for old in sorted(backup_dir.glob(pattern), reverse=True)[_BACKUP_KEEP:]:
        old.unlink()
