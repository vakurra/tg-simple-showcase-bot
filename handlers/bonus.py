from datetime import datetime
from random import randint

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from config import BROKE_BALANCE_LIMIT
from database.models import User
from database.session import SessionLocal
from keyboards.inline.reset_bonus_kb import reset_bonus_inline_kb
from services.text_service import TextService
from services.user_service import UserService


bonus_router = Router()


async def get_daily_bonus(
    user_service: UserService,
    user: User,
    text: TextService,
) -> tuple[int | None, str]:
    """Проверяет доступность ежедневного бонуса и начисляет его пользователю."""

    bonus_available = (
        user.last_bonus_at is None
        or user.last_bonus_at.date() != datetime.now().date()
    )

    if not bonus_available:
        return None, text("bonus-already")

    bonus_value = randint(400, 1000)
    await user_service.add_bonus(user, bonus_value)

    return bonus_value, text("bonus-success", bonus_value=bonus_value, balance=user.balance)


@bonus_router.message(Command("bonus"))
@bonus_router.message(F.text == "Ежедневный бонус")
async def daily_bonus_command(message: Message, text: TextService) -> None:
    """Обрабатывает получение ежедневного бонуса из сообщения."""

    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.get_by_id(message.from_user.id)
        bonus_value, response_text = await get_daily_bonus(user_service, user, text)

    reply_markup = reset_bonus_inline_kb if bonus_value is None else None

    await message.answer(response_text, reply_markup=reply_markup)


@bonus_router.callback_query(F.data == "daily_bonus")
async def daily_bonus_callback(callback: CallbackQuery, text: TextService) -> None:
    """Обрабатывает получение ежедневного бонуса из inline-кнопки."""

    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.get_by_id(callback.from_user.id)
        bonus_value, response_text = await get_daily_bonus(user_service, user, text)

    reply_markup = reset_bonus_inline_kb if bonus_value is None else None

    await callback.message.answer(response_text, reply_markup=reply_markup)
    await callback.answer()


@bonus_router.callback_query(F.data == "reset_bonus")
async def reset_bonus_callback(callback: CallbackQuery, text: TextService) -> None:
    """Проверяет баланс и сбрасывает дату получения ежедневного бонуса."""

    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.get_by_id(callback.from_user.id)

        if user.balance >= BROKE_BALANCE_LIMIT:
            await callback.answer(text("bonus-reset-denied", balance=user.balance), show_alert=True)
            return

        await user_service.reset_bonus(user)

    await callback.message.edit_text(text("bonus-reset-success"))
    await callback.answer()