from keyboards.builders import get_inline_keyboard
from constants import emoji


profile_inline_kb = get_inline_keyboard(
    buttons={
        "Ежедневный бонус": ("daily_bonus", None, emoji.BONUS),
        "История заказов": ("order_history", "primary", emoji.ORDERS),
    },
    sizes=(1,),
)