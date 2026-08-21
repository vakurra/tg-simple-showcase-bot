from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

from keyboards.reply.start_menu import start_reply_kb
from services.bot.text import TextService


faq_router = Router()


@faq_router.message(Command("faq"))
@faq_router.message(F.text == "FAQ")
async def faq_handler(message: Message, text: TextService) -> None:
    """Показывает инструкцию по использованию бота."""

    rich_message = InputRichMessage(
        blocks=[
            text.heading(
                "faq-title",
                size=1,
            ),
            text.heading(
                "start-catalog-title",
                size=4,
            ),
            text.paragraph(
                "start-catalog-desc",
            ),
            text.heading(
                "start-cart-title",
                size=4,
            ),
            text.paragraph(
                "start-cart-desc",
            ),
            text.heading(
                "start-profile-title",
                size=4,
            ),
            text.paragraph(
                "start-profile-desc",
            ),
            text.heading(
                "start-bonus-title",
                size=4,
            ),
            text.paragraph(
                "start-bonus-desc",
            ),
            text.heading(
                "start-support-title",
                size=4,
            ),
            text.paragraph(
                "start-support-desc",
            ),
        ],
    )

    await message.answer_rich(rich_message, reply_markup=start_reply_kb)