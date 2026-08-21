from aiogram import F, Router
from aiogram.types import CallbackQuery, InputRichMessage

from database.models import Order
from database.session import SessionLocal
from keyboards.inline.orders import get_orders_inline_kb, back_to_orders
from services.bot.text import TextService
from services.db.order import OrderService


orders_router = Router()


def build_orders_history(orders: list[Order], text: TextService) -> InputRichMessage:
    """Формирует Rich Message с историей заказов."""

    rows = [
        f"№{order.order_number} | "
        f"{order.created_at.strftime('%d.%m.%Y %H:%M')} | "
        f"{order.total_price} руб."
        for order in orders
    ]

    return InputRichMessage(
        blocks=[
            text.heading("orders-title", size=2),
            text.table(
                "orders-table",
                header=True,
                rows="\n".join(rows),
            ),
        ],
    )


def build_order(order: Order, text: TextService) -> InputRichMessage:
    """Формирует Rich Message с подробностями заказа."""

    rows = []

    for item in order.items:


        rows.append(
            f"{item.product_name} | "
            f"{item.price} руб."
        )

    return InputRichMessage(
        blocks=[
            text.heading(
                "order-title",
                size=2,
                order_number=order.order_number,
            ),
            text.table(
                "order-table",
                header=True,
                rows="\n".join(rows),
            ),
            text.heading(
                "order-total",
                size=6,
                total_price=order.total_price,
            ),
        ],
    )


@orders_router.callback_query(F.data == "order_history")
@orders_router.callback_query(F.data == "back_to_orders")
async def order_history_callback(callback: CallbackQuery, text: TextService):
    """Показывает историю заказов пользователя."""

    async with SessionLocal() as session:
        order_service = OrderService(session)
        orders = await order_service.get_user_orders(callback.from_user.id)

    if not orders:
        await callback.answer(text("orders-empty"), show_alert=True)
        return

    rich_message = build_orders_history(orders, text)

    await callback.message.edit_text(
        rich_message=rich_message,
        reply_markup=get_orders_inline_kb(orders),
    )

    await callback.answer()


@orders_router.callback_query(F.data.regexp(r"^order_\d+$"))
async def order_callback(callback: CallbackQuery, text: TextService):
    """Показывает подробности выбранного заказа."""

    order_id = int(callback.data.split("_")[-1])

    async with SessionLocal() as session:
        order_service = OrderService(session)

        order = await order_service.get_order_by_id(
            order_id=order_id,
            user_id=callback.from_user.id,
        )

    if order is None:
        await callback.answer(text("order-not-found"), show_alert=True)
        return

    rich_message = build_order(order, text)

    await callback.message.edit_text(
        rich_message=rich_message,
        reply_markup=back_to_orders,
    )

    await callback.answer()