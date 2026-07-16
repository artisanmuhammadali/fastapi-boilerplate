from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.schemas.common import PaginatedResponse
from api.schemas.users import (
    UserResponse,
    UserStoreRequest,
    UserListRequest,
    UserUpdateRequest,
)
from app.controllers.user_controller import UserController
from database.database import get_db
from .deps import auth_user

user_routes = APIRouter(
    prefix="/users",
    tags=["Users"],
    dependencies=[Depends(auth_user)],
)


@user_routes.get("/", status_code=200, response_model=PaginatedResponse[UserResponse])
def users(
    request: UserListRequest = Depends(),
    db: Session = Depends(get_db),
):
    return UserController.index(db, request)


@user_routes.post("/")
async def store(
    request: UserStoreRequest,
    db: Session = Depends(get_db),
):
    return await UserController.create(db, request)


@user_routes.put("/{id}")
def update(
    id: int,
    request: UserUpdateRequest,
    db: Session = Depends(get_db),
):
    return UserController.update(db, id, request)


@user_routes.delete("/{id}")
def destroy(
    id: int,
    db: Session = Depends(get_db),
):
    return UserController.delete(db, id)