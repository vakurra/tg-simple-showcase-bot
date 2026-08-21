from collections.abc import Awaitable, Callable
from typing import Any

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from config import OWNER_ID
from database.models.user import UserRole
from database.session import SessionLocal
from services.db.user import UserService


class AdminMiddleware(BaseMiddleware):
    """Пропускает владельца и администраторов."""

    async def __call__(
        self,
        handler: Callable[
            [TelegramObject, dict[str, Any]],
            Awaitable[Any],
        ],
        event: TelegramObject,
        data: dict[str, Any],
    ) -> Any:
        user = data.get("event_from_user")

        if user is None:
            return None

        # Владелец имеет доступ всегда.
        if user.id == OWNER_ID:
            return await handler(event, data)

        async with SessionLocal() as session:
            user_service = UserService(session)
            db_user = await user_service.get_by_id(user.id)

        if db_user is None or db_user.role != UserRole.ADMIN:
            return None

        return await handler(event, data)