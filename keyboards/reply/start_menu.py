from keyboards.builders import get_reply_keyboard
from constants import emoji


start_reply_kb = get_reply_keyboard(
    buttons={
        "Магазин": ("success", emoji.SHOP),
        "Корзина": (None, emoji.CART),
        "Профиль": (None, emoji.PROFILE),
        "Скидки": ("primary", emoji.BONUS),
        "FAQ": (None, emoji.FAQ),
        "Поддержка": ("primary", emoji.SUPPORT),
    },
    placeholder="Выбери кнопку",
    sizes=(1, 2, 3),
)
