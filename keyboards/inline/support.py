from config import SUPPORT_URL
from keyboards.builders import get_inline_keyboard
from constants import emoji


support_inline_kb = get_inline_keyboard(
    buttons={
        "Написать в поддержку": (SUPPORT_URL, "primary", emoji.FOLLOW),
    },
    sizes=(1,),
)