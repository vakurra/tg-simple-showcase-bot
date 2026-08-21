from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    ChosenInlineResult,
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    InputRichMessage,
    Message,
)

from database.session import SessionLocal
from keyboards.inline.catalog import (
    get_catalog_inline_kb,
    get_product_inline_kb,
)
from services.bot.text import TextService
from services.db.cart import CartService
from services.db.catalog import CatalogService


catalog_router = Router()


@catalog_router.message(Command("shop"))
@catalog_router.message(F.text == "Магазин")
async def catalog_command(message: Message, text: TextService) -> None:
    """Показывает кнопку запуска поиска."""

    await message.answer_rich(
        InputRichMessage(
            blocks=[
                text.heading("catalog-title", size=3),
                text.paragraph("catalog-desc"),
            ],
        ),
        reply_markup=get_catalog_inline_kb(),
    )


@catalog_router.inline_query()
async def catalog_inline_query(inline_query: InlineQuery) -> None:
    """Ищет кворки в каталоге."""

    query = inline_query.query.strip().lower()

    async with SessionLocal() as session:
        catalog = CatalogService(session)
        products = await catalog.get_products()

    results = []

    for product in products:
        searchable_text = (
            f"{product.name} "
            f"{product.description}"
        ).lower()

        if query and query not in searchable_text:
            continue

        results.append(
            InlineQueryResultArticle(
                id=str(product.id),
                title=product.name,
                description=(
                    f"{product.description} • "
                    f"{product.price} руб. • "
                    f"{product.duration}"
                ),
                thumbnail_url=product.image,
                input_message_content=InputTextMessageContent(
                    message_text=(
                        f"{product.name}\n"
                        f"{product.description}\n"
                        f"Цена: {product.price} руб.\n"
                        f"Срок: {product.duration}"
                    ),
                ),
            )
        )

    await inline_query.answer(
        results=results,
        cache_time=100,
        is_personal=True,
    )


@catalog_router.chosen_inline_result()
async def chosen_inline_result_handler(
    chosen: ChosenInlineResult,
    bot: Bot,
) -> None:
    """Отправляет карточку после выбора кворка."""

    product_id = int(chosen.result_id)

    async with SessionLocal() as session:
        catalog = CatalogService(session)
        product = await catalog.get_product_by_id(product_id)

    if product is None:
        return

    text = TextService()

    caption = text(
        "catalog-product",
        name=product.name,
        description=product.description,
        price=product.price,
        duration=product.duration,
    )

    if product.image:
        await bot.send_photo(
            chat_id=chosen.from_user.id,
            photo=product.image,
            caption=caption,
            reply_markup=get_product_inline_kb(
                product.id,
                in_cart=False,
            ),
        )
        return

    await bot.send_message(
        chat_id=chosen.from_user.id,
        text=caption,
        reply_markup=get_product_inline_kb(
            product.id,
            in_cart=False,
        ),
    )


@catalog_router.callback_query(F.data.startswith("add_to_cart_"))
async def add_to_cart_callback(callback: CallbackQuery, text: TextService) -> None:
    """Добавляет кворк в корзину."""

    product_id = int(callback.data.removeprefix("add_to_cart_"))

    async with SessionLocal() as session:
        catalog = CatalogService(session)
        cart_service = CartService(session)

        product = await catalog.get_product_by_id(product_id)

        if product is None:
            await callback.answer(
                text("catalog-product-not-found"),
                show_alert=True,
            )
            return

        item = await cart_service.get_item(
            user_id=callback.from_user.id,
            product_id=product_id,
        )

        if item is not None:
            await callback.answer(
                text("catalog-already-in-cart"),
                show_alert=True,
            )
            return

        await cart_service.add_product(
            user_id=callback.from_user.id,
            product_id=product_id,
        )

    await callback.message.edit_reply_markup(
        reply_markup=get_product_inline_kb(
            product.id,
            in_cart=True,
        ),
    )

    await callback.answer(
        text("catalog-add-success", product=product.name),
    )


@catalog_router.callback_query(F.data.startswith("remove_from_cart_"))
async def remove_from_cart_callback(callback: CallbackQuery, text: TextService) -> None:
    """Удаляет кворк из корзины."""

    product_id = int(callback.data.removeprefix("remove_from_cart_"))

    async with SessionLocal() as session:
        cart_service = CartService(session)

        await cart_service.remove_product(
            user_id=callback.from_user.id,
            product_id=product_id,
        )

    await callback.message.edit_reply_markup(
        reply_markup=get_product_inline_kb(product_id, in_cart=False),
    )

    await callback.answer(text("catalog-remove-success"))