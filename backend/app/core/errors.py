"""Unified exception hierarchy and error handling."""

from typing import Any
from fastapi import Request
from fastapi.responses import JSONResponse


class AppException(Exception):
    """Base application exception."""

    def __init__(self, message: str, code: str = "INTERNAL_ERROR", status_code: int = 500, details: dict | None = None):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(message)


class NotFoundException(AppException):
    """Resource not found."""

    def __init__(self, message: str = "资源未找到", details: dict | None = None):
        super().__init__(message, code="NOT_FOUND", status_code=404, details=details)


class ValidationException(AppException):
    """Invalid request parameters."""

    def __init__(self, message: str = "请求参数无效", details: dict | None = None):
        super().__init__(message, code="VALIDATION_ERROR", status_code=400, details=details)


class DatabaseException(AppException):
    """Database operation failed."""

    def __init__(self, message: str = "数据库操作失败", details: dict | None = None):
        super().__init__(message, code="DATABASE_ERROR", status_code=500, details=details)


class ServiceUnavailableException(AppException):
    """External service or model unavailable."""

    def __init__(self, message: str = "服务暂时不可用", details: dict | None = None):
        super().__init__(message, code="SERVICE_UNAVAILABLE", status_code=503, details=details)


def _make_error_response(exc: AppException) -> dict[str, Any]:
    return {
        "code": exc.code,
        "message": exc.message,
        "details": exc.details,
    }


async def _app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content=_make_error_response(exc))


async def _general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"code": "INTERNAL_ERROR", "message": "服务器内部错误", "details": {"error": str(exc)}},
    )


def setup_exception_handlers(app) -> None:
    """Register exception handlers on the FastAPI app."""
    app.add_exception_handler(AppException, _app_exception_handler)
    app.add_exception_handler(Exception, _general_exception_handler)
