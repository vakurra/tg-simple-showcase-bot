from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InputRichMessage, Message

from config import MAX_DISCOUNT, OWNER_ID
from database.models.product import Product
from database.session import SessionLocal
from keyboards.inline.cart import (
    cart_promo_inline_kb,
    get_cart_inline_kb,
)
from services.bot.text import TextService
from services.db.cart import CartService
from services.db.catalog import CatalogService
from services.db.order import OrderService
from services.db.promo import PromoCodeService
from services.db.user import UserService


cart_router = Router()


class CartStates(StatesGroup):
    waiting_for_promo = State()


def build_cart(
    items,
    products: dict[int, Product],
    text: TextService,
    discount: int = 0,
) -> InputRichMessage:
    """Формирует содержимое корзины."""

    rows = []
    total = 0

    for item in items:
        product = products.get(item.product_id)

        if product is None:
            continue

        total += product.price

        rows.append(
            f"{product.name} | "
            f"{product.price} руб. | "
            f"{product.duration}"
        )

    final_total = total * (100 - discount) // 100

    if discount:
        total_block = text.heading(
            "cart-total-discount",
            size=6,
            old_total=total,
            total=final_total,
            discount=discount,
        )
    else:
        total_block = text.heading(
            "cart-total",
            size=6,
            total=total,
        )

    return InputRichMessage(
        blocks=[
            text.heading("cart-title", size=2),
            text.table(
                "cart-table",
                header=True,
                rows="\n".join(rows),
            ),
            total_block,
        ],
    )


async def get_cart_products(session, items) -> dict[int, Product]:
    """Загружает услуги, находящиеся в корзине."""

    catalog_service = CatalogService(session)

    return {
        product.id: product
        for product in await catalog_service.get_products_by_ids(
            [item.product_id for item in items]
        )
    }


async def show_cart(
    message: Message,
    user_id: int,
    text: TextService,
    state: FSMContext,
) -> None:
    """Отправляет новое сообщение с корзиной."""

    data = await state.get_data()
    promo_discount = data.get("promo_discount", 0)

    async with SessionLocal() as session:
        cart_service = CartService(session)
        user_service = UserService(session)

        items = await cart_service.get_user_items(user_id)

        if not items:
            await message.answer(text("cart-empty"))
            return

        user = await user_service.get_by_id(user_id)
        products = await get_cart_products(session, items)

    user_discount = user.discount if user else 0

    discount = min(user_discount + promo_discount, MAX_DISCOUNT)

    cart_message = await message.answer_rich(
        build_cart(
            items,
            products,
            text,
            discount=discount,
        ),
        reply_markup=get_cart_inline_kb(items, products),
    )

    await state.update_data(cart_message_id=cart_message.message_id)


async def refresh_cart(
    callback: CallbackQuery,
    text: TextService,
    state: FSMContext,
) -> None:
    """Обновляет отображение корзины."""

    data = await state.get_data()
    promo_discount = data.get("promo_discount", 0)

    async with SessionLocal() as session:
        cart_service = CartService(session)
        user_service = UserService(session)

        items = await cart_service.get_user_items(callback.from_user.id)

        if not items:
            await callback.message.edit_text(text("cart-empty"))
            return

        user = await user_service.get_by_id(callback.from_user.id)

        products = await get_cart_products(session, items)

    user_discount = user.discount if user else 0

    discount = min(user_discount + promo_discount, MAX_DISCOUNT)

    await callback.message.edit_text(
        rich_message=build_cart(
            items,
            products,
            text,
            discount=discount,
        ),
        reply_markup=get_cart_inline_kb(items, products),
    )


async def delete_promo_messages(message: Message, state: FSMContext) -> None:
    """Удаляет последнее сообщение бота с запросом промокода."""

    data = await state.get_data()
    prompt_message_id = data.get("promo_prompt_message_id")

    if prompt_message_id:
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=prompt_message_id,
            )
        except Exception:
            pass

    try:
        await message.delete()
    except Exception:
        pass

    await state.update_data(promo_prompt_message_id=None)


# ================================
# КОРЗИНА
# ================================

@cart_router.message(Command("cart"))
@cart_router.message(F.text == "Корзина")
async def cart_command(
    message: Message,
    text: TextService,
    state: FSMContext,
) -> None:
    """Показывает корзину пользователя."""

    await show_cart(
        message,
        message.from_user.id,
        text,
        state,
    )


