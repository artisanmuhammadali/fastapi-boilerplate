from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field
from datetime import datetime

class UserStoreRequest(BaseModel):
    email: EmailStr
    name: str
    role_id: int
    is_active: bool = True
    
class UserListRequest(BaseModel):
    search: str | None = None
    page: int = 1
    limit: int = 20
    
class UserUpdateRequest(BaseModel):
    email: EmailStr
    name: str
    role_id: int
    is_active: bool

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool | None = False
    created_at: datetime | None

    role: object | None = Field(default=None, exclude=True)

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def role_name(self) -> str | None:
        return self.role.name if self.role else None

    @computed_field
    @property
    def permissions(self) -> list[str]:
        if not self.role:
            return []

        return [
            rp.permission.name
            for rp in self.role.role_permissions
            if rp.permission
        ]