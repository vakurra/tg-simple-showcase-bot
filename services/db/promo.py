from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import PromoCode


class PromoCodeService:
    """Сервис для работы с промокодами."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self) -> list[PromoCode]:
        """Возвращает все промокоды."""

        result = await self.session.scalars(
            select(PromoCode).order_by(PromoCode.id)
        )

        return list(result.all())

    async def get_by_id(
        self,
        promo_id: int,
    ) -> PromoCode | None:
        """Возвращает промокод по ID."""

        return await self.session.scalar(
            select(PromoCode).where(
                PromoCode.id == promo_id,
            )
        )

    async def get_by_code(
        self,
        code: str,
    ) -> PromoCode | None:
        """Возвращает промокод без учета регистра."""

        normalized_code = code.strip().lower()

        return await self.session.scalar(
            select(PromoCode).where(
                func.lower(PromoCode.code) == normalized_code,
            )
        )

    async def create(
        self,
        code: str,
        description: str,
        discount: int,
    ) -> PromoCode:
        """Создает промокод."""

        promo = PromoCode(
            code=code,
            description=description,
            discount=discount,
        )

        self.session.add(promo)
        await self.session.commit()

        return promo

    async def delete(
        self,
        promo: PromoCode,
    ) -> None:
        """Удаляет промокод."""

        await self.session.delete(promo)
        await self.session.commit()