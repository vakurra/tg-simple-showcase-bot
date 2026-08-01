from keyboards.builders import get_inline_keyboard
from constants import emoji

reset_bonus_inline_kb = get_inline_keyboard(
    buttons={
        "☠️ Я на нуле": ("reset_bonus", "danger", None),
    },
    sizes=(1,),
)