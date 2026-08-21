from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InputRichMessage, Message

from config import MAX_DISCOUNT
from database.models import PromoCode
from database.session import SessionLocal
from keyboards.inline.promocodes import (
    get_promocodes_inline_kb,
    get_promocode_inline_kb,
    get_delete_promocode_inline_kb,
)
from middlewares.admin import AdminMiddleware
from services.bot.text import TextService
from services.db.promo import PromoCodeService


promocodes_router = Router()
promocodes_router.message.middleware(AdminMiddleware())
promocodes_router.callback_query.middleware(AdminMiddleware())

class PromoCodeStates(StatesGroup):
    code = State()
    description = State()
    discount = State()


def build_promocodes(promocodes: list[PromoCode], text: TextService) -> InputRichMessage:
    """Формирует Rich Message со списком промокодов."""

    rows = [
        f"{promo.code} | "
        f"{promo.description} | "
        f"{promo.discount}%"
        for promo in promocodes
    ]

    return InputRichMessage(
        blocks=[
            text.heading("promocodes-title", size=2),
            text.table(
                "promocodes-table",
                header=True,
                rows="\n".join(rows),
            ),
        ],
    )


async def render_form(state: FSMContext, text: TextService) -> str:
    """Формирует текст формы добавления промокода."""

    data = await state.get_data()

    return text(
        "promo-create-form",
        code=data.get("code") or "—",
        description=data.get("description") or "—",
        discount=data.get("discount") or "—",
    )


async def update_form(message: Message, state: FSMContext, text: str) -> None:
    """Обновляет форму добавления промокода."""

    data = await state.get_data()

    await message.bot.edit_message_text(
        chat_id=message.chat.id,
        message_id=data["form_message_id"],
        text=text,
    )


async def send_prompt(message: Message, state: FSMContext, text: str) -> None:
    """Показывает текущий вопрос."""

    data = await state.get_data()

    if prompt_id := data.get("prompt_message_id"):
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=prompt_id,
            )
        except Exception:
            pass

    prompt = await message.answer(text)
    await state.update_data(prompt_message_id=prompt.message_id)


async def next_step(
    message: Message,
    state: FSMContext,
    next_state: State,
    form_text: str,
    prompt_text: str,
) -> None:
    """Переходит к следующему шагу."""

    await state.set_state(next_state)
    await message.delete()
    await update_form(message, state, form_text)

    await send_prompt(message, state, prompt_text)


@promocodes_router.message(F.text == "Промокоды")
async def promocodes_command(message: Message, text: TextService) -> None:
    """Показывает список промокодов."""

    async with SessionLocal() as session:
        promo_service = PromoCodeService(session)
        promocodes = await promo_service.get_all()

    rich_message = build_promocodes(promocodes, text)

    await message.answer_rich(
        rich_message,
        reply_markup=get_promocodes_inline_kb(promocodes),
    )


@promocodes_router.callback_query(F.data == "add_promo")
async def add_promo_callback(
    callback: CallbackQuery,
    state: FSMContext,
    text: TextService,
) -> None:
    """Начинает добавление промокода."""

    await callback.answer()
    await state.set_state(PromoCodeStates.code)

    form = await callback.message.edit_text(
        await render_form(state, text),
    )

    await state.update_data(form_message_id=form.message_id)

    await send_prompt(
        callback.message,
        state,
        text("promo-question-code"),
    )


@promocodes_router.message(PromoCodeStates.code)
async def process_promo_code(
    message: Message,
    state: FSMContext,
    text: TextService,
) -> None:
    """Обрабатывает текст промокода."""

    if not message.text or not message.text.strip():
        await message.delete()

        await send_prompt(
            message,
            state,
            text("promo-invalid-code"),
        )
        return

    await state.update_data(code=message.text.strip())

    await next_step(
        message,
        state,
        PromoCodeStates.description,
        await render_form(state, text),
        text("promo-question-description"),
    )


@promocodes_router.message(PromoCodeStates.description)
async def process_promo_description(
    message: Message,
    state: FSMContext,
    text: TextService,
) -> None:
    """Обрабатывает описание промокода."""

    if not message.text or not message.text.strip():
        await message.delete()

        await send_prompt(
            message,
            state,
            text("promo-invalid-description"),
        )
        return

    await state.update_data(description=message.text.strip())

    await next_step(
        message,
        state,
        PromoCodeStates.discount,
        await render_form(state, text),
        text("promo-question-discount", max_discount=MAX_DISCOUNT),
    )


