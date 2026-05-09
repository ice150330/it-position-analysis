"""Database connection management with connection pooling."""

import sqlite3
import threading
from contextlib import contextmanager
from typing import Generator

from .config import get_settings


class DatabaseManager:
    """Thread-safe SQLite connection manager with connection caching."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._init()
        return cls._instance

    def _init(self) -> None:
        self._local = threading.local()
        self._settings = get_settings()
        db_url = self._settings.database_url
        if db_url.startswith("sqlite:///"):
            rel_path = db_url.replace("sqlite:///", "")
            self._db_path = str(self._settings.project_root / rel_path)
        else:
            self._db_path = db_url

    def _get_connection(self) -> sqlite3.Connection:
        """Get or create a thread-local connection."""
        if not hasattr(self._local, "connection") or self._local.connection is None:
            conn = sqlite3.connect(self._db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            self._local.connection = conn
        return self._local.connection

    @contextmanager
    def get_db(self) -> Generator[sqlite3.Connection, None, None]:
        """Context manager for database connections."""
        conn = self._get_connection()
        try:
            yield conn
        except Exception:
            conn.rollback()
            raise

    def execute(
        self, query: str, params: tuple = ()
    ) -> list[sqlite3.Row]:
        """Execute a query and return all rows."""
        with self.get_db() as conn:
            cursor = conn.execute(query, params)
            return cursor.fetchall()

    def execute_one(self, query: str, params: tuple = ()) -> sqlite3.Row | None:
        """Execute a query and return the first row."""
        with self.get_db() as conn:
            cursor = conn.execute(query, params)
            return cursor.fetchone()

    def execute_script(self, script: str) -> None:
        """Execute a SQL script."""
        with self.get_db() as conn:
            conn.executescript(script)
            conn.commit()

    def close_all(self) -> None:
        """Close all thread-local connections."""
        if hasattr(self._local, "connection") and self._local.connection:
            self._local.connection.close()
            self._local.connection = None


# Global instance
db_manager = DatabaseManager()


def get_db() -> DatabaseManager:
    """Get the global database manager instance."""
    return db_manager
