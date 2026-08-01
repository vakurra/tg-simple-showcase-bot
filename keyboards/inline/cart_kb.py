from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database.models import CartItem
from constants import emoji

"""
Небольшой костыль: билдер принимает словарь, где ключ - текст кнопки.
Но тут для каждого товара одинаковые названия кнопок. Поэтому строю дефолтную клавиатуру
"""

def get_cart_inline_kb(items: list[CartItem]):
    """Создает inline-клавиатуру для управления корзиной."""

    keyboard = InlineKeyboardBuilder()

    for item in items:
        keyboard.row(
            InlineKeyboardButton(text=f"📦 {item.product.name}", callback_data="noop"),
        )
        keyboard.row(
            InlineKeyboardButton(text="➖", callback_data=f"cart_decrease_{item.product_id}"),
            InlineKeyboardButton(text=f"{item.quantity} шт.", callback_data="noop"),
            InlineKeyboardButton(text="➕", callback_data=f"cart_increase_{item.product_id}"),
        )

    keyboard.row(
        InlineKeyboardButton(text="☠️ Очистить корзину", callback_data="cart_clear"),
    )
    keyboard.row(
        InlineKeyboardButton(text="🏴‍☠️ Оформить заказ", callback_data="checkout"),
    )

    return keyboard.as_markup()