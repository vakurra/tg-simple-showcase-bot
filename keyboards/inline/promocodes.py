from database.models import PromoCode
from keyboards.builders import get_inline_keyboard
from constants import emoji


def get_promocodes_inline_kb(
    promocodes: list[PromoCode],
):
    """Создает inline-клавиатуру со списком промокодов."""

    buttons = {
        "Назад": ("back_to_admin", "danger", emoji.BACK),
        "Добавить": ("add_promo", "success", emoji.ADD),
    }
    buttons.update(
        {
            f"{promo.code}": (f"promo_{promo.id}", None, None)
            for promo in promocodes
        }
    )

    return get_inline_keyboard(buttons=buttons, sizes=(2, 1,))


def get_promocode_inline_kb(promo: PromoCode):

    return get_inline_keyboard(
        buttons={
            "Удалить": (f"delete_promo_{promo.id}", "danger", emoji.DELETE),
            "Назад": ("back_to_promocodes", None, emoji.BACK),
        },
        sizes=(1,),
    )


def get_delete_promocode_inline_kb(promo: PromoCode):
    return get_inline_keyboard(
        buttons={
            "Подтвердить": (f"confirm_delete_promo_{promo.id}", "danger", emoji.DELETE),
            "Назад": (f"back_to_promo_{promo.id}", None, emoji.BACK),
        },
        sizes=(1,),
    )