from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

from keyboards.inline.support import support_inline_kb
from services.bot.text import TextService


support_router = Router()


@support_router.message(Command("support"))
@support_router.message(F.text == "Поддержка")
async def support_handler(message: Message, text: TextService) -> None:
    """Показывает информацию о поддержке."""

    rich_message = InputRichMessage(
        blocks=[
            text.heading("support-title", size=2),
            text.paragraph("support-desc"),
        ],
    )

    await message.answer_rich(rich_message, reply_markup=support_inline_kb)