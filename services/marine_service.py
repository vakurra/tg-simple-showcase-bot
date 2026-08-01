from dataclasses import dataclass

import aiohttp


@dataclass
class MarineForecast:
    """Данные о текущем состоянии моря."""

    wave_height: float
    wave_direction: int
    wave_period: float

MARINE_LOCATIONS = {
    "caribbean": {
        "name": "Карибское море",
        "latitude": 15.0,
        "longitude": -75.0,
    },
    "atlantic": {
        "name": "Северная Атлантика",
        "latitude": 45.0,
        "longitude": -35.0,
    },
    "norwegian": {
        "name": "Норвежское море",
        "latitude": 67.0,
        "longitude": 5.0,
    },
}

class MarineServiceError(Exception):
    """Ошибка получения данных о состоянии моря."""


class MarineService:
    """Сервис для получения данных о состоянии моря."""

    API_URL = "https://marine-api.open-meteo.com/v1/marine"
    TIMEOUT = aiohttp.ClientTimeout(total=5)

    async def get_forecast(self, latitude: float, longitude: float) -> MarineForecast:
        """Получает актуальные морские данные по координатам."""

        params = {
            "latitude": latitude,
            "longitude": longitude,
            "current": "wave_height,wave_direction,wave_period",
        }

        try:
            async with aiohttp.ClientSession(timeout=self.TIMEOUT) as session:
                async with session.get(self.API_URL, params=params) as response:
                    response.raise_for_status()
                    data = await response.json()

        except (aiohttp.ClientError, TimeoutError) as error:
            raise MarineServiceError("Не удалось получить данные Marine API") from error

        try:
            current = data["current"]

            return MarineForecast(
                wave_height=float(current["wave_height"]),
                wave_direction=int(current["wave_direction"]),
                wave_period=float(current["wave_period"]),
            )

        except (KeyError, TypeError, ValueError) as error:
            raise MarineServiceError("Marine API вернул некорректные данные") from error