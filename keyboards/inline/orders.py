from database.models import Order
from keyboards.builders import get_inline_keyboard
from constants import emoji


def get_orders_inline_kb(orders: list[Order]):
    """Создает inline-клавиатуру для истории заказов."""

    buttons = {
        "Назад": ("back_to_profile", "danger", emoji.BACK),
    }

    buttons.update(
        {
            f"Заказ №{order.order_number}": (f"order_{order.id}",None, emoji.ORDER,)
            for order in orders
        }
    )

    return get_inline_keyboard(buttons=buttons, sizes=(1, 3))


back_to_orders = get_inline_keyboard(
    buttons={
        "Назад": ("back_to_orders", "danger", emoji.BACK),
    },
    sizes=(1,),
)