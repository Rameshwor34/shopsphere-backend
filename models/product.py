from sqlalchemy import String, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel


class Product(BaseModel):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    description: Mapped[str | None]

    price: Mapped[float] = mapped_column(
        Float,
        nullable=False
    )

    stock: Mapped[int] = mapped_column(
        default=0
    )

    category_id: Mapped[int] = mapped_column(
        ForeignKey("categories.id")
    )

    inventory = relationship(
        "Inventory",
        back_populates="product",
        uselist=False,
    )

    order_items = relationship(
        "OrderItem",
        back_populates="product",
    )