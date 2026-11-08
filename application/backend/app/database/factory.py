"""数据库工厂：使用最终 PostgreSQL 数据。"""

from __future__ import annotations

from functools import lru_cache

from .interface import DatabaseInterface
from .postgres_repo import PostgreSQLRepository


@lru_cache(maxsize=1)
def get_database() -> DatabaseInterface:
    db = PostgreSQLRepository()
    return db


def reset_database_cache() -> None:
    get_database.cache_clear()