@cart_router.callback_query(F.data == "cart")
async def cart_callback(
    callback: CallbackQuery,
    text: TextService,
    state: FSMContext,
) -> None:
    """Показывает корзину по инлайн-кнопке."""

    await show_cart(
        callback.message,
        callback.from_user.id,
        text,
        state,
    )

    await callback.answer()


@cart_router.callback_query(F.data == "noop")
async def noop_callback(callback: CallbackQuery) -> None:
    """Закрывает callback декоративной кнопки."""

    await callback.answer()


@cart_router.callback_query(F.data == "cart_clear")
async def cart_clear_callback(
    callback: CallbackQuery,
    text: TextService,
    state: FSMContext,
) -> None:
    """Очищает корзину."""

    async with SessionLocal() as session:
        cart_service = CartService(session)

        await cart_service.clear(callback.from_user.id)

    await state.update_data(
        promo_code=None,
        promo_discount=0,
        cart_message_id=None,
    )

    await callback.message.edit_text(text("cart-cleared"))
    await callback.answer()


@cart_router.callback_query(F.data == "cart_promo")
async def cart_promo_callback(
    callback: CallbackQuery,
    state: FSMContext,
    text: TextService,
) -> None:
    """Запрашивает промокод."""

    await state.set_state(CartStates.waiting_for_promo)

    prompt = await callback.message.answer(
        text("cart-enter-promo"),
        reply_markup=cart_promo_inline_kb,
    )

    await state.update_data(
        promo_prompt_message_id=prompt.message_id,
    )

    await callback.answer()


@cart_router.message(CartStates.waiting_for_promo)
async def process_cart_promo(
    message: Message,
    state: FSMContext,
    text: TextService,
) -> None:
    """Проверяет и применяет промокод."""

    await delete_promo_messages(message, state)

    if not message.text:
        prompt = await message.answer(
            text("cart-invalid-promo"),
            reply_markup=cart_promo_inline_kb,
        )

        await state.update_data(
            promo_prompt_message_id=prompt.message_id,
        )

        return

    code = message.text.strip().lower()

    async with SessionLocal() as session:
        promo_service = PromoCodeService(session)
        user_service = UserService(session)

        promo = await promo_service.get_by_code(code)
        user = await user_service.get_by_id(message.from_user.id)

    if promo is None:
        prompt = await message.answer(
            text("cart-promo-not-found"),
            reply_markup=cart_promo_inline_kb,
        )

        await state.update_data(
            promo_prompt_message_id=prompt.message_id,
        )

        return

    if user is None:
        await state.clear()
        return

    data = await state.get_data()

    if data.get("promo_code") == promo.code:
        await state.clear()
        await message.answer(text("cart-promo-already-applied"))

        return

    total_discount = min(user.discount + promo.discount, MAX_DISCOUNT)

    await state.update_data(
        promo_code=promo.code,
        promo_discount=promo.discount,
    )

    await state.set_state(None)

    data = await state.get_data()
    old_cart_message_id = data.get("cart_message_id")

    if old_cart_message_id:
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=old_cart_message_id,
            )
        except Exception:
            pass

    await message.answer(
        text(
            "cart-promo-applied",
            code=promo.code,
            discount=promo.discount,
            total_discount=total_discount,
        ),
    )

    promo_discount = data.get("promo_discount", 0)

    async with SessionLocal() as session:
        cart_service = CartService(session)
        user_service = UserService(session)

        items = await cart_service.get_user_items(message.from_user.id)
        user = await user_service.get_by_id(message.from_user.id)

        if items:
            products = await get_cart_products(session, items)
        else:
            products = {}

    if not items:
        await state.update_data(cart_message_id=None)
        await message.answer(text("cart-empty"))

        return

    user_discount = user.discount if user else 0

    discount = min(user_discount + promo_discount, MAX_DISCOUNT)

    cart_message = await message.answer_rich(
        build_cart(
            items,
            products,
            text,
            discount=discount,
        ),
        reply_markup=get_cart_inline_kb(items, products),
    )

    await state.update_data(cart_message_id=cart_message.message_id)


