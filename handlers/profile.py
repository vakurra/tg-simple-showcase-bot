from datetime import datetime

from aiogram import F, Router, types
from aiogram.filters import Command
from aiogram.types import InputRichMessage

from database.session import SessionLocal
from keyboards.inline.profile_kb import profile_inline_kb
from services.user_service import UserService


profile_router = Router()


@profile_router.message(Command("profile"))
@profile_router.message(F.text == "Профиль")
async def profile_command(message: types.Message):
    """Показывает профиль пользователя."""

    async with SessionLocal() as session:
        user_service = UserService(session)
        user = await user_service.get_by_id(message.from_user.id)

    username = f"@{user.username}" if user.username else "Не указан"
    created_at = user.created_at.strftime("%d.%m.%Y")
    bonus_available = user.last_bonus_at is None or user.last_bonus_at.date() != datetime.now().date()

    bonus_status = (
        "Шхуна готова выйти в море ⛵"
        if bonus_available
        else "Сегодняшняя добыча уже получена!"
    )

    markdown = f"""
## 🏴‍☠️ Профиль капитана

| Характеристика | Значение |
|---|---|
| Имя | {user.first_name} |
| Username | {username} |
| Дублоны | {user.balance} 🪙 |
| Впервые замечен | {created_at} |

---

**⛵ Добыча**

{bonus_status}
"""

    rich_message = InputRichMessage(markdown=markdown)

    await message.answer_rich(rich_message, reply_markup=profile_inline_kb)