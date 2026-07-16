from fastapi import APIRouter

from .users import user_routes
from .roles import role_routes
from .permissions import permission_routes
from .auth import auth_routes , auth_protected_routes

router = APIRouter()

router.include_router(auth_routes)
router.include_router(auth_protected_routes)
router.include_router(user_routes)
router.include_router(role_routes)
router.include_router(permission_routes)