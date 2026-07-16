from .base import Base
from .database import engine

# Import all models here
from app.models.user import User
from app.models.permission import Permission
from app.models.role import Role
from app.models.role_permission import RolePermission
from app.models.audit_log import AuditLog

def init_db():
    Base.metadata.create_all(bind=engine)