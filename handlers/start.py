from aiogram import Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import InputRichMessage, Message

from database.session import SessionLocal
from keyboards.reply.start_menu import start_reply_kb
from services.bot.text import TextService
from services.db.user import UserService


start_router = Router()


@start_router.message(Command("start"))
async def start_command(
    message: Message,
    state: FSMContext,
    text: TextService,
    command: CommandObject,
):
    """Обрабатывает команду /start."""

    await state.clear()

    async with SessionLocal() as session:
        user_service = UserService(session)

        referred_by_id = None

        if command.args:
            try:
                referrer_id = int(command.args)
            except ValueError:
                referrer_id = None

            if (
                referrer_id is not None
                and referrer_id != message.from_user.id
            ):
                referrer = await user_service.get_by_id(
                    referrer_id,
                )

                if referrer is not None:
                    referred_by_id = referrer.id

        _, created = await user_service.get_or_create(
            tg_user=message.from_user,
            referred_by_id=referred_by_id,
        )

    name = message.from_user.first_name

    if created:
        title = text.heading(
            "start-welcome",
            size=1,
            name=name,
        )
    else:
        title = text.heading(
            "start-return",
            size=1,
            name=name,
        )

    rich_message = InputRichMessage(
        blocks=[
            title,
            text.paragraph("start-desc"),
            text.heading(
                "start-faq-title",
                size=3,
            ),
            text.heading(
                "start-catalog-title",
                size=4,
            ),
            text.paragraph("start-catalog-desc"),
            text.heading(
                "start-cart-title",
                size=4,
            ),
            text.paragraph("start-cart-desc"),
            text.heading(
                "start-profile-title",
                size=4,
            ),
            text.paragraph("start-profile-desc"),
            text.heading(
                "start-bonus-title",
                size=4,
            ),
            text.paragraph("start-bonus-desc"),
            text.heading(
                "start-faq-block-title",
                size=4,
            ),
            text.paragraph(
                "start-faq-block-desc",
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

    await message.answer_rich(
        rich_message,
        reply_markup=start_reply_kb,
    )