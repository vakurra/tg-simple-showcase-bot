from dataclasses import dataclass
from enum import StrEnum
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select

from database.models import CartItem, Order, OrderItem, User


class OrderResultStatus(StrEnum):
    """Статусы результата оформления заказа."""

    SUCCESS = "success"
    EMPTY_CART = "empty_cart"
    INSUFFICIENT_BALANCE = "insufficient_balance"
    INSUFFICIENT_STOCK = "insufficient_stock"


@dataclass
class OrderResult:
    """Результат оформления заказа."""

    status: OrderResultStatus
    order: Order | None = None
    restocked_products: list[str] | None = None


class OrderService:
    """Сервис для работы с заказами."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_order(self, user: User) -> OrderResult:
        """Создает заказ из текущей корзины пользователя."""

        stmt = (
            select(CartItem)
            .where(CartItem.user_id == user.id)
            .options(selectinload(CartItem.product))
            .order_by(CartItem.id)
        )
        result = await self.session.scalars(stmt)
        cart_items = list(result.all())

        if not cart_items:
            return OrderResult(status=OrderResultStatus.EMPTY_CART)

        total_price = sum(item.product.price * item.quantity for item in cart_items)

        if user.balance < total_price:
            return OrderResult(status=OrderResultStatus.INSUFFICIENT_BALANCE)

        for item in cart_items:
            if item.quantity > item.product.stock:
                return OrderResult(status=OrderResultStatus.INSUFFICIENT_STOCK)

        order = Order(user_id=user.id, total_price=total_price)
        self.session.add(order)
        await self.session.flush()

        restocked_products = []

        for item in cart_items:
            product = item.product
            product.stock -= item.quantity

            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                price=product.price,
                quantity=item.quantity,
            )
            self.session.add(order_item)

            if product.stock == 0:
                product.stock = product.restock_quantity
                restocked_products.append(product.name)

        user.balance -= total_price

        for item in cart_items:
            await self.session.delete(item)

        await self.session.commit()

        return OrderResult(
            status=OrderResultStatus.SUCCESS,
            order=order,
            restocked_products=restocked_products,
        )


    async def get_user_orders(self, user_id: int) -> list[Order]:
        """Возвращает историю заказов пользователя."""

        stmt = (
            select(Order)
            .where(Order.user_id == user_id)
            .options(selectinload(Order.items))
            .order_by(Order.created_at.desc())
        )
        result = await self.session.scalars(stmt)

        return list(result.all())


    async def get_order_by_id(self, order_id: int, user_id: int) -> Order | None:
        """Возвращает заказ пользователя по ID вместе с товарами."""

        stmt = (
            select(Order)
            .where(Order.id == order_id, Order.user_id == user_id)
            .options(selectinload(Order.items))
        )

        return await self.session.scalar(stmt)
