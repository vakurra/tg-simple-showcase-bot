from keyboards.builders import get_reply_keyboard
from constants import emoji


start_reply_kb = get_reply_keyboard(
    buttons={
        "Магазин": ("success", emoji.SHOP),
        "Корзина": (None, None),
        "Профиль": (None, None),
        "Ежедневный бонус": (None, None),
        "Морская сводка": (None, None),
        "Ссылка на Kwork": ("primary", emoji.LINK),
    },
    placeholder="Выбери кнопку",
    sizes=(1, 2, 2, 1),
)
