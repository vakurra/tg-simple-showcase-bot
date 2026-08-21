from commands import bot_commands


BOT_COMMANDS = {
    f"/{command.command}"
    for command in bot_commands
}


MENUS_ACTIONS = {
    "Магазин",
    "Корзина",
    "Профиль",
    "Скидки",
    "FAQ",
    "Поддержка",
    "Промокоды",
    "История всех заказов",
    "Админы",
}


GLOBAL_ACTIONS = BOT_COMMANDS | MENUS_ACTIONS
