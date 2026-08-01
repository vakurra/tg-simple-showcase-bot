from keyboards.builders import get_inline_keyboard
from constants import emoji


marine_inline_kb = get_inline_keyboard(
    buttons={
        "Карибское море": ("marine_caribbean", "primary", None),
        "Северная Атлантика": ("marine_atlantic", "primary", None),
        "Норвежское море": ("marine_norwegian", "primary", None),
    },
    sizes=(1,),
)