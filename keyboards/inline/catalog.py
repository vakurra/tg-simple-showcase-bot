from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboards.builders import get_inline_keyboard
from constants import emoji


def get_catalog_inline_kb():
    """Создает кнопку запуска inline-поиска."""

    keyboard = InlineKeyboardBuilder()

    keyboard.row(
        InlineKeyboardButton(
            text="Быстрый поиск",
            switch_inline_query_current_chat="",
            icon_custom_emoji_id=emoji.SEARCH.custom_id,
            style="primary",
        ),
    )

    return keyboard.as_markup()


def get_product_inline_kb(
    product_id: int,
    *,
    in_cart: bool = False,
):
    """Создает клавиатуру карточки услуги."""

    keyboard = InlineKeyboardBuilder()

    if in_cart:
        keyboard.row(
            InlineKeyboardButton(
                text="Удалить из корзины",
                callback_data=f"remove_from_cart_{product_id}",
                icon_custom_emoji_id=emoji.DELETE.custom_id,
                style="danger",
            ),
        )

        keyboard.row(
            InlineKeyboardButton(
                text="Перейти к оформлению заказа",
                callback_data="cart",
                icon_custom_emoji_id=emoji.CART.custom_id,
                style="success",
            ),
        )
    else:
        keyboard.row(
            InlineKeyboardButton(
                text="Добавить",
                callback_data=f"add_to_cart_{product_id}",
                icon_custom_emoji_id=emoji.ADD_TO_CART.custom_id,
                style="success",
            ),
        )

    keyboard.row(
        InlineKeyboardButton(
            text="Продолжить поиск",
            switch_inline_query_current_chat="",
            icon_custom_emoji_id=emoji.SEARCH.custom_id,
            style="primary",
        ),
    )

    return keyboard.as_markup()