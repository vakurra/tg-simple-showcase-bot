from datetime import datetime, time
from enum import StrEnum

from sqlalchemy import BigInteger, DateTime, Enum, Integer, String, Boolean
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from database.base import Base


class UserRole(StrEnum):
    """Роли пользователей."""

    DEFAULT = "default"
    ADMIN = "admin"


class User(Base):
    """Модель пользователя Telegram."""

    __tablename__ = "users"

    # В качестве первичного ключа используется Telegram User ID.
    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
    )

    username: Mapped[str | None] = mapped_column(
        String(32),
        nullable=True,
    )

    first_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole),
        default=UserRole.DEFAULT,
        nullable=False,
    )

    # Баланс бонусов пользователя. 
    discount: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    # Факт получения бонуса за подписку. Одноразовый.
    sub_bonus_received: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    
    # TG_ID пользователя, по чьей ссылке запущен бот.
    referred_by_id: Mapped[int | None] = mapped_column(
        BigInteger,
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        nullable=False,
    )
