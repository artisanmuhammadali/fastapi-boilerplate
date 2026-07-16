from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator, model_validator

from api.schemas.permissions import PermissionResponse


class RoleListRequest(BaseModel):
    search: str | None = None
    page: int = 1
    limit: int = 20


class RoleStoreRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)


class RoleUpdateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)


class AssignPermissionsRequest(BaseModel):
    permission_ids: list[int] = Field(
        default_factory=list,
        min_length=1
    )
    
class RoleResponse(BaseModel):
    id: int
    name: str
    permissions: list[PermissionResponse] = []
    created_at: datetime | None
    updated_at: datetime | None

    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="before")
    @classmethod
    def populate_permissions(cls, role):
        if hasattr(role, "role_permissions"):
            role.permissions = [
                PermissionResponse(
                    id=rp.permission.id,
                    name=rp.permission.name,
                    created_at=rp.permission.created_at
                )
                for rp in role.role_permissions
                if rp.permission
            ]
        return role