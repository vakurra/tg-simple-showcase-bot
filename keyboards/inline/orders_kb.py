from database.models import Order
from keyboards.builders import get_inline_keyboard
from constants import emoji


def get_orders_inline_kb(orders: list[Order]):
    """Создает inline-клавиатуру для истории заказов."""

    buttons = {
        f"Заказ #{order.id}": (f"order_{order.id}", None, emoji.ORDER)
        for order in orders
    }

    return get_inline_keyboard(buttons=buttons, sizes=(3,))