from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    DateTime,
)
from datetime import datetime

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))


class Card(Base):
    __tablename__ = "cards"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    set_name: Mapped[str] = mapped_column(String(255))
    card_number: Mapped[str] = mapped_column(String(50))
    image_url: Mapped[str | None] = mapped_column(String(500))


class CollectionItem(Base):
    __tablename__ = "collection_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    card_id: Mapped[str] = mapped_column(ForeignKey("cards.id"))
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    psa_grade: Mapped[int | None] = mapped_column(Integer)

    __table_args__ = (
        CheckConstraint("quantity > 0", name="valid_quantity"),
        CheckConstraint("psa_grade BETWEEN 1 AND 10", name="valid_psa_grade"),
        UniqueConstraint(
            "user_id",
            "card_id",
            "psa_grade",
            name="unique_collection_item",
            postgresql_nulls_not_distinct=True,
        ),
    )


# Store authenticated user sessions
class UserSession(Base):
    __tablename__ = "sessions"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))

    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
