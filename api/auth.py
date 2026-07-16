from fastapi import APIRouter, Depends, File, Response, UploadFile
from sqlalchemy.orm import Session

from api.schemas.users import UserResponse
from api.schemas.auth import (
    ForgotPasswordRequest,
    LoginRequest,
    ResetPasswordRequest,
    UpdatePasswordRequest,
    UpdateProfileRequest,
)
from app.controllers.auth_controller import AuthController
from database.database import get_db
from .deps import auth_user
import app.models.user as User


auth_routes = APIRouter(prefix="/auth", tags=["Authentication"])

auth_protected_routes = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
    dependencies=[Depends(auth_user)],
)


@auth_routes.get("/user", response_model=UserResponse)
def user(
    user: User = Depends(auth_user),
    db: Session = Depends(get_db),
):
    return AuthController.user(db, user)


@auth_routes.post("/login")
def login(
    request: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    return AuthController.login_user(
        db,
        request.email,
        request.password,
        response,
    )


@auth_protected_routes.get("/logout")
def logout(
    response: Response,
    db: Session = Depends(get_db),
):
    return AuthController.logout_user(db, response)


@auth_routes.post("/forgot-password")
async def forgot_password(
    request: ForgotPasswordRequest,
    db: Session = Depends(get_db),
):
    return await AuthController.forgot_password(
        db,
        request.email,
    )


@auth_routes.post("/reset-password")
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db),
):
    return AuthController.reset_password(
        db,
        request.token,
        request.password,
        request.confirm_password,
    )


@auth_protected_routes.put("/profile")
def update_profile(
    request: UpdateProfileRequest = Depends(UpdateProfileRequest.as_form),
    profile: UploadFile | None = File(None),
    user: User = Depends(auth_user),
    db: Session = Depends(get_db),
):
    return AuthController.update_profile(
        db,
        user,
        request,
        profile,
    )


@auth_protected_routes.put("/password")
def update_password(
    request: UpdatePasswordRequest,
    user: User = Depends(auth_user),
    db: Session = Depends(get_db),
):
    return AuthController.update_password(
        db,
        user,
        request.current_password,
        request.password,
        request.confirm_password,
    )