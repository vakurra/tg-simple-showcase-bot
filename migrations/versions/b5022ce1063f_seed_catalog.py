from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "b5022ce1063f"
down_revision: Union[str, Sequence[str], None] = "cf46390031f0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


categories = sa.table(
    "categories",
    sa.column("id", sa.Integer),
    sa.column("name", sa.String),
    sa.column("image_path", sa.String),
)

products = sa.table(
    "products",
    sa.column("id", sa.Integer),
    sa.column("category_id", sa.Integer),
    sa.column("name", sa.String),
    sa.column("description", sa.Text),
    sa.column("price", sa.BigInteger),
    sa.column("stock", sa.Integer),
    sa.column("restock_quantity", sa.Integer),
    sa.column("image_path", sa.String),
)


def upgrade() -> None:
    """Seed catalog."""

    op.bulk_insert(
        categories,
        [
            {
                "id": 1,
                "name": "Крюки и протезы",
                "image_path": "assets/images/categories/hooks.png",
            },
            {
                "id": 2,
                "name": "Пиратский гардероб",
                "image_path": "assets/images/categories/clothes.png",
            },
            {
                "id": 3,
                "name": "Снаряжение",
                "image_path": "assets/images/categories/equipment.png",
            },
            {
                "id": 4,
                "name": "Корабли",
                "image_path": "assets/images/categories/ships.png",
            },
        ],
    )

    op.bulk_insert(
        products,
        [
            {
                "id": 1,
                "category_id": 1,
                "name": "Крюк «Матрос»",
                "description": "Простой и надёжный крюк. Подходит для начинающих пиратов и опытных матросов.",
                "price": 120,
                "stock": 4,
                "restock_quantity": 10,
                "image_path": "assets/images/products/sailor_hook.png",
            },
            {
                "id": 2,
                "category_id": 1,
                "name": "Крюк «Капитан»",
                "description": "Отполирован вручную и устрашающе блестит на солнце.",
                "price": 350,
                "stock": 4,
                "restock_quantity": 5,
                "image_path": "assets/images/products/captain_hook.png",
            },
            {
                "id": 3,
                "category_id": 1,
                "name": "Деревянная нога «Дубовый шаг»",
                "description": "Крепкая дубовая нога. Скрипит достаточно громко, чтобы команда знала о приближении капитана.",
                "price": 280,
                "stock": 6,
                "restock_quantity": 6,
                "image_path": "assets/images/products/oak_leg.png",
            },
            {
                "id": 4,
                "category_id": 2,
                "name": "Повязка «Ночная тьма»",
                "description": "Чёрная повязка на глаз. Видимость не улучшает, зато добавляет авторитета.",
                "price": 80,
                "stock": 15,
                "restock_quantity": 15,
                "image_path": "assets/images/products/night_patch.png",
            },
            {
                "id": 5,
                "category_id": 2,
                "name": "Треуголка капитана",
                "description": "Широкая треуголка для тех, кто привык первым замечать горизонт.",
                "price": 220,
                "stock": 8,
                "restock_quantity": 8,
                "image_path": "assets/images/products/captain_hat.png",
            },
            {
                "id": 6,
                "category_id": 2,
                "name": "Плащ морского разбойника",
                "description": "Тяжёлый плащ, эффектно развевающийся даже при подозрительно слабом ветре.",
                "price": 310,
                "stock": 5,
                "restock_quantity": 5,
                "image_path": "assets/images/products/pirate_cloak.png",
            },
            {
                "id": 7,
                "category_id": 3,
                "name": "Подзорная труба",
                "description": "Помогает заметить торговое судно раньше, чем оно заметит вас.",
                "price": 190,
                "stock": 7,
                "restock_quantity": 7,
                "image_path": "assets/images/products/spyglass.png",
            },
            {
                "id": 8,
                "category_id": 3,
                "name": "Карта сомнительных сокровищ",
                "description": "Карта с большим красным крестом. Продавец утверждает, что сокровища почти наверняка существуют.",
                "price": 150,
                "stock": 10,
                "restock_quantity": 12,
                "image_path": "assets/images/products/treasure_map.png",
            },
            {
                "id": 9,
                "category_id": 3,
                "name": "Компас пьяного штурмана",
                "description": "Иногда показывает на север. В остальные дни показывает приключения.",
                "price": 90,
                "stock": 10,
                "restock_quantity": 10,
                "image_path": "assets/images/products/drunk_compass.png",
            },
            {
                "id": 10,
                "category_id": 4,
                "name": "Шлюп «Дырявая чайка»",
                "description": "Небольшое судно для начинающего капитана. Ведро для вычерпывания воды входит в комплект.",
                "price": 1200,
                "stock": 3,
                "restock_quantity": 3,
                "image_path": "assets/images/products/leaky_seagull.png",
            },
            {
                "id": 11,
                "category_id": 4,
                "name": "Шхуна «Чёрный карась»",
                "description": "Быстрая шхуна для торговли, погонь и стремительного ухода от последствий.",
                "price": 2800,
                "stock": 2,
                "restock_quantity": 2,
                "image_path": "assets/images/products/black_crucian.png",
            },
            {
                "id": 12,
                "category_id": 4,
                "name": "Фрегат «Гнев бухгалтера»",
                "description": "Тридцать пушек и ни одного неоплаченного счёта.",
                "price": 6500,
                "stock": 1,
                "restock_quantity": 1,
                "image_path": "assets/images/products/accountant_wrath.png",
            },
        ],
    )


def downgrade() -> None:
    """Remove seeded catalog."""

    op.execute("DELETE FROM products")
    op.execute("DELETE FROM categories")