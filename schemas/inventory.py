from datetime import datetime

from pydantic import BaseModel, Field


class InventoryCreate(BaseModel):
    product_id: int
    quantity: int = Field(
        ge=0,
        default=0,
    )


class InventoryUpdate(BaseModel):
    quantity: int = Field(
        ge=0,
    )


class InventoryResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True