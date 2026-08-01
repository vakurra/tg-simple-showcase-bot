from pathlib import Path

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import FSInputFile, Message

from keyboards.inline.to_site_kb import to_site_inline_kb
from services.text_service import TextService


kwork_router = Router()

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
KWORK_IMAGE = FSInputFile(ASSETS_DIR / "simple.png")


@kwork_router.message(Command("kwork"))
@kwork_router.message(F.text == "Ссылка на Kwork")
async def kwork_command(message: Message, text: TextService) -> None:
    
    name = message.from_user.first_name

    await message.answer_photo(
        photo=KWORK_IMAGE,
        caption=text("kwork-desc", name=name),
        reply_markup=to_site_inline_kb,
    )