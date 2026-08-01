from keyboards.builders import get_inline_keyboard
from database.models import Category, Product
from constants import emoji


def get_categories_inline_kb(categories: list[Category]):
    """Создает inline-клавиатуру со списком категорий."""

    buttons = {
        category.name: (f"category_{category.id}", "primary", None)
        for category in categories
    }

    return get_inline_keyboard(buttons=buttons, sizes=(1,))


def get_products_inline_kb(products: list[Product]):
    """Создает inline-клавиатуру со списком товаров."""

    buttons = {
        f"{product.name} — {product.price} 🪙": (f"product_{product.id}", None, None)
        for product in products
    }

    buttons["К категориям"] = ("catalog", "danger", emoji.BACK)

    return get_inline_keyboard(buttons=buttons, sizes=(1,))


def get_product_inline_kb(product: Product):
    """Создает inline-клавиатуру карточки товара."""

    return get_inline_keyboard(
        buttons={
            "Добавить 1 шт.": (f"add_to_cart_{product.id}", "success", emoji.ADD),
            "Добавить несколько": (f"set_quantity_{product.id}", "success", emoji.ADD),
            "К товарам": (f"category_{product.category_id}", "danger", emoji.BACK),
        },
        sizes=(1,),
    )