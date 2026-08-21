from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboards.builders import get_inline_keyboard
from constants import emoji
from database.models import CartItem, Product


def get_cart_inline_kb(
    items: list[CartItem],
    products: dict[int, Product],
):
    """Создает клавиатуру корзины."""

    keyboard = InlineKeyboardBuilder()

    for item in items:
        product = products.get(item.product_id)

        if product is None:
            continue

        keyboard.row(
            InlineKeyboardButton(
                text=product.name,
                callback_data="noop",
                icon_custom_emoji_id=emoji.ORDER.custom_id,
            ),
        )

        keyboard.row(
            InlineKeyboardButton(
                text="Удалить",
                callback_data=f"cart_remove_{product.id}",
                icon_custom_emoji_id=emoji.DELETE.custom_id,
                style="danger",
            ),
        )

    keyboard.row(
        InlineKeyboardButton(
            text="Очистить корзину",
            callback_data="cart_clear",
            icon_custom_emoji_id=emoji.DELETE.custom_id,
            style="danger",
        ),
    )

    keyboard.row(
        InlineKeyboardButton(
            text="У меня есть промокод",
            callback_data="cart_promo",
            icon_custom_emoji_id=emoji.PROMOCODE.custom_id,
            style="primary",
        ),
    )

    keyboard.row(
        InlineKeyboardButton(
            text="Оформить заказ",
            callback_data="checkout",
            icon_custom_emoji_id=emoji.FOLLOW.custom_id,
            style="success",
        ),
    )

    return keyboard.as_markup()


cart_promo_inline_kb = get_inline_keyboard(
    buttons={
        "Отмена": ("cart_promo_cancel", "danger", emoji.CANCEL),
    },
    sizes=(1,),
)