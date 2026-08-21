from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import InputRichMessage, Message

from config import (
    BOT_USERNAME,
    DISCOUNT_FIRST_ORDER,
    DISCOUNT_ORDER,
    DISCOUNT_REFERRAL,
    DISCOUNT_SUB,
    MAX_DISCOUNT,
)
from services.bot.text import TextService


bonus_router = Router()

@bonus_router.message(Command("bonus"))
@bonus_router.message(F.text == "Скидки")
async def bonus_system_handler(message: Message, text: TextService):
    """Показывает правила бонусной системы."""

    ref_link = f"https://t.me/{BOT_USERNAME}?start={message.from_user.id}"

    rich_message = InputRichMessage(
        blocks=[
            text.heading(
                "discount-system-title",
                size=2,
            ),
            text.table(
                "discount-system-table",
                header=True,
                discount_sub=DISCOUNT_SUB,
                discount_first_order=DISCOUNT_FIRST_ORDER,
                discount_order=DISCOUNT_ORDER,
                discount_referral=DISCOUNT_REFERRAL,
            ),
            text.paragraph(
                "discount-system-desc",
                max_discount=MAX_DISCOUNT,
            ),
            text.heading(
                "discount-sub-title",
                size=4,
            ),
            text.paragraph(
                "discount-sub-desc",
                discount_sub=DISCOUNT_SUB,
            ),
            text.heading(
                "discount-order-title",
                size=4,
            ),
            text.paragraph(
                "discount-order-desc",
                discount_first_order=DISCOUNT_FIRST_ORDER,
                discount_order=DISCOUNT_ORDER,
            ),
            text.heading(
                "discount-referral-title",
                size=4,
            ),
            text.paragraph(
                "discount-referral-desc",
                discount_referral=DISCOUNT_REFERRAL,
            ),
            text.heading(
                "ref-link-title",
                size=4,
            ),
            text.paragraph(
                "ref-link-desc",
                ref_link=ref_link,
            ),
        ],
    )

    await message.answer_rich(rich_message)