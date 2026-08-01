from aiogram import Router, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from database.session import SessionLocal
from keyboards.reply.start_menu import start_reply_kb 
from services.user_service import UserService
from services.text_service import TextService

start_router = Router()


@start_router.message(Command("start"))
async def start_command(message: types.Message, state: FSMContext, text: TextService):

    await state.clear()

    async with SessionLocal() as session:
        user_service = UserService(session)
        _, created = await user_service.get_or_create(message.from_user)

    name = message.from_user.first_name

    if created:
        answer = text("start-welcome", name=name)
    else:
        answer = text("start-return", name=name)

    await message.answer(answer, reply_markup=start_reply_kb)