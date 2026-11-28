"""文件初始化

- 创建实例运行所需目录
"""

from .paths import DB_BACKUP_DIR, DB_DIR, RECORDS_DIR


def init_project_files() -> None:
    """初始化实例运行所需目录"""
    for directory in (RECORDS_DIR, DB_DIR, DB_BACKUP_DIR):
        directory.mkdir(parents=True, exist_ok=True)
