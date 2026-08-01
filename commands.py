from aiogram import Bot
from aiogram.types import BotCommand


# Список команд
bot_commands = [
    BotCommand(command="start", description="Начать работу с ботом"),
    BotCommand(command="bonus", description="Получить немного дублонов на баланс"),
    BotCommand(command="shop", description="Потратить свои дублоны"),
    BotCommand(command="cart", description="Посмотреть содержимое свой корзины"),
    BotCommand(command="profile", description="Посмотреть профиль"),
    BotCommand(command="marine", description="Демонстрация простой API-интеграции"),
    BotCommand(command="kwork", description="Получить ссылку на kwork"),
]

async def set_bot_commands(bot: Bot):
    """Установка листа команд"""
    try:
        await bot.set_my_commands(bot_commands)
    except Exception as e:
        print(f"Ошибка установки команд: {e}")