@promocodes_router.message(PromoCodeStates.discount)
async def process_promo_discount(
    message: Message,
    state: FSMContext,
    text: TextService,
) -> None:
    """Обрабатывает размер скидки и создает промокод."""

    if not message.text:
        await message.delete()

        await send_prompt(
            message,
            state,
            text("promo-invalid-discount"),
        )
        return

    try:
        discount = int(message.text.strip())
    except ValueError:
        await message.delete()

        await send_prompt(
            message,
            state,
            text("promo-invalid-discount"),
        )
        return

    if not 1 <= discount <= MAX_DISCOUNT:
        await message.delete()

        await send_prompt(
            message,
            state,
            text("promo-invalid-discount-range", max_discount=MAX_DISCOUNT),
        )
        return

    await state.update_data(discount=discount)
    data = await state.get_data()
    await message.delete()

    async with SessionLocal() as session:
        promo_service = PromoCodeService(session)

        promo = await promo_service.create(
            code=data["code"],
            description=data["description"],
            discount=discount,
        )

        promocodes = await promo_service.get_all()

    if prompt_id := data.get("prompt_message_id"):
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=prompt_id,
            )
        except Exception:
            pass

    await state.clear()

    await message.bot.edit_message_text(
        chat_id=message.chat.id,
        message_id=data["form_message_id"],
        text=text("promo-created", code=promo.code),
    )

    await message.answer_rich(
        build_promocodes(promocodes, text),
        reply_markup=get_promocodes_inline_kb(promocodes),
    )


@promocodes_router.callback_query(F.data.regexp(r"^promo_\d+$"))
async def promo_callback(callback: CallbackQuery, text: TextService):
    """Показывает информацию о промокоде."""

    promo_id = int(callback.data.split("_")[-1])

    async with SessionLocal() as session:
        promo_service = PromoCodeService(session)
        promo = await promo_service.get_by_id(promo_id)

    if promo is None:
        await callback.answer(text("promo-not-found"), show_alert=True)
        return

    await callback.message.edit_text(
        text(
            "promo-info",
            code=promo.code,
            description=promo.description,
            discount=promo.discount,
        ),
        reply_markup=get_promocode_inline_kb(promo),
    )

    await callback.answer()


@promocodes_router.callback_query(F.data.regexp(r"^delete_promo_\d+$"))
async def delete_promo_callback(callback: CallbackQuery, text: TextService):
    """Показывает подтверждение удаления промокода."""

    promo_id = int(callback.data.split("_")[-1])

    async with SessionLocal() as session:
        promo_service = PromoCodeService(session)
        promo = await promo_service.get_by_id(promo_id)

    if promo is None:
        await callback.answer(text("promo-not-found"), show_alert=True)
        return

    await callback.message.edit_text(
        text("promo-delete-confirm", code=promo.code),
        reply_markup=get_delete_promocode_inline_kb(promo),
    )

    await callback.answer()


@promocodes_router.callback_query(F.data.regexp(r"^confirm_delete_promo_\d+$"))
async def confirm_delete_promo_callback(callback: CallbackQuery, text: TextService):
    """Удаляет промокод после подтверждения."""

    promo_id = int(callback.data.split("_")[-1])

    async with SessionLocal() as session:
        promo_service = PromoCodeService(session)

        promo = await promo_service.get_by_id(promo_id)

        if promo is None:
            await callback.answer(text("promo-not-found"), show_alert=True)
            return

        await promo_service.delete(promo)
        promocodes = await promo_service.get_all()

    rich_message = build_promocodes(promocodes, text)

    await callback.message.edit_text(
        rich_message=rich_message,
        reply_markup=get_promocodes_inline_kb(promocodes),
    )

    await callback.answer(text("promo-deleted"))


@promocodes_router.callback_query(F.data.regexp(r"^back_to_promo_\d+$"))
async def back_to_promo_callback(callback: CallbackQuery, text: TextService):
    """Возвращает к информации о промокоде."""

    promo_id = int(callback.data.split("_")[-1])

    async with SessionLocal() as session:
        promo_service = PromoCodeService(session)
        promo = await promo_service.get_by_id(promo_id)

    if promo is None:
        await callback.answer(text("promo-not-found"), show_alert=True)
        return

    await callback.message.edit_text(
        text(
            "promo-info",
            code=promo.code,
            description=promo.description,
            discount=promo.discount,
        ),
        reply_markup=get_promocode_inline_kb(promo),
    )

    await callback.answer()


@promocodes_router.callback_query(F.data == "back_to_promocodes")
async def back_to_promocodes_callback(callback: CallbackQuery, text: TextService):
    """Возвращает к списку промокодов."""

    async with SessionLocal() as session:
        promo_service = PromoCodeService(session)
        promocodes = await promo_service.get_all()

    rich_message = build_promocodes(promocodes, text)

    await callback.message.edit_text(
        rich_message=rich_message,
        reply_markup=get_promocodes_inline_kb(promocodes),
    )

    await callback.answer()