from aiogram import F, Router
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command

from keyboards.inline.marine_kb import marine_inline_kb
from services.text_service import TextService
from services.marine_service import MARINE_LOCATIONS, MarineService, MarineServiceError


marine_router = Router()


@marine_router.message(Command("marine"))
@marine_router.message(F.text == "Морская сводка")
async def marine_command(message: Message, text: TextService):
    """Показывает выбор акватории для морской сводки."""

    await message.answer(text("marine-summary"), reply_markup=marine_inline_kb)


@marine_router.callback_query(F.data.startswith("marine_"))
async def marine_callback(callback: CallbackQuery, text: TextService):
    """Получает и показывает морскую сводку выбранной акватории."""

    location_key = callback.data.split("_")[-1]
    location = MARINE_LOCATIONS.get(location_key)

    if location is None:
        await callback.answer(text("marine-unknown-location"), show_alert=True)
        return

    marine_service = MarineService()

    try:
        forecast = await marine_service.get_forecast(location["latitude"], location["longitude"])
    except MarineServiceError:
        await callback.answer(text("marine-error"), show_alert=True)
        return

    if forecast.wave_height < 1.25:
        verdict = text("marine-verdict-calm")
    elif forecast.wave_height < 2.5:
        verdict = text("marine-verdict-moderate")
    else:
        verdict = text("marine-verdict-danger")

    response_text = text(
        "marine-report",
        location=location["name"],
        wave_height=forecast.wave_height,
        wave_direction=forecast.wave_direction,
        wave_period=forecast.wave_period,
        verdict=verdict,
    )

    await callback.message.answer(response_text)
    await callback.answer()