import os
from dotenv import load_dotenv

load_dotenv()

# Бот
BOT_TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = os.getenv("BOT_USERNAME")
OWNER_ID = int(os.getenv("OWNER_ID"))

# БД
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")


# Скидки
MAX_DISCOUNT = int(os.getenv("MAX_DISCOUNT"))  # Максимальная скидка
DISCOUNT_SUB = int(os.getenv("DISCOUNT_SUB"))  # Скидка за подписку на канал
DISCOUNT_FIRST_ORDER = int(os.getenv("DISCOUNT_FIRST_ORDER"))  # Скидка за первый заказ
DISCOUNT_ORDER = int(os.getenv("DISCOUNT_ORDER"))  # Скидка за каждую последующую покупку
DISCOUNT_REFERRAL = int(os.getenv("DISCOUNT_REFERRAL"))  # Скидка за покупку, совершенную рефералом


# Канал
CHANNEL_LINK = os.getenv("CHANNEL_LINK")
CHANNEL_ID = os.getenv("CHANNEL_ID")

# Поддержка
SUPPORT_URL = os.getenv("SUPPORT_URL")
