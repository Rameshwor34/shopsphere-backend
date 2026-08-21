from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from models.user import User
from schemas.cart import (
    CartItemCreate,
    CartItemUpdate,
    CartResponse,
)
from services.cart_service import (
    add_to_cart,
    clear_cart,
    get_cart,
    remove_from_cart,
    update_cart_item,
)


router = APIRouter(
    prefix="/cart",
    tags=["Cart"],
)


@router.get(
    "",
    response_model=CartResponse,
)
def get_cart_route(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_cart(
        current_user,
        db,
    )


@router.post(
    "/items",
    response_model=CartResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_to_cart_route(
    item_data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return add_to_cart(
        current_user,
        item_data.product_id,
        item_data.quantity,
        db,
    )


@router.patch(
    "/items/{product_id}",
    response_model=CartResponse,
)
def update_cart_item_route(
    product_id: int,
    item_data: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return update_cart_item(
        current_user,
        product_id,
        item_data.quantity,
        db,
    )


@router.delete(
    "/items/{product_id}",
    response_model=CartResponse,
)
def remove_from_cart_route(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return remove_from_cart(
        current_user,
        product_id,
        db,
    )


@router.delete(
    "",
    response_model=CartResponse,
)
def clear_cart_route(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return clear_cart(
        current_user,
        db,
    )
