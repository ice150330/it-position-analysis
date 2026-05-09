"""Common FastAPI dependencies."""

from typing import Annotated
from fastapi import Query
from pydantic import BaseModel, Field


class CommonQueryParams(BaseModel):
    """Common pagination and sorting parameters."""

    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    sort_by: str | None = Field(default=None, description="Sort field")
    sort_order: str = Field(default="desc", pattern="^(asc|desc)$")

    @property
    def offset(self) -> int:
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        return self.page_size


PaginationDep = Annotated[CommonQueryParams, Query()]
