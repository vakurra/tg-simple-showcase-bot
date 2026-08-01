from aiogram import F, Router, types
from aiogram.types import InputRichMessage

from database.models import Order
from database.session import SessionLocal
from keyboards.inline.orders_kb import get_orders_inline_kb
from services.order_service import OrderService


orders_router = Router()


def get_orders_markdown(orders: list[Order]) -> str:
    """Создает Rich Markdown с историей заказов пользователя."""

    rows = []

    for order in orders:
        created_at = order.created_at.strftime("%d.%m.%Y %H:%M")
        rows.append(f"| #{order.id} | {created_at} | {order.total_price} 🪙 |")

    table = "\n".join(rows)

    return f"""
## 📦 История заказов

| Заказ | Дата | Сумма |
|---|---|---|
{table}
"""


def get_order_markdown(order: Order) -> str:
    """Создает Rich Markdown с подробностями заказа."""

    rows = []

    for item in order.items:
        item_total = item.price * item.quantity
        rows.append(
            f"| {item.product_name} | {item.price} 🪙 | "
            f"{item.quantity} | {item_total} 🪙 |"
        )

    table = "\n".join(rows)
    created_at = order.created_at.strftime("%d.%m.%Y %H:%M")

    return f"""
## 🏴‍☠️ Заказ #{order.id}

**Дата:** {created_at}

| Товар | Цена | Кол-во | Сумма |
|---|---|---|---|
{table}

---

### 💰 Итого: {order.total_price} дублонов
"""


@orders_router.callback_query(F.data == "order_history")
async def order_history_callback(callback: types.CallbackQuery):
    """Показывает историю заказов пользователя."""

    async with SessionLocal() as session:
        order_service = OrderService(session)
        orders = await order_service.get_user_orders(callback.from_user.id)

    if not orders:
        await callback.answer("У тебя пока нет заказов.", show_alert=True)
        return

    rich_message = InputRichMessage(markdown=get_orders_markdown(orders))

    await callback.message.answer_rich(
        rich_message,
        reply_markup=get_orders_inline_kb(orders),
    )
    await callback.answer()


@orders_router.callback_query(F.data.regexp(r"^order_\d+$"))
async def order_callback(callback: types.CallbackQuery):
    """Показывает подробности выбранного заказа."""

    order_id = int(callback.data.split("_")[-1])

    async with SessionLocal() as session:
        order_service = OrderService(session)
        order = await order_service.get_order_by_id(order_id, callback.from_user.id)

    if order is None:
        await callback.answer("Заказ не найден 📦", show_alert=True)
        return

    rich_message = InputRichMessage(markdown=get_order_markdown(order))
    await callback.message.answer_rich(rich_message)
    await callback.answer()