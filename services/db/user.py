from datetime import datetime

from aiogram.types import User as TgUser
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models.user import User, UserRole


class UserService:
    """Сервис для работы с пользователями."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: int) -> User | None:
        """Возвращает пользователя по Telegram ID."""

        return await self.session.scalar(
            select(User).where(User.id == user_id)
        )

    async def get_by_id_for_update(
        self,
        user_id: int,
    ) -> User | None:
        """Возвращает пользователя с блокировкой строки."""

        return await self.session.scalar(
            select(User)
            .where(User.id == user_id)
            .with_for_update()
        )

    async def get_admins(self) -> list[User]:
        """Возвращает всех администраторов."""

        result = await self.session.scalars(
            select(User).where(User.role == UserRole.ADMIN)
        )

        return list(result.all())

    async def add_admin(self, user_id: int) -> User | None:
        """Назначает пользователя администратором."""

        user = await self.get_by_id(user_id)

        if user is None:
            return None

        user.role = UserRole.ADMIN
        await self.session.commit()

        return user


    async def remove_admin(
        self,
        user_id: int,
        owner_id: int,
    ) -> User | None:
        """Снимает пользователя с роли администратора."""

        if user_id == owner_id:
            return None

        user = await self.get_by_id(user_id)

        if user is None:
            return None

        user.role = UserRole.DEFAULT
        await self.session.commit()

        return user

    async def create(
        self,
        tg_user: TgUser,
        referred_by_id: int | None = None,
    ) -> User:
        """Создает нового пользователя."""

        user = User(
            id=tg_user.id,
            username=tg_user.username,
            first_name=tg_user.first_name,
            referred_by_id=referred_by_id,
        )

        self.session.add(user)
        await self.session.commit()

        return user

    async def update(self, user: User, tg_user: TgUser) -> User:
        """Обновляет данные пользователя из Telegram."""

        user.username = tg_user.username
        user.first_name = tg_user.first_name
        await self.session.commit()

        return user

    async def get_or_create(
        self,
        tg_user: TgUser,
        referred_by_id: int | None = None,
    ) -> tuple[User, bool]:
        """Возвращает пользователя или создает нового."""

        user = await self.get_by_id(tg_user.id)

        if user is None:
            user = await self.create(
                tg_user=tg_user,
                referred_by_id=referred_by_id,
            )

            return user, True

        if (
            user.username != tg_user.username
            or user.first_name != tg_user.first_name
        ):
            await self.update(user, tg_user)

        return user, False
        