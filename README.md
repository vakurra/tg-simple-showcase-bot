# TG Simple Showcase Bot
Telegram-бот для демонстрации типового магазина в телеграм.

Проект показывает реализацию типичных сценариев коммерческого Telegram-бота: каталог товаров, корзину, оформление заказов, профиль пользователя, работу с базой данных и взаимодействие с внешними API.

## Реализованные сценарии
### Магазин
- Каталог товаров: категории, карточки товаров, добавление в корзину
### Корзина
- Добавление/удаление товаров
- Оформление заказа
### Профиль
- Информация о пользователе
- История заказов
### Морская сводка
- Получение актуальной погоды через Open-Meteo Marine API

## Требования
- Создать `.env`-файл для хранения переменных окружения

## Пример .env-файла
```
BOT_TOKEN="your_bot_token"
ADMIN_ID="your_tg_id"
CHANNEL_ID="your_channel_id"
PAYMENT_TOKEN="your_payment_token"

DB_HOST="your_host"
DB_PORT="your_port"
DB_USER="your_username"
DB_PASSWORD="your_pass"
DB_NAME="your_name_db"
```

## Запуск
Собрать и запустить контейнеры:

```bash
docker compose up --build -d
```

При первом запуске необходимо применить миграции:

```bash
docker compose run --rm bot alembic upgrade head
```


## Используемые технологии
- Python 3.12
- Aiogram 3
- PostgreSQL
- SQLAlchemy
- Alembic
- Docker
- Fluent
- Open-Meteo Marine API

## Demo
Протестировать работу бота можно здесь:

https://t.me/simple128_bot