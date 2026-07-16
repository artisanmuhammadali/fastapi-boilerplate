from typing import Generic, TypeVar
from pydantic import BaseModel

T = TypeVar("T")


class PaginationResponse(BaseModel):
    page: int
    limit: int
    total: int
    last_page: int
    has_next: bool
    has_prev: bool


class PaginatedResponse(BaseModel, Generic[T]):
    data: list[T]
    pagination: PaginationResponse