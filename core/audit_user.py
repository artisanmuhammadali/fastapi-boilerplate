from contextvars import ContextVar

_current_user: ContextVar[int | None] = ContextVar(
    "current_user",
    default=None
)

_current_ip: ContextVar[str | None] = ContextVar(
    "current_ip",
    default=None
)


def set_current_user(user_id: int | None):
    _current_user.set(user_id)


def get_current_user() -> int | None:
    return _current_user.get()


def clear_current_user():
    _current_user.set(None)


def set_current_ip(ip: str | None):
    _current_ip.set(ip)


def get_current_ip() -> str | None:
    return _current_ip.get()


def clear_current_ip():
    _current_ip.set(None)