@cart_router.callback_query(F.data == "cart_promo_cancel")
async def cart_promo_cancel_callback(
    callback: CallbackQuery,
    state: FSMContext,
    text: TextService,
) -> None:
    """Отменяет ввод промокода."""

    await state.set_state(None)

    data = await state.get_data()
    promo_discount = data.get("promo_discount", 0)

    prompt_message_id = data.get("promo_prompt_message_id")

    if prompt_message_id:
        try:
            await callback.bot.delete_message(
                chat_id=callback.message.chat.id,
                message_id=prompt_message_id,
            )
        except Exception:
            pass

    async with SessionLocal() as session:
        cart_service = CartService(session)
        user_service = UserService(session)

        items = await cart_service.get_user_items(callback.from_user.id)
        user = await user_service.get_by_id(callback.from_user.id)

        if items:
            products = await get_cart_products(session, items)
        else:
            products = {}

    if not items:
        await callback.message.answer(text("cart-empty"))

        await state.update_data(
            promo_prompt_message_id=None,
            cart_message_id=None,
        )

        await callback.answer()

        return

    user_discount = user.discount if user else 0

    discount = min(user_discount + promo_discount, MAX_DISCOUNT)

    cart_message = await callback.message.answer_rich(
        build_cart(
            items,
            products,
            text,
            discount=discount,
        ),
        reply_markup=get_cart_inline_kb(items, products),
    )

    await state.update_data(
        promo_prompt_message_id=None,
        cart_message_id=cart_message.message_id,
    )

    await callback.answer()


@cart_router.callback_query(F.data == "checkout")
async def checkout_callback(
    callback: CallbackQuery,
    state: FSMContext,
    text: TextService,
) -> None:
    """Тестово оформляет и оплачивает заказ."""

    async with SessionLocal() as session:
        async with session.begin():
            user_service = UserService(session)
            cart_service = CartService(session)
            catalog_service = CatalogService(session)
            order_service = OrderService(session)

            user = await user_service.get_by_id_for_update(callback.from_user.id)

            if user is None:
                await callback.answer()
                return

            items = await cart_service.get_user_items(callback.from_user.id)

            if not items:
                await callback.answer(
                    text("checkout-empty-cart"),
                    show_alert=True,
                )
                return

            products = await get_cart_products(session, items)
            data = await state.get_data()
            promo_discount = data.get("promo_discount", 0)
            discount = min(user.discount + promo_discount, MAX_DISCOUNT)

            try:
                result = await order_service.create_order(
                    user=user,
                    items=items,
                    products=products,
                    discount=discount,
                )

            except ValueError as error:
                await callback.answer(str(error), show_alert=True)

                return

            total_discount = user.discount

    await state.clear()

    await callback.message.edit_text(
        text(
            "checkout-test-payment",
            order_id=result.order.order_number,
            total=result.total,
        ),
    )

    async with SessionLocal() as session:
        user_service = UserService(session)
        admins = await user_service.get_admins()

    admin_ids = {
        admin.id
        for admin in admins
    }

    admin_ids.add(OWNER_ID)

    for admin_id in admin_ids:
        try:
            await callback.bot.send_message(
                chat_id=admin_id,
                text=text(
                    "admin-new-order",
                    order_id=result.order.id,
                    order_number=result.order.order_number,
                    total=result.total,
                    user_id=callback.from_user.id,
                    username=(
                        f"@{callback.from_user.username}"
                        if callback.from_user.username
                        else "—"
                    ),
                    first_name=callback.from_user.first_name,
                ),
            )
        except Exception:
            pass

    if result.discount_increased:
        await callback.message.answer(
            text(
                "checkout-discount-bonus",
                discount=result.discount_bonus,
                total_discount=total_discount,
            ),
        )

    await callback.answer()


@cart_router.callback_query(F.data.startswith("cart_remove_"))
async def cart_remove_callback(
    callback: CallbackQuery,
    text: TextService,
    state: FSMContext,
) -> None:
    """Удаляет услугу из корзины."""

    product_id = int(callback.data.removeprefix("cart_remove_"))

    async with SessionLocal() as session:
        cart_service = CartService(session)

        await cart_service.remove_product(
            user_id=callback.from_user.id,
            product_id=product_id,
        )

    await refresh_cart(
        callback,
        text,
        state,
    )

    await callback.answer()