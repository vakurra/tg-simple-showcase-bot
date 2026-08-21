from database.models import Order
from keyboards.builders import get_inline_keyboard
from constants import emoji


def get_admin_orders_inline_kb(orders: list[Order]):
    """Создает inline-клавиатуру истории заказов для администратора."""

    buttons = {
        "Назад": (
            "back_to_admin",
            "danger",
            emoji.BACK,
        ),
    }

    buttons.update(
        {
            f"#{order.id}": (
                f"admin_order_{order.id}",
                None,
                emoji.ORDER,
            )
            for order in orders
        }
    )

    return get_inline_keyboard(
        buttons=buttons,
        sizes=(1, 4),
    )


admin_order_back_kb = get_inline_keyboard(
    buttons={
        "Назад к заказам": (
            "admin_orders",
            "danger",
            emoji.BACK,
        ),
    },
    sizes=(1,),
)