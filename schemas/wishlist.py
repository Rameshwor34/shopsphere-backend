from datetime import datetime

from pydantic import BaseModel


class WishlistItemCreate(BaseModel):
    product_id: int


class WishlistItemResponse(BaseModel):
    id: int
    product_id: int

    model_config = {
        "from_attributes": True,
    }


class WishlistResponse(BaseModel):
    id: int
    user_id: int
    items: list[WishlistItemResponse]
    created_at: datetime
    updated_at: datetime