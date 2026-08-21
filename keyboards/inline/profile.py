from database.models.user import User
from keyboards.builders import get_inline_keyboard
from constants import emoji
from config import CHANNEL_LINK


def get_profile_inline_kb(user: User):
    """Создает inline-клавиатуру профиля."""

    buttons = {
        "История заказов": (
            "order_history",
            "primary",
            emoji.ORDERS,
        ),
    }

    if not user.sub_bonus_received:
        buttons["Скидка за подписку"] = (
            "sub_discount",
            "success",
            emoji.BONUS,
        )

    return get_inline_keyboard(buttons=buttons, sizes=(1,))


# Клавиатура для проверки подписки.

sub_inline_kb = get_inline_keyboard(
    buttons={
        "Подписаться на канал": (
            CHANNEL_LINK,
            "primary",
            emoji.SUBSCRIBE,
        ),
        "Я подписался": (
            "check_subscription",
            None,
            emoji.SUCCESS,
        ),
        "Назад в профиль": (
            "back_to_profile",
            "danger",
            emoji.BACK,
        ),
    },
    sizes=(1,),
)