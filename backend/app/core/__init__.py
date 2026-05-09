"""Core module: configuration, database, errors, and dependencies."""

from .config import get_settings, Settings
from .database import get_db, DatabaseManager
from .errors import (
    AppException,
    NotFoundException,
    ValidationException,
    DatabaseException,
    setup_exception_handlers,
)
from .dependencies import CommonQueryParams

__all__ = [
    "get_settings",
    "Settings",
    "get_db",
    "DatabaseManager",
    "AppException",
    "NotFoundException",
    "ValidationException",
    "DatabaseException",
    "setup_exception_handlers",
    "CommonQueryParams",
]
