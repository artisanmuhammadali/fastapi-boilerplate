from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PermissionListRequest(BaseModel):
    search: str | None = None
    page: int = 1
    limit: int = 20


class PermissionStoreRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)

class PermissionUpdateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=255)

class PermissionResponse(BaseModel):
    id: int
    name: str
    created_at: datetime | None

    model_config = ConfigDict(from_attributes=True)