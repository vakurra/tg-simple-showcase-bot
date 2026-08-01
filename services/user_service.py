from datetime import datetime

from aiogram.types import User as TgUser
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import User, UserRole


class UserService:
    """Сервис для работы с пользователями."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: int) -> User | None:
        """Возвращает пользователя по Telegram ID."""

        return await self.session.scalar(
            select(User).where(User.id == user_id)
        )

    async def get_admins(self) -> list[User]:
        """Возвращает всех администраторов."""

        result = await self.session.scalars(
            select(User).where(User.role == UserRole.ADMIN)
        )

        return list(result.all())

    async def create(self, tg_user: TgUser) -> User:
        """Создает нового пользователя."""

        user = User(
            id=tg_user.id,
            username=tg_user.username,
            first_name=tg_user.first_name,
        )

        self.session.add(user)
        await self.session.commit()

        return user

    async def update(self, user: User, tg_user: TgUser) -> User:
        """Обновляет данные пользователя из Telegram."""

        user.username = tg_user.username
        user.first_name = tg_user.first_name
        await self.session.commit()


    async def get_or_create(self, tg_user: TgUser) -> tuple[User, bool]:
        """Возвращает пользователя или создает нового."""

        user = await self.get_by_id(tg_user.id)

        if user is None:
            user = await self.create(tg_user)
            return user, True

        if user.username != tg_user.username or user.first_name != tg_user.first_name:
            await self.update(user, tg_user)

        return user, False


    async def add_bonus(self, user: User, bonus: int) -> None:
        """Начисляет пользователю ежедневный бонус."""

        user.balance += bonus
        user.last_bonus_at = datetime.now()

        await self.session.commit()


    async def reset_bonus(self, user: User) -> None:
        """Сбрасывает дату получения ежедневного бонуса."""

        user.last_bonus_at = None

        await self.session.commit()
        