"""Tests for core modules."""

import pytest
from app.core.config import get_settings, Settings
from app.core.database import DatabaseManager, get_db
from app.core.errors import AppException, NotFoundException, ValidationException


# ==================== config.py ====================

def test_settings_default():
    settings = Settings()
    assert settings.app_name == "IT岗位招聘数据分析平台"
    assert settings.debug is False


def test_get_settings_cached():
    s1 = get_settings()
    s2 = get_settings()
    assert s1 is s2


# ==================== database.py ====================

def test_db_manager_singleton():
    db1 = DatabaseManager()
    db2 = DatabaseManager()
    assert db1 is db2


def test_db_execute():
    db = get_db()
    row = db.execute_one("SELECT 1 as num")
    assert row["num"] == 1


# ==================== errors.py ====================

def test_app_exception():
    exc = AppException("test", code="TEST", status_code=400)
    assert exc.message == "test"
    assert exc.status_code == 400
    assert exc.code == "TEST"


def test_not_found_exception():
    exc = NotFoundException()
    assert exc.status_code == 404
    assert exc.code == "NOT_FOUND"


def test_validation_exception():
    exc = ValidationException(details={"field": "required"})
    assert exc.status_code == 400
    assert exc.code == "VALIDATION_ERROR"
    assert exc.details == {"field": "required"}
