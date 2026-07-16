from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.schemas.common import PaginatedResponse
from api.schemas.permissions import (
    PermissionResponse,
    PermissionStoreRequest,
    PermissionListRequest,
    PermissionUpdateRequest,
)
from app.controllers.permission_controller import PermissionController
from database.database import get_db
from .deps import auth_user

permission_routes = APIRouter(
    prefix="/permissions",
    tags=["Permissions"],
    dependencies=[Depends(auth_user)],
)


@permission_routes.get(
    "/",
    status_code=200,
    response_model=PaginatedResponse[PermissionResponse],
)
def index(
    request: PermissionListRequest = Depends(),
    db: Session = Depends(get_db),
):
    return PermissionController.index(db, request)


@permission_routes.post("/")
def store(
    request: PermissionStoreRequest,
    db: Session = Depends(get_db),
):
    return PermissionController.create(db, request)


@permission_routes.put("/{id}")
def update(
    id: int,
    request: PermissionUpdateRequest,
    db: Session = Depends(get_db),
):
    return PermissionController.update(db, id, request)


@permission_routes.delete("/{id}")
def destroy(
    id: int,
    db: Session = Depends(get_db),
):
    return PermissionController.delete(db, id)