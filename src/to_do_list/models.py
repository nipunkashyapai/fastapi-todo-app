from __future__ import annotations
from to_do_list.database import Base
from sqlalchemy.orm import (
    Mapped,
    mapped_column,
    relationship
)
from sqlalchemy import (
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text
)
from datetime import datetime, UTC

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key = True,
        index = True
    )

    username: Mapped[str] = mapped_column(
        String(50),
        unique = True,
        nullable = False
    )

    email: Mapped[str] = mapped_column(
        String(100),
        unique = True,
        nullable = False
    )

    password_hash: Mapped[str] = mapped_column(String(200), nullable = False)

    tasks: Mapped[list[Task]] = relationship(
        back_populates = "user",
        cascade = "all, delete-orphan"
        )


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key = True,
        index = True
    )

    title: Mapped[str] = mapped_column(
        String(100),
        nullable = False
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable = False
        )

    done: Mapped[bool] = mapped_column(default = False)

    date_created: Mapped[datetime] = mapped_column(
        DateTime(timezone = True),
        default = lambda: datetime.now(UTC)
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable = False,
        index = True
    )

    user: Mapped[User] = relationship(back_populates = "tasks")
