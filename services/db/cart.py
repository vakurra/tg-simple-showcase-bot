from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import CartItem


class CartService:
    """Сервис для работы с корзиной пользователя."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_item(
        self,
        user_id: int,
        product_id: int,
    ) -> CartItem | None:
        """Возвращает услугу из корзины пользователя."""

        stmt = select(CartItem).where(
            CartItem.user_id == user_id,
            CartItem.product_id == product_id,
        )

        return await self.session.scalar(stmt)

    async def has_items(self, user_id: int) -> bool:
        """Проверяет, есть ли услуги в корзине."""

        stmt = (
            select(CartItem.id)
            .where(CartItem.user_id == user_id)
            .limit(1)
        )

        return await self.session.scalar(stmt) is not None

    async def get_user_items(
        self,
        user_id: int,
    ) -> list[CartItem]:
        """Возвращает все услуги из корзины пользователя."""

        stmt = (
            select(CartItem)
            .where(CartItem.user_id == user_id)
            .order_by(CartItem.id)
        )

        result = await self.session.scalars(stmt)

        return list(result.all())

    async def add_product(
        self,
        user_id: int,
        product_id: int,
    ) -> CartItem:
        """Добавляет услугу в корзину."""

        cart_item = await self.get_item(
            user_id,
            product_id,
        )

        if cart_item is not None:
            return cart_item

        cart_item = CartItem(
            user_id=user_id,
            product_id=product_id,
        )

        self.session.add(cart_item)

        await self.session.commit()

        return cart_item

    async def remove_product(
        self,
        user_id: int,
        product_id: int,
    ) -> None:
        """Удаляет услугу из корзины."""

        cart_item = await self.get_item(
            user_id,
            product_id,
        )

        if cart_item is None:
            return

        await self.session.delete(cart_item)
        await self.session.commit()

    async def clear(
        self,
        user_id: int,
    ) -> None:
        """Очищает корзину."""

        stmt = delete(CartItem).where(
            CartItem.user_id == user_id,
        )

        await self.session.execute(stmt)
        await self.session.commit()