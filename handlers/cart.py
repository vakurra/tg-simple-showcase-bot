from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from database.models import CartItem
from database.session import SessionLocal
from keyboards.inline.cart_kb import get_cart_inline_kb
from services.cart_service import CartService
from services.catalog_service import CatalogService
from services.order_service import OrderResultStatus, OrderService
from services.text_service import TextService
from services.user_service import UserService


cart_router = Router()


def get_cart_text(items: list[CartItem], text: TextService) -> str:
    """Формирует текст корзины."""

    total_price = sum(
        item.product.price * item.quantity
        for item in items
    )

    products = []

    for item in items:
        item_price = item.product.price * item.quantity

        products.append(
            text(
                "cart-item",
                name=item.product.name,
                price=item.product.price,
                quantity=item.quantity,
                total=item_price,
            )
        )

    return text(
        "cart-content",
        products="\n".join(products),
        total=total_price,
    )


@cart_router.message(Command("cart"))
@cart_router.message(F.text == "Корзина")
async def cart_command(message: Message, text: TextService) -> None:
    """Показывает корзину пользователя."""

    async with SessionLocal() as session:
        cart_service = CartService(session)
        items = await cart_service.get_user_items(message.from_user.id)

    if not items:
        await message.answer(text("cart-empty"))
        return

    await message.answer(
        get_cart_text(items, text),
        reply_markup=get_cart_inline_kb(items),
    )


@cart_router.callback_query(F.data.startswith("cart_increase_"))
async def cart_increase_callback(callback: CallbackQuery, text: TextService) -> None:
    """Увеличивает количество товара в корзине."""

    product_id = int(callback.data.removeprefix("cart_increase_"))

    async with SessionLocal() as session:
        catalog_service = CatalogService(session)
        cart_service = CartService(session)

        product = await catalog_service.get_product_by_id(product_id)
        cart_item = await cart_service.add_product(callback.from_user.id, product)

        if cart_item is None:
            await callback.answer(text("catalog-out-of-stock"), show_alert=True)
            return

        items = await cart_service.get_user_items(callback.from_user.id)

    await callback.message.edit_text(
        get_cart_text(items, text),
        reply_markup=get_cart_inline_kb(items),
    )
    await callback.answer()


@cart_router.callback_query(F.data.startswith("cart_decrease_"))
async def cart_decrease_callback(callback: CallbackQuery, text: TextService) -> None:
    """Уменьшает количество товара в корзине."""

    product_id = int(callback.data.removeprefix("cart_decrease_"))

    async with SessionLocal() as session:
        cart_service = CartService(session)
        await cart_service.decrease_product(callback.from_user.id, product_id)
        items = await cart_service.get_user_items(callback.from_user.id)

    if not items:
        await callback.message.edit_text(text("cart-empty"))
        await callback.answer()
        return

    await callback.message.edit_text(
        get_cart_text(items, text),
        reply_markup=get_cart_inline_kb(items),
    )
    await callback.answer()


@cart_router.callback_query(F.data == "cart_clear")
async def cart_clear_callback(callback: CallbackQuery, text: TextService) -> None:
    """Очищает корзину."""

    async with SessionLocal() as session:
        cart_service = CartService(session)
        await cart_service.clear(callback.from_user.id)

    await callback.message.edit_text(text("cart-cleared"))
    await callback.answer()


@cart_router.callback_query(F.data == "noop")
async def noop_callback(callback: CallbackQuery) -> None:
    """Закрывает callback декоративной кнопки."""

    await callback.answer()


@cart_router.callback_query(F.data == "checkout")
async def checkout_callback(callback: CallbackQuery, text: TextService) -> None:
    """Оформляет заказ."""

    async with SessionLocal() as session:
        user_service = UserService(session)
        order_service = OrderService(session)

        user = await user_service.get_by_id(callback.from_user.id)
        result = await order_service.create_order(user)

    match result.status:

        case OrderResultStatus.EMPTY_CART:
            await callback.answer(
                text("checkout-empty-cart"),
                show_alert=True,
            )
            return

        case OrderResultStatus.INSUFFICIENT_BALANCE:
            await callback.answer(
                text("checkout-insufficient-balance"),
                show_alert=True,
            )
            return

        case OrderResultStatus.INSUFFICIENT_STOCK:
            await callback.answer(
                text("checkout-insufficient-stock"),
                show_alert=True,
            )
            return

    response_text = text(
        "checkout-success",
        order_id=result.order.id,
        total=result.order.total_price,
    )

    if result.restocked_products:
        response_text += text(
            "checkout-restocked",
            products="\n".join(
                f"• {name}"
                for name in result.restocked_products
            ),
        )

    await callback.message.edit_text(response_text)
    await callback.answer()