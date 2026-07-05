from typing import TYPE_CHECKING

from fastapi_users.db import SQLAlchemyBaseUserTable
from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.model_base import Base

if TYPE_CHECKING:
    from app.posts.models import Post


class User(SQLAlchemyBaseUserTable[int], Base):
    id: Mapped[int] = mapped_column(  # type: ignore
        Integer,
        primary_key=True,
        autoincrement=True,
    )
    posts: Mapped[list["Post"]] = relationship(
        "Post",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
