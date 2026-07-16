import secrets
from datetime import datetime, timedelta

import bcrypt
from fastapi import HTTPException, Response, UploadFile, status
from passlib.context import CryptContext
from sqlalchemy.orm import Session, joinedload, undefer

from api.schemas.auth import UpdateProfileRequest
from app.models.role import Role
from app.models.role_permission import RolePermission
from app.models.user import User
from core.env import env
from core.hash import Hash
from core.mail import Mail
from utils.decorators import handle_exceptions
from utils.helpers import Helper
from utils.jwt import create_access_token


class AuthController:

    @handle_exceptions
    def user(db: Session, user: dict):
        current_user = (
            db.query(User)
            .options(
                joinedload(User.role)
                .joinedload(Role.role_permissions)
                .joinedload(RolePermission.permission)
            )
            .filter(User.id == user["id"])
            .first()
        )

        if not current_user:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        return current_user

    @handle_exceptions
    def login_user(
        db: Session,
        email: str,
        password: str,
        response: Response,
    ):
        user = (
            db.query(User)
            .options(undefer(User.password))
            .filter(User.email == email)
            .first()
        )

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        if not bcrypt.checkpw(
            password.encode("utf-8"),
            user.password.encode("utf-8"),
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        access_token = create_access_token(
            {
                "user_id": user.id,
                "email": user.email,
                "name": user.name,
            }
        )

        response.set_cookie(
            key="access_token",
            value=access_token,
            httponly=True,
            secure=env.ENVIRONMENT == "production",
            samesite="lax",
            max_age=env.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )

        return {
            "success": True,
            "detail": "Login successful",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role.name if user.role else None,
                "permissions": (
                    [
                        rp.permission.name
                        for rp in user.role.role_permissions
                        if rp.permission
                    ]
                    if user.role
                    else []
                ),
            },
        }

    @handle_exceptions
    def logout_user(db: Session, response: Response):
        response.delete_cookie("access_token")

        return {
            "success": True,
            "detail": "Logged out successfully",
        }

    @handle_exceptions
    async def forgot_password(
        db: Session,
        email: str,
    ):
        user = (
            db.query(User)
            .filter(User.email == email)
            .first()
        )

        if not user:
            return {
                "success": True,
                "detail": "If an account exists, a password reset link has been sent.",
            }

        token = secrets.token_urlsafe(32)

        user.reset_token = token
        user.reset_token_expires_at = datetime.utcnow() + timedelta(minutes=30)

        db.commit()
        db.refresh(user)

        reset_url = f"{env.FRONTEND_URL}/reset-password?token={token}"

        await Mail.send_reset_password_email(
            user.email,
            reset_url,
        )

        return {
            "success": True,
            "detail": "If an account exists, a password reset link has been sent.",
        }

    @handle_exceptions
    def reset_password(
        db: Session,
        token: str,
        password: str,
        confirm_password: str,
    ):
        if password != confirm_password:
            raise HTTPException(
                status_code=422,
                detail="Passwords do not match.",
            )

        pwd_context = CryptContext(
            schemes=["bcrypt"],
            deprecated="auto",
        )

        user = (
            db.query(User)
            .filter(User.reset_token == token)
            .first()
        )

        if not user:
            raise HTTPException(
                status_code=400,
                detail="Invalid reset token.",
            )

        if user.reset_token_expires_at < datetime.utcnow():
            raise HTTPException(
                status_code=400,
                detail="Reset token has expired.",
            )

        user.password = pwd_context.hash(password)
        user.reset_token = None
        user.reset_token_expires_at = None

        db.commit()
        db.refresh(user)

        return {
            "success": True,
            "detail": "Password has been reset successfully.",
        }

    @handle_exceptions
    def update_profile(
        db: Session,
        user: dict,
        request: UpdateProfileRequest,
        profile: UploadFile | None = None,
    ):
        current_user = db.get(User, user["id"])

        if not current_user:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        email_exists = (
            db.query(User)
            .filter(
                User.email == request.email,
                User.id != current_user.id,
            )
            .first()
        )

        if email_exists:
            raise HTTPException(
                status_code=422,
                detail="Email already exists.",
            )

        current_user.name = request.name
        current_user.email = request.email

        if profile:
            current_user.profile = Helper.save_image(
                file=profile,
                folder="profile",
                old_file=current_user.profile,
            )

        db.commit()
        db.refresh(current_user)

        return {
            "success": True,
            "detail": "Profile updated successfully.",
        }

    @handle_exceptions
    def update_password(
        db: Session,
        user: dict,
        current_password: str,
        password: str,
        confirm_password: str,
    ):
        current_user = db.get(User, user["id"])

        if not current_user:
            raise HTTPException(
                status_code=404,
                detail="User not found.",
            )

        if not Hash.verify(current_password, current_user.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect.",
            )

        if password != confirm_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Passwords do not match.",
            )

        if Hash.verify(password, current_user.password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="New password must be different from the current password.",
            )

        current_user.password = Hash.make(password)

        db.commit()
        db.refresh(current_user)

        return {
            "success": True,
            "detail": "Password updated successfully.",
        }