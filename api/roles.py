from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.schemas.common import PaginatedResponse
from api.schemas.roles import (
    RoleResponse,
    RoleStoreRequest,
    RoleListRequest,
    RoleUpdateRequest,
    AssignPermissionsRequest,
)
from app.controllers.role_controller import RoleController
from database.database import get_db
from .deps import auth_user

role_routes = APIRouter(
    prefix="/roles",
    tags=["Roles"],
    dependencies=[Depends(auth_user)],
)


@role_routes.get("/", status_code=200, response_model=PaginatedResponse[RoleResponse])
def index(
    request: RoleListRequest = Depends(),
    db: Session = Depends(get_db),
):
    return RoleController.index(db, request)


@role_routes.post("/")
def store(
    request: RoleStoreRequest,
    db: Session = Depends(get_db),
):
    return RoleController.create(db, request)


@role_routes.put("/{id}")
def update(
    id: int,
    request: RoleUpdateRequest,
    db: Session = Depends(get_db),
):
    return RoleController.update(db, id, request)


@role_routes.delete("/{id}")
def destroy(
    id: int,
    db: Session = Depends(get_db),
):
    return RoleController.delete(db, id)


@role_routes.post("/{id}/permissions")
def assign_permissions(
    id: int,
    request: AssignPermissionsRequest,
    db: Session = Depends(get_db),
):
    return RoleController.assign_permissions(
        db,
        id,
        request.permission_ids,
    )