from fastapi import Request
import jwt

from core.audit_user import (
    set_current_user,
    set_current_ip,
    clear_current_user,
    clear_current_ip,
)
from core.env import env


async def auth_middleware(request: Request, call_next):

    request.state.user = None

    access_token = request.cookies.get("access_token")

    if access_token:
        try:
            payload = jwt.decode(
                access_token,
                env.SECRET_KEY,
                algorithms=[env.ALGORITHM],
            )

            request.state.user = {
                "id": payload.get("user_id"),
                "email": payload.get("email"),
                "name": payload.get("name"),
            }

            if payload.get("user_id"):
                set_current_user(payload["user_id"])

        except jwt.InvalidTokenError:
            pass

    if request.client:
        set_current_ip(request.client.host)

    try:
        return await call_next(request)
    finally:
        clear_current_user()
        clear_current_ip()