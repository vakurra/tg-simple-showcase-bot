from aiogram import Bot
from aiogram.types import BotCommand


# Список команд
bot_commands = [
    BotCommand(command="start", description="Начать работу с ботом"),
    BotCommand(command="shop", description="Каталог"),
    BotCommand(command="cart", description="Корзина и оформление заказа"),
    BotCommand(command="profile", description="Посмотреть профиль"),
    BotCommand(command="bonus", description="Наша программа лояльности"),
    BotCommand(command="support", description="Наша служба поддержки"),
    BotCommand(command="faq", description="Ответы на частые вопросы"),
]

async def set_bot_commands(bot: Bot):
    """Установка листа команд"""
    try:
        await bot.set_my_commands(bot_commands)
    except Exception as e:
        print(f"Ошибка установки команд: {e}")