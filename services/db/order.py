from dataclasses import dataclass

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from config import (
    DISCOUNT_FIRST_ORDER,
    DISCOUNT_ORDER,
    DISCOUNT_REFERRAL,
    MAX_DISCOUNT,
)
from database.models import CartItem, Order, OrderItem, Product, User


@dataclass
class OrderResult:
    order: Order
    original_total: int
    discount: int
    total: int
    first_order: bool
    discount_increased: bool
    discount_bonus: int


class OrderService:
    """Сервис для работы с заказами."""

    def __init__(self, session: AsyncSession):
        self.session = session


    async def get_user_orders(
        self,
        user_id: int,
    ) -> list[Order]:
        """Возвращает историю заказов пользователя."""

        stmt = (
            select(Order)
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
        )

        result = await self.session.scalars(stmt)

        return list(result.all())


    async def get_order_by_id(
        self,
        order_id: int,
        user_id: int,
    ) -> Order | None:
        """Возвращает заказ пользователя вместе с позициями."""

        stmt = (
            select(Order)
            .where(
                Order.id == order_id,
                Order.user_id == user_id,
            )
            .options(
                selectinload(Order.items),
            )
        )

        return await self.session.scalar(stmt)


    async def get_user_order_count(
        self,
        user_id: int,
    ) -> int:
        """Возвращает количество заказов пользователя."""

        return await self.session.scalar(
            select(func.count(Order.id)).where(
                Order.user_id == user_id,
            )
        ) or 0

    async def create_order(
        self,
        user: User,
        items: list[CartItem],
        products: dict[int, Product],
        discount: int,
    ) -> OrderResult:
        """Создает заказ из услуг."""

        if not items:
            raise ValueError("Корзина пуста")

        original_total = 0

        for item in items:
            product = products.get(item.product_id)

            if product is None:
                raise ValueError(
                    f"Кворк {item.product_id} не найден",
                )

            original_total += product.price

        total = original_total * (100 - discount) // 100

        order_count = await self.get_user_order_count(user.id)

        first_order = order_count == 0

        max_order_number = await self.session.scalar(
            select(func.max(Order.order_number)).where(
                Order.user_id == user.id,
            )
        )

        order_number = (max_order_number or 0) + 1

        order = Order(
            user_id=user.id,
            order_number=order_number,
            total_price=total,
        )

        self.session.add(order)

        await self.session.flush()

        for item in items:
            product = products[item.product_id]

            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                product_name=product.name,
                price=product.price,
            )

            self.session.add(order_item)

        # Начисляем постоянную скидку покупателю.
        user_discount_bonus = (
            DISCOUNT_FIRST_ORDER
            if first_order
            else DISCOUNT_ORDER
        )

        old_discount = user.discount

        user.discount = min(
            user.discount + user_discount_bonus,
            MAX_DISCOUNT,
        )

        discount_increased = user.discount > old_discount
        discount_bonus = user.discount - old_discount

        # Начисляем бонус рефереру.
        if user.referred_by_id is not None:
            referrer = await self.session.scalar(
                select(User)
                .where(User.id == user.referred_by_id)
                .with_for_update()
            )

            if referrer is not None:
                referrer.discount = min(
                    referrer.discount + DISCOUNT_REFERRAL,
                    MAX_DISCOUNT,
                )

        # Удаляем услуги из корзины.
        for item in items:
            await self.session.delete(item)

        await self.session.flush()

        return OrderResult(
            order=order,
            original_total=original_total,
            discount=discount,
            total=total,
            first_order=first_order,
            discount_increased=discount_increased,
            discount_bonus=discount_bonus,
        )

    async def get_all_orders(self) -> list[Order]:
        """Возвращает все заказы всех пользователей."""

        stmt = (
            select(Order)
            .order_by(Order.created_at.desc())
            .options(
                selectinload(Order.items),
                selectinload(Order.user),
            )
        )

        result = await self.session.scalars(stmt)

        return list(result.all())


    async def get_order_by_id_for_admin(
        self,
        order_id: int,
    ) -> Order | None:
        """Возвращает заказ по ID вместе с пользователем и позициями."""

        stmt = (
            select(Order)
            .where(Order.id == order_id)
            .options(
                selectinload(Order.items),
                selectinload(Order.user),
            )
        )

        return await self.session.scalar(stmt)