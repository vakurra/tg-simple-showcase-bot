import os
from dotenv import load_dotenv

load_dotenv()

# Бот
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))
KWORK_LINK = os.getenv("KWORK_LINK")
BROKE_BALANCE_LIMIT = int(os.getenv("BROKE_BALANCE_LIMIT"))

# БД
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
