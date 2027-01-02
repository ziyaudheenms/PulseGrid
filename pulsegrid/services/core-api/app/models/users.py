from datetime import datetime, timezone

from sqlalchemy import ARRAY, Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.database import Base


user_scopes = Table(
    "user_scopes",
    Base.metadata,
    Column(
        "user_id",
        String(255),
        ForeignKey("users.clerk_id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "scope_id",
        Integer,
        ForeignKey("scopes.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class User(Base):
    __tablename__ = "users"

    clerk_id: Mapped[str] = mapped_column(String(255), primary_key=True)
    username: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    feed_customiser_order: Mapped[list[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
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

    scopes: Mapped[list["Scope"]] = relationship(
        "Scope",
        secondary=user_scopes,
        back_populates="users",
        lazy="selectin",
    )
