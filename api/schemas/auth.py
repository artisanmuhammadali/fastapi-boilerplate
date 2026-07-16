from fastapi.params import Form
from pydantic import BaseModel, EmailStr, Field
from typing import Annotated

class LoginRequest(BaseModel):
    email: str
    password: str
    
class ForgotPasswordRequest(BaseModel):
    email: EmailStr
    
class ResetPasswordRequest(BaseModel):
    token: str
    password: str = Field(min_length=8)
    confirm_password: str
    
class UpdateProfileRequest(BaseModel):
    name: str
    email: EmailStr

    @classmethod
    def as_form(
        cls,
        name: Annotated[str, Form(...)],
        email: Annotated[EmailStr, Form(...)],
    ):
        return cls(
            name=name,
            email=email,
        )
class UpdatePasswordRequest(BaseModel):
    current_password: str
    password: str
    confirm_password: str