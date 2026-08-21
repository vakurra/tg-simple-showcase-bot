from aiogram import F, Router
from aiogram.types import CallbackQuery, InputRichMessage, Message

from database.models import Order
from database.session import SessionLocal
from keyboards.inline.admin_orders import get_admin_orders_inline_kb, admin_order_back_kb
from services.bot.text import TextService
from services.db.order import OrderService
from middlewares.admin import AdminMiddleware

admin_orders_router = Router()
admin_orders_router.message.middleware(AdminMiddleware())
admin_orders_router.callback_query.middleware(AdminMiddleware())

def build_admin_orders_history(
    orders: list[Order],
    text: TextService,
) -> InputRichMessage:
    """Формирует историю заказов для администратора."""

    rows = []

    for order in orders:
        username = (
            f"@{order.user.username}"
            if order.user and order.user.username
            else "—"
        )

        customer = (
            order.user.first_name
            if order.user
            else "—"
        )

        rows.append(
            f"#{order.id} | "
            f"{customer} ({username}) | "
            f"{order.created_at.strftime('%d.%m.%Y %H:%M')} | "
            f"{order.total_price} руб."
        )

    return InputRichMessage(
        blocks=[
            text.heading(
                "admin-orders-title",
                size=2,
            ),
            text.table(
                "admin-orders-table",
                header=True,
                rows="\n".join(rows),
            ),
        ],
    )


def build_admin_order(
    order: Order,
    text: TextService,
) -> InputRichMessage:
    """Формирует подробности заказа для администратора."""

    rows = [
        f"{item.product_name} | {item.price} руб."
        for item in order.items
    ]

    username = (
        f"@{order.user.username}"
        if order.user and order.user.username
        else text("profile-username-empty")
    )

    return InputRichMessage(
        blocks=[
            text.heading(
                "admin-order-title",
                size=2,
                order_number=order.order_number,
            ),
            text.paragraph(
                "admin-order-user",
                first_name=order.user.first_name,
                username=username,
                user_id=order.user_id,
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


######################################################################################


@admin_orders_router.message(F.text == "История всех заказов")
async def admin_orders_message(
    message: Message,
    text: TextService,
) -> None:
    """Показывает все заказы пользователей."""

    async with SessionLocal() as session:
        order_service = OrderService(session)
        orders = await order_service.get_all_orders()

    if not orders:
        await message.answer(
            text("admin-orders-empty"),
        )
        return

    await message.answer_rich(
        build_admin_orders_history(
            orders,
            text,
        ),
        reply_markup=get_admin_orders_inline_kb(orders),
    )


@admin_orders_router.callback_query(F.data == "admin_orders")
async def admin_orders_callback(
    callback: CallbackQuery,
    text: TextService,
) -> None:
    """Показывает все заказы пользователей."""

    async with SessionLocal() as session:
        order_service = OrderService(session)
        orders = await order_service.get_all_orders()

    if not orders:
        await callback.answer(
            text("admin-orders-empty"),
        )
        return

    await callback.message.edit_text(
        rich_message=build_admin_orders_history(
            orders,
            text,
        ),
        reply_markup=get_admin_orders_inline_kb(orders),
    )

    await callback.answer()


@admin_orders_router.callback_query(
    F.data.regexp(r"^admin_order_\d+$"),
)
async def admin_order_callback(
    callback: CallbackQuery,
    text: TextService,
) -> None:
    """Показывает подробности выбранного заказа."""

    order_id = int(
        callback.data.removeprefix("admin_order_"),
    )

    async with SessionLocal() as session:
        order_service = OrderService(session)

        order = await order_service.get_order_by_id_for_admin(
            order_id,
        )

    if order is None:
        await callback.answer(
            text("order-not-found"),
        )
        return

    await callback.message.edit_text(
        rich_message=build_admin_order(
            order,
            text,
        ),
        reply_markup=admin_order_back_kb,
    )

    await callback.answer()