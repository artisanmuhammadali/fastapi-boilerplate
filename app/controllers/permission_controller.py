from fastapi import HTTPException
from sqlalchemy.orm import Session
from math import ceil

from api.schemas.permissions import PermissionResponse
from app.models.permission import Permission
from utils.decorators import handle_exceptions
from api.schemas.common import PaginatedResponse, PaginationResponse

class PermissionController:

    @handle_exceptions
    def index(
        db: Session,
        request,
    ):
        query = (
            db.query(Permission)
            .order_by(Permission.id.desc())
        )

        if request.search:
            query = query.filter(
                Permission.name.ilike(f"%{request.search}%")
            )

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
    def create(
        db: Session,
        request,
    ):
        exist = (
            db.query(Permission)
            .filter(Permission.name == request.name)
            .first()
        )

        if exist:
            raise HTTPException(
                status_code=409,
                detail="Permission already exists",
            )

        permission = Permission(
            name=request.name,
            description=request.description,
        )

        db.add(permission)
        db.commit()
        db.refresh(permission)

        return {
            "success": True,
            "detail": "Permission created",
        }

    @handle_exceptions
    def update(
        db: Session,
        id: int,
        request,
    ):
        permission = db.get(Permission, id)

        if not permission:
            raise HTTPException(
                status_code=404,
                detail="Permission not found",
            )

        for key, value in request.model_dump(exclude_unset=True).items():
            setattr(permission, key, value)

        db.commit()
        db.refresh(permission)

        return {
            "detail": f"Permission {id} updated",
        }

    @handle_exceptions
    def delete(
        db: Session,
        id: int,
    ):
        permission = db.get(Permission, id)

        if not permission:
            raise HTTPException(
                status_code=404,
                detail="Permission not found",
            )

        db.delete(permission)
        db.commit()

        return {
            "detail": f"Permission {id} deleted",
        }