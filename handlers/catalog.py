from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, FSInputFile, Message

from database.session import SessionLocal
from keyboards.inline.catalog_kbs import (
    get_categories_inline_kb,
    get_product_inline_kb,
    get_products_inline_kb,
)
from services.cart_service import CartService
from services.catalog_service import CatalogService
from services.text_service import TextService


catalog_router = Router()


class ProductQuantityState(StatesGroup):
    """Состояния выбора количества товара."""

    waiting_for_quantity = State()


@catalog_router.message(Command("shop"))
@catalog_router.message(F.text == "Магазин")
async def catalog_command(message: Message, text: TextService) -> None:
    """Показывает категории товаров."""

    async with SessionLocal() as session:
        catalog_service = CatalogService(session)
        categories = await catalog_service.get_categories()

    await message.answer(
        text("catalog-title"),
        reply_markup=get_categories_inline_kb(categories),
    )


@catalog_router.callback_query(F.data == "catalog")
async def catalog_callback(callback: CallbackQuery, text: TextService, state: FSMContext) -> None:
    """Возвращает пользователя к списку категорий."""
    
    await state.clear()

    async with SessionLocal() as session:
        catalog_service = CatalogService(session)
        categories = await catalog_service.get_categories()

    await callback.message.answer(
        text("catalog-title"),
        reply_markup=get_categories_inline_kb(categories),
    )

    await callback.answer()


@catalog_router.callback_query(F.data.startswith("category_"))
async def category_callback(callback: CallbackQuery, text: TextService, state: FSMContext) -> None:
    """Показывает товары выбранной категории."""

    await state.clear()
    category_id = int(callback.data.removeprefix("category_"))

    async with SessionLocal() as session:
        catalog_service = CatalogService(session)
        category = await catalog_service.get_category_by_id(category_id)
        products = await catalog_service.get_products_by_category(category_id)

    await callback.message.answer_photo(
        photo=FSInputFile(category.image_path),
        caption=text(
            "catalog-category",
            category=category.name,
        ),
        reply_markup=get_products_inline_kb(products),
    )

    await callback.answer()


@catalog_router.callback_query(F.data.startswith("product_"))
async def product_callback(callback: CallbackQuery, text: TextService) -> None:
    """Показывает карточку выбранного товара."""

    product_id = int(callback.data.removeprefix("product_"))

    async with SessionLocal() as session:
        catalog_service = CatalogService(session)
        product = await catalog_service.get_product_by_id(product_id)

    await callback.message.answer_photo(
        photo=FSInputFile(product.image_path),
        caption=text(
            "catalog-product",
            name=product.name,
            description=product.description,
            price=product.price,
            stock=product.stock,
        ),
        reply_markup=get_product_inline_kb(product),
    )

    await callback.answer()


@catalog_router.callback_query(F.data.startswith("add_to_cart_"))
async def add_to_cart_callback(callback: CallbackQuery, text: TextService) -> None:
    """Добавляет одну единицу выбранного товара в корзину пользователя."""

    product_id = int(callback.data.removeprefix("add_to_cart_"))

    async with SessionLocal() as session:
        catalog_service = CatalogService(session)
        cart_service = CartService(session)

        product = await catalog_service.get_product_by_id(product_id)
        cart_item = await cart_service.add_product(
            callback.from_user.id,
            product,
        )

    if cart_item is None:
        await callback.answer(
            text("catalog-out-of-stock"),
            show_alert=True,
        )
        return

    await callback.answer(
        text(
            "catalog-add-success",
            product=product.name,
            quantity=cart_item.quantity,
        )
    )


@catalog_router.callback_query(F.data.startswith("set_quantity_"))
async def set_quantity_callback(
    callback: CallbackQuery,
    state: FSMContext,
    text: TextService,
) -> None:
    """Запрашивает количество выбранного товара."""

    product_id = int(callback.data.removeprefix("set_quantity_"))

    await state.set_state(ProductQuantityState.waiting_for_quantity)
    await state.update_data(product_id=product_id)
    await callback.message.answer(text("catalog-enter-quantity"))
    await callback.answer()


@catalog_router.message(ProductQuantityState.waiting_for_quantity)
async def quantity_input(
    message: Message,
    state: FSMContext,
    text: TextService,
) -> None:
    """Проверяет введенное количество и добавляет товар в корзину."""

    if not message.text or not message.text.isdigit():
        await message.answer(text("catalog-invalid-quantity"))
        return

    quantity = int(message.text)

    if quantity < 1:
        await message.answer(text("catalog-min-quantity"))
        return

    data = await state.get_data()
    product_id = data["product_id"]

    async with SessionLocal() as session:
        catalog_service = CatalogService(session)
        cart_service = CartService(session)

        product = await catalog_service.get_product_by_id(product_id)

        current_item = await cart_service.get_item(
            message.from_user.id,
            product_id,
        )
        current_quantity = current_item.quantity if current_item else 0
        available_quantity = product.stock - current_quantity

        if quantity > available_quantity:
            await message.answer(
                text(
                    "catalog-available-quantity",
                    quantity=available_quantity,
                )
            )
            return

        cart_item = await cart_service.add_product(
            message.from_user.id,
            product,
            quantity=quantity,
        )

    if cart_item is None:
        await message.answer(
            text("catalog-stock-limit", stock=product.stock)
        )
        return

    await state.clear()

    await message.answer(
        text(
            "catalog-added",
            product=product.name,
            quantity=quantity,
            total=cart_item.quantity,
        )
    )