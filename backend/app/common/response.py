"""Unified API response format."""

from typing import Any, TypeVar, Generic
from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiResponse(BaseModel, Generic[T]):
    """Standard API response wrapper."""

    code: int = Field(default=200, description="Business code")
    message: str = Field(default="success", description="Response message")
    data: T | None = Field(default=None, description="Response payload")


class PaginatedData(BaseModel, Generic[T]):
    """Paginated data structure."""

    total: int = Field(description="Total item count")
    page: int = Field(description="Current page")
    page_size: int = Field(description="Items per page")
    pages: int = Field(description="Total pages")
    items: list[T] = Field(description="Page items")


def success_response(data: Any = None, message: str = "success") -> dict[str, Any]:
    """Create a success response."""
    return {"code": 200, "message": message, "data": data}


def error_response(message: str, code: int = 500, details: dict | None = None) -> dict[str, Any]:
    """Create an error response."""
    return {"code": code, "message": message, "data": details}


def paginated_response(
    items: list[Any], total: int, page: int, page_size: int
) -> dict[str, Any]:
    """Create a paginated response."""
    pages = (total + page_size - 1) // page_size
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "page": page,
            "page_size": page_size,
            "pages": pages,
            "items": items,
        },
    }
