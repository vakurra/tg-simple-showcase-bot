from sqlalchemy import (
    BigInteger,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.base import Base


class OrderItem(Base):
    """Услуга в заказе."""

    __tablename__ = "order_items"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    order_id: Mapped[int] = mapped_column(
        ForeignKey(
            "orders.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey(
            "products.id",
        ),
        nullable=False,
    )

    # Название услуги на момент оформления заказа.
    product_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # Цена услуги на момент оформления заказа.
    price: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
    )

    order: Mapped["Order"] = relationship(
        back_populates="items",
    )