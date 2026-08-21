from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InputRichMessage, Message
from sqlalchemy.ext.asyncio import AsyncSession

from config import (
    BOT_USERNAME,
    CHANNEL_ID,
    DISCOUNT_SUB,
    MAX_DISCOUNT,
)
from database.models.user import User
from database.session import SessionLocal
from keyboards.inline.profile import get_profile_inline_kb, sub_inline_kb
from services.bot.text import TextService
from services.db.user import UserService


profile_router = Router()


async def check_sub(user_id: int, bot: Bot) -> bool:
    """Проверяет, подписан ли пользователь на канал."""

    try:
        member = await bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)

        return member.status in {"member", "administrator", "creator"}

    except Exception:
        return False


async def try_subscription_discount(
    user: User,
    session: AsyncSession,
    bot: Bot,
) -> bool | None:
    """Проверяет подписку и начисляет скидку за неё.

    Returns:
        True — скидка только что начислена.
        False — скидка уже была получена ранее.
        None — пользователь не подписан.
    """

    if user.sub_bonus_received:
        return False

    is_member = await check_sub(user_id=user.id, bot=bot)

    if not is_member:
        return None

    user.discount = min(user.discount + DISCOUNT_SUB, MAX_DISCOUNT)
    user.sub_bonus_received = True
    await session.commit()

    return True


def build_profile(user: User, text: TextService) -> InputRichMessage:
    """Формирует Rich-сообщение профиля."""

    username = (
        f"@{user.username}" if user.username else text("profile-username-empty")
    )

    ref_link = f"https://t.me/{BOT_USERNAME}?start={user.id}"

    return InputRichMessage(
        blocks=[
            text.heading("profile-title", size=2),
            text.table(
                "profile-table",
                header=False,
                striped=True,
                name=user.first_name,
                username=username,
                discount=user.discount,
                created_at=user.created_at,
                ref_link=ref_link,
            ),
        ],
    )


@profile_router.message(Command("profile"))
@profile_router.message(F.text == "Профиль")
async def profile_command(message: Message, text: TextService, bot: Bot):
    """Показывает профиль пользователя."""

    discount_received = False

    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.get_by_id(message.from_user.id)

        if user is None:
            return

        discount_result = await try_subscription_discount(
            user=user,
            session=session,
            bot=bot,
        )

        discount_received = discount_result is True

    rich_message = build_profile(user, text)
    reply_markup = get_profile_inline_kb(user)

    await message.answer_rich(rich_message, reply_markup=reply_markup)

    if discount_received:
        await message.answer(
            text(
                "sub-discount-received",
                discount_sub=DISCOUNT_SUB,
                discount=user.discount,
            ),
        )


@profile_router.callback_query(F.data == "sub_discount")
async def sub_bonus_callback(callback: CallbackQuery, text: TextService):
    """Показывает инструкцию для получения скидки за подписку."""

    await callback.answer()

    await callback.message.edit_text(
        text("sub-discount-instruction"),
        reply_markup=sub_inline_kb,
    )


@profile_router.callback_query(F.data == "back_to_profile")
async def back_to_profile(callback: CallbackQuery, text: TextService):
    """Возвращает пользователя к профилю."""

    await callback.answer()

    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.get_by_id(callback.from_user.id)

        if user is None:
            return

        rich_message = build_profile(user, text)

    await callback.message.edit_text(
        rich_message=rich_message,
        reply_markup=get_profile_inline_kb(user),
    )


@profile_router.callback_query(F.data == "check_subscription")
async def check_subscription(callback: CallbackQuery, text: TextService, bot: Bot):
    """Проверяет подписку и начисляет скидку."""

    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.get_by_id(callback.from_user.id)

        if user is None:
            await callback.answer()
            return

        discount_result = await try_subscription_discount(
            user=user,
            session=session,
            bot=bot,
        )

        if discount_result is None:
            await callback.answer(
                text("sub-discount-not-received"),
                show_alert=True,
            )
            return

        discount_received = discount_result is True

    await callback.answer()
    rich_message = build_profile(user, text)

    await callback.message.edit_text(
        rich_message=rich_message,
        reply_markup=get_profile_inline_kb(user),
    )

    if discount_received:
        await callback.message.answer(
            text(
                "sub-discount-received",
                discount_sub=DISCOUNT_SUB,
                discount=user.discount,
            ),
        )