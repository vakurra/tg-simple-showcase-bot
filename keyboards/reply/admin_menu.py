from constants import emoji
from keyboards.builders import get_reply_keyboard


admin_reply_kb = get_reply_keyboard(
    buttons={
        "Промокоды": (None, emoji.PROMOCODE),
        "История всех заказов": (None, emoji.ORDERS),
        "Админы": ("primary", emoji.ADMIN_BUTTON),
    },
    sizes=(1,),
)