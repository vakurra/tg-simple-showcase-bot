from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from database.models import CartItem, Product


class CartService:
    """Сервис для работы с корзиной пользователя."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_item(self, user_id: int, product_id: int) -> CartItem | None:
        """Возвращает товар из корзины пользователя."""

        stmt = select(CartItem).where(
            CartItem.user_id == user_id,
            CartItem.product_id == product_id,
        )

        return await self.session.scalar(stmt)

    async def get_user_items(self, user_id: int) -> list[CartItem]:
        """Возвращает все товары из корзины пользователя."""

        stmt = (
            select(CartItem)
            .where(CartItem.user_id == user_id)
            .options(selectinload(CartItem.product))
            .order_by(CartItem.id)
        )
        result = await self.session.scalars(stmt)

        return list(result.all())

    async def add_product(self, user_id: int, product: Product, quantity: int = 1) -> CartItem | None:
        """Добавляет указанное количество товара в корзину пользователя."""

        cart_item = await self.get_item(user_id, product.id)
        current_quantity = cart_item.quantity if cart_item else 0

        if current_quantity + quantity > product.stock:
            return None

        if cart_item is None:
            cart_item = CartItem(user_id=user_id, product_id=product.id, quantity=quantity)
            self.session.add(cart_item)
        else:
            cart_item.quantity += quantity

        await self.session.commit()
        return cart_item

    async def decrease_product(self, user_id: int, product_id: int) -> None:
        """Уменьшает количество товара в корзине или удаляет его."""

        cart_item = await self.get_item(user_id, product_id)

        if cart_item is None:
            return

        if cart_item.quantity > 1:
            cart_item.quantity -= 1
        else:
            await self.session.delete(cart_item)

        await self.session.commit()

    async def remove_product(self, user_id: int, product_id: int) -> None:
        """Удаляет товар из корзины пользователя."""

        cart_item = await self.get_item(user_id, product_id)

        if cart_item is None:
            return

        await self.session.delete(cart_item)
        await self.session.commit()

    async def clear(self, user_id: int) -> None:
        """Очищает корзину пользователя."""

        stmt = delete(CartItem).where(CartItem.user_id == user_id)
        await self.session.execute(stmt)
        await self.session.commit()