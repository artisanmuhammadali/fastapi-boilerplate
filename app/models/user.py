from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship, deferred

from database.base import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    name: Mapped[str] = mapped_column(String(255))

    email: Mapped[str] = mapped_column(
        String(255),
        unique=True
    )

    password: Mapped[str] = deferred(
        mapped_column(String(255), nullable=False)
    )
    
    reset_token: Mapped[str | None] = mapped_column(String(255), nullable=True)
    
    reset_token_expires_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    profile: Mapped[str | None] = mapped_column(String(255), nullable=True)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
         
    role_id: Mapped[int | None] = mapped_column(
        ForeignKey("roles.id"),
        nullable=True
    )

    role: Mapped["Role"] = relationship(
        back_populates="users"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )