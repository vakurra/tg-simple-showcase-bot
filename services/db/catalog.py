from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Product


class CatalogService:
    """Сервис для работы с каталогом кворков."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_products(self) -> list[Product]:
        """Возвращает все кворки."""

        result = await self.session.scalars(
            select(Product).order_by(Product.id)
        )

        return list(result.all())

    async def get_product_by_id(
        self,
        product_id: int,
    ) -> Product | None:
        """Возвращает кворк по ID."""

        return await self.session.get(
            Product,
            product_id,
        )

    async def get_products_by_ids(
        self,
        product_ids: list[int],
    ) -> list[Product]:
        """Возвращает кворки по списку ID."""

        if not product_ids:
            return []

        stmt = (
            select(Product)
            .where(Product.id.in_(product_ids))
            .order_by(Product.id)
        )

        result = await self.session.scalars(stmt)

        return list(result.all())