from math import ceil

from fastapi import HTTPException
from sqlalchemy.orm import Session, joinedload

from api.schemas.common import PaginatedResponse, PaginationResponse
from api.schemas.roles import RoleResponse
from app.models.permission import Permission
from app.models.role import Role
from app.models.role_permission import RolePermission
from core.logger import logger
from utils.decorators import handle_exceptions


class RoleController:

    @handle_exceptions
    def index(db: Session, request):
        query = (
            db.query(Role)
            .options(
                joinedload(Role.role_permissions)
                .joinedload(RolePermission.permission)
            )
            .order_by(Role.id.desc())
        )

        if request.search:
            query = query.filter(Role.name.ilike(f"%{request.search}%"))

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
    def create(db: Session, request):
        exist = (
            db.query(Role)
            .filter(Role.name == request.name)
            .first()
        )

        if exist:
            raise HTTPException(
                status_code=409,
                detail="Role already exists",
            )

        role = Role(
            name=request.name,
        )

        db.add(role)
        db.commit()
        db.refresh(role)

        return {
            "success": True,
            "detail": "Role created",
        }

    @handle_exceptions
    def show(db: Session, id: int):
        role = (
            db.query(Role)
            .options(
                joinedload(Role.role_permissions)
                .joinedload(RolePermission.permission)
            )
            .filter(Role.id == id)
            .first()
        )

        if not role:
            raise HTTPException(
                status_code=404,
                detail="Role not found",
            )

        return role

    @handle_exceptions
    def update(db: Session, id: int, request):
        role = db.get(Role, id)

        if not role:
            raise HTTPException(
                status_code=404,
                detail="Role not found",
            )

        for key, value in request.model_dump(exclude_unset=True).items():
            setattr(role, key, value)

        db.commit()
        db.refresh(role)

        return {
            "detail": f"Role {id} updated",
        }

    @handle_exceptions
    def delete(db: Session, id: int):
        role = db.get(Role, id)

        if not role:
            raise HTTPException(
                status_code=404,
                detail="Role not found",
            )

        db.delete(role)
        db.commit()

        return {
            "detail": f"Role {id} deleted",
        }

    @handle_exceptions
    def assign_permissions(
        db: Session,
        id: int,
        permission_ids: list[int],
    ):
        role = db.get(Role, id)

        if not role:
            raise HTTPException(
                status_code=404,
                detail="Role not found",
            )

        permissions = (
            db.query(Permission)
            .filter(Permission.id.in_(permission_ids))
            .all()
        )

        if len(permissions) != len(permission_ids):
            raise HTTPException(
                status_code=404,
                detail="One or more permissions do not exist",
            )

        db.query(RolePermission).filter(
            RolePermission.role_id == id
        ).delete()

        db.add_all(
            [
                RolePermission(
                    role_id=id,
                    permission_id=permission.id,
                )
                for permission in permissions
            ]
        )

        db.commit()

        return {
            "message": "Permissions assigned successfully",
        }