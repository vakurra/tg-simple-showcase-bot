from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Category, Product


class CatalogService:
    """Сервис для работы с каталогом товаров."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_categories(self) -> list[Category]:
        """Возвращает все категории товаров."""

        result = await self.session.scalars(select(Category).order_by(Category.id))
        return list(result.all())

    async def get_category_by_id(self, category_id: int) -> Category | None:
        """Возвращает категорию по ID."""

        return await self.session.get(Category, category_id)

    async def get_products_by_category(self, category_id: int) -> list[Product]:
        """Возвращает товары выбранной категории."""

        stmt = select(Product).where(Product.category_id == category_id).order_by(Product.id)
        result = await self.session.scalars(stmt)

        return list(result.all())

    async def get_product_by_id(self, product_id: int) -> Product | None:
        """Возвращает товар по ID."""

        return await self.session.get(Product, product_id)