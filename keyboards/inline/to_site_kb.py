from keyboards.builders import get_inline_keyboard
from constants import emoji


to_site_inline_kb = get_inline_keyboard(
    buttons={
        "Перейти на сайт": (
            "https://kwork.ru/script-programming/40622350/telegram-bot-prostoy",
            "primary",
            emoji.FOLLOW,
        ),
    },
)
