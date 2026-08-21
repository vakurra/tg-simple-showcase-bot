from database.models import User
from keyboards.builders import get_inline_keyboard
from constants import emoji


def get_admins_inline_kb(admins: list[User]):
    """Создает inline-клавиатуру со списком администраторов."""

    buttons = {
        "Назад": ("back_to_admin", "danger", emoji.BACK),
        "Добавить администратора": (
            "admin_add",
            "success",
            emoji.ADD,
        ),
    }

    buttons.update(
        {
            f"{admin.first_name} ({admin.id})": (
                f"admin_{admin.id}",
                None,
                emoji.ADMIN_BUTTON,
            )
            for admin in admins
        }
    )

    return get_inline_keyboard(
        buttons=buttons,
        sizes=(1, ),
    )


def get_admin_inline_kb(admin: User):
    """Создает inline-клавиатуру администратора."""

    return get_inline_keyboard(
        buttons={
            "Удалить": (
                f"delete_admin_{admin.id}",
                "danger",
                emoji.DELETE,
            ),
            "Назад": (
                "admin_manage",
                None,
                emoji.BACK,
            ),
        },
        sizes=(1,),
    )


def get_delete_admin_inline_kb(admin: User):
    """Создает inline-клавиатуру подтверждения удаления администратора."""

    return get_inline_keyboard(
        buttons={
            "Подтвердить": (
                f"confirm_delete_admin_{admin.id}",
                "danger",
                emoji.DELETE,
            ),
            "Назад": (
                f"admin_{admin.id}",
                None,
                emoji.BACK,
            ),
        },
        sizes=(1,),
    )


admin_add_cancel_kb = get_inline_keyboard(
    buttons={
        "Отмена": (
            "admin_add_cancel",
            "danger",
            emoji.CANCEL,
        ),
    },
    sizes=(1,),
)