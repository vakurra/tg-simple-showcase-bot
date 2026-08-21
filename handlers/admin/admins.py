from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InputRichMessage, Message

from config import OWNER_ID
from database.models import User
from database.session import SessionLocal
from keyboards.inline.admins import (
    admin_add_cancel_kb,
    get_admin_inline_kb,
    get_delete_admin_inline_kb,
    get_admins_inline_kb,
)
from services.bot.text import TextService
from services.db.user import UserService
from middlewares.admin import AdminMiddleware

admins_router = Router()
admins_router.message.middleware(AdminMiddleware())
admins_router.callback_query.middleware(AdminMiddleware())

class AdminStates(StatesGroup):
    waiting_for_user_id = State()


def build_admins(admins: list[User], text: TextService) -> InputRichMessage:
    """Формирует список администраторов."""

    rows = [
        f"{admin.first_name} | "
        f"{'@' + admin.username if admin.username else 'Не указан'} | "
        f"{admin.id}"
        for admin in admins
    ]

    return InputRichMessage(
        blocks=[
            text.heading("admins-title", size=2),
            text.table(
                "admins-table",
                header=True,
                rows="\n".join(rows),
            ),
        ],
    )


@admins_router.message(F.text == "Админы")
async def admins_message(message: Message, text: TextService) -> None:
    """Открывает управление администраторами."""

    async with SessionLocal() as session:
        user_service = UserService(session)
        admins = await user_service.get_admins()

    await message.answer_rich(
        build_admins(admins, text),
        reply_markup=get_admins_inline_kb(admins),
    )


@admins_router.callback_query(F.data == "admin_manage")
async def admin_manage_callback(callback: CallbackQuery, text: TextService) -> None:
    """Показывает управление администраторами."""

    async with SessionLocal() as session:
        user_service = UserService(session)
        admins = await user_service.get_admins()

    await callback.message.edit_text(
        rich_message=build_admins(admins, text),
        reply_markup=get_admins_inline_kb(admins),
    )

    await callback.answer()


@admins_router.callback_query(F.data == "admin_add")
async def admin_add_callback(callback: CallbackQuery, state: FSMContext, text: TextService) -> None:
    """Запрашивает Telegram ID нового администратора."""

    await state.set_state(AdminStates.waiting_for_user_id)

    prompt = await callback.message.answer(
        text("admin-enter-user-id"),
        reply_markup=admin_add_cancel_kb,
    )

    await state.update_data(
        admin_prompt_message_id=prompt.message_id,
        admin_message_id=callback.message.message_id,
    )

    await callback.answer()


@admins_router.message(AdminStates.waiting_for_user_id)
async def admin_add_user(message: Message, state: FSMContext, text: TextService) -> None:
    """Назначает пользователя администратором."""

    data = await state.get_data()
    prompt_message_id = data.get("admin_prompt_message_id")
    admin_message_id = data.get("admin_message_id")

    # Удаляем предыдущий вопрос бота.
    if prompt_message_id:
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=prompt_message_id,
            )
        except Exception:
            pass

    # Удаляем сообщение пользователя.
    try:
        await message.delete()
    except Exception:
        pass

    if not message.text:
        prompt = await message.answer(
            text("admin-invalid-user-id"),
            reply_markup=admin_add_cancel_kb,
        )

        await state.update_data(admin_prompt_message_id=prompt.message_id)
        return

    try:
        user_id = int(message.text.strip())
    except ValueError:
        prompt = await message.answer(
            text("admin-invalid-user-id"),
            reply_markup=admin_add_cancel_kb,
        )

        await state.update_data(admin_prompt_message_id=prompt.message_id)
        return

    if user_id == OWNER_ID:
        await state.clear()
        await message.answer(text("admin-owner-already"))
        return

    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.add_admin(user_id)

        if user is None:
            prompt = await message.answer(
                text("admin-user-not-found"),
                reply_markup=admin_add_cancel_kb,
            )

            await state.update_data(admin_prompt_message_id=prompt.message_id)
            return

        # Получаем актуальный список администраторов.
        admins = await user_service.get_admins()

    # Удаляем старое сообщение со списком администраторов.
    if admin_message_id:
        try:
            await message.bot.delete_message(
                chat_id=message.chat.id,
                message_id=admin_message_id,
            )
        except Exception:
            pass

    await state.clear()

    # Сообщение об успешном добавлении.
    await message.answer(text("admin-added", first_name=user.first_name))

    # Показываем обновленный список администраторов.
    await message.answer_rich(
        build_admins(admins, text),
        reply_markup=get_admins_inline_kb(admins),
    )


