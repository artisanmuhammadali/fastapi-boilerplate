from math import ceil

import bcrypt
from fastapi import HTTPException
from passlib.utils import generate_password
from sqlalchemy.orm import Session, joinedload

from api.schemas.common import PaginatedResponse, PaginationResponse
from api.schemas.users import UserResponse
from app.models.role import Role
from app.models.role_permission import RolePermission
from app.models.user import User
from core.mail import Mail
from utils.decorators import handle_exceptions


class UserController:

    @handle_exceptions
    def index(db: Session, request):
        query = (
            db.query(User)
            .options(
                joinedload(User.role)
                .joinedload(Role.role_permissions)
                .joinedload(RolePermission.permission)
            )
            .order_by(User.id.desc())
        )

        if request.search:
            query = query.filter(User.name.ilike(f"%{request.search}%"))

        total = query.count()

        data = (
            query
            .offset((request.page - 1) * request.limit)
            .limit(request.limit)
            .all()
        )
        
        return {
            "data": data,
            "pagination": {
                "page": request.page,
                "limit": request.limit,
                "total": total,
                "last_page": ceil(total / request.limit) if total else 1,
                "has_next": request.page * request.limit < total,
                "has_prev": request.page > 1,
            },
        }

    @handle_exceptions
    def show(db: Session, id: int):
        user = (
            db.query(User)
            .options(
                joinedload(User.role)
                .joinedload(Role.role_permissions)
                .joinedload(RolePermission.permission)
            )
            .filter(User.id == id)
            .first()
        )

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        return user

    @handle_exceptions
    async def create(db: Session, request):
        exist = (
            db.query(User)
            .filter(User.email == request.email)
            .first()
        )

        if exist:
            raise HTTPException(
                status_code=409,
                detail="User already exists",
            )

        password = generate_password()

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt(),
        ).decode("utf-8")

        user = User(
            name=request.name,
            email=request.email,
            password=hashed_password,
            role_id=request.role_id,
            is_active=request.is_active,
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        await Mail.send_welcome_email(
            name=request.name,
            email=request.email,
            password=password,
        )

        return {
            "success": True,
            "detail": "User created",
        }

    @handle_exceptions
    def update(db: Session, id: int, request):
        user = db.get(User, id)

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        for key, value in request.model_dump(exclude_unset=True).items():
            setattr(user, key, value)

        db.commit()
        db.refresh(user)

        return {
            "success": True,
            "detail": f"User {id} updated",
        }

    @handle_exceptions
    def delete(db: Session, id: int):
        user = db.get(User, id)

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found",
            )

        db.delete(user)
        db.commit()

        return {
            "success": True,
            "detail": f"User {id} deleted",
        }