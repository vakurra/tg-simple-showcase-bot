# Kolodki Shop Bot

Telegram-бот интернет-магазина kolodki.shop.

Проект находится в стадии разработки. Сейчас используется тестовый каталог товаров и тестовая логика оформления заказа.

## Стек

- Python 3.12
- aiogram 3
- PostgreSQL 17
- SQLAlchemy
- Alembic
- Fluent Localization
- Docker / Docker Compose

## Возможности

На текущем этапе реализованы:

- регистрация пользователя(автоматическая);
- профиль пользователя;
- бонусная система;
- постоянные скидки;
- реферальная система;
- промокоды;
- тестовый каталог товаров;
- быстрый inline-поиск по каталогу;
- карточки товаров;
- корзина;
- изменение количества товаров;
- оформление тестового заказа;
- история заказов;
- админская работа с промокодами;



## Структура проекта

```text
.
├── handlers/          # Telegram handlers
├── keyboards/         # Inline/reply клавиатуры
├── services/
│   ├── bot/           # Сервисы бота
│   └── db/            # Сервисы работы с БД
├── database/
│   ├── models/        # SQLAlchemy models
│   └── session.py     # Подключение к PostgreSQL
├── locales/           # Fluent .ftl файлы
├── migrations/        # Alembic migrations
├── constants/         # Константы и emoji
├── config.py          # Конфигурация
├── main.py            # Точка входа
├── Dockerfile
└── docker-compose.yml

Чувствительная информация собрана в .env