@admins_router.callback_query(F.data == "admin_add_cancel")
async def admin_add_cancel_callback(
    callback: CallbackQuery,
    state: FSMContext,
    text: TextService,
) -> None:
    """Отменяет добавление администратора."""

    data = await state.get_data()
    prompt_message_id = data.get("admin_prompt_message_id")

    if prompt_message_id:
        try:
            await callback.bot.delete_message(
                chat_id=callback.message.chat.id,
                message_id=prompt_message_id,
            )
        except Exception:
            pass

    await state.clear()

    async with SessionLocal() as session:
        user_service = UserService(session)
        admins = await user_service.get_admins()

    await callback.message.answer_rich(
        build_admins(admins, text),
        reply_markup=get_admins_inline_kb(admins),
    )

    await callback.answer()


@admins_router.callback_query(F.data.regexp(r"^admin_\d+$"))
async def admin_callback(callback: CallbackQuery, text: TextService) -> None:
    """Показывает информацию об администраторе."""

    user_id = int(callback.data.removeprefix("admin_"))

    async with SessionLocal() as session:
        user_service = UserService(session)
        admin = await user_service.get_by_id(user_id)

    if admin is None:
        await callback.answer(text("admin-user-not-found"))
        return

    await callback.message.edit_text(
        text(
            "admin-info",
            first_name=admin.first_name,
            username=(
                f"@{admin.username}"
                if admin.username
                else "Не указан"
            ),
            user_id=admin.id,
        ),
        reply_markup=get_admin_inline_kb(admin),
    )

    await callback.answer()


@admins_router.callback_query(F.data.regexp(r"^delete_admin_\d+$"))
async def delete_admin_callback(callback: CallbackQuery, text: TextService) -> None:
    """Показывает подтверждение удаления администратора."""

    user_id = int(callback.data.removeprefix("delete_admin_"))

    if user_id == OWNER_ID:
        await callback.answer(text("admin-owner-cannot-remove"))
        return

    async with SessionLocal() as session:
        user_service = UserService(session)
        admin = await user_service.get_by_id(user_id)

    if admin is None:
        await callback.answer(text("admin-user-not-found"))
        return

    await callback.message.edit_text(
        text(
            "admin-remove-confirm",
            first_name=admin.first_name,
            user_id=admin.id,
        ),
        reply_markup=get_delete_admin_inline_kb(admin),
    )

    await callback.answer()


@admins_router.callback_query(F.data.regexp(r"^confirm_delete_admin_\d+$"))
async def confirm_delete_admin_callback(callback: CallbackQuery, text: TextService) -> None:
    """Удаляет администратора после подтверждения."""

    user_id = int(callback.data.removeprefix("confirm_delete_admin_"))

    if user_id == OWNER_ID:
        await callback.answer(text("admin-owner-cannot-remove"))
        return

    async with SessionLocal() as session:
        user_service = UserService(session)
        admin = await user_service.remove_admin(user_id=user_id, owner_id=OWNER_ID)

        if admin is None:
            await callback.answer(text("admin-user-not-found"))
            return

        admins = await user_service.get_admins()

    await callback.message.edit_text(
        rich_message=build_admins(admins, text),
        reply_markup=get_admins_inline_kb(admins),
    )

    await callback.answer(
        text("admin-removed", first_name=admin.first_name),
    )