from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base_model import BaseModel


class Inventory(BaseModel):
    __tablename__ = "inventory"

    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id"),
        nullable=False,
        unique=True,
    )

    quantity: Mapped[int] = mapped_column(
        default=0,
        nullable=False,
    )

    product = relationship(
        "Product",
        back_populates="inventory",
    )