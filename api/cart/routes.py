from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from models.cart import Cart, CartItem
from models.product import Product
from models.user import User
from schemas.cart import (
    CartItemCreate,
    CartItemResponse,
    CartItemUpdate,
    CartResponse,
)


router = APIRouter(
    prefix="/cart",
    tags=["Cart"],
)


def get_or_create_cart(
    user: User,
    db: Session,
) -> Cart:
    cart = (
        db.query(Cart)
        .filter(Cart.user_id == user.id)
        .first()
    )

    if cart is None:
        cart = Cart(user_id=user.id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    return cart


def build_cart_response(
    cart: Cart,
    db: Session,
) -> CartResponse:
    items = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id)
        .all()
    )

    total = 0.0

    response_items = []

    for item in items:
        product = db.get(Product, item.product_id)

        if product is None:
            continue

        total += product.price * item.quantity

        response_items.append(
            CartItemResponse(
                id=item.id,
                product_id=item.product_id,
                quantity=item.quantity,
            )
        )

    return CartResponse(
        id=cart.id,
        user_id=cart.user_id,
        items=response_items,
        total=round(total, 2),
        created_at=cart.created_at,
        updated_at=cart.updated_at,
    )


@router.get(
    "",
    response_model=CartResponse,
)
def get_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = get_or_create_cart(
        current_user,
        db,
    )

    return build_cart_response(
        cart,
        db,
    )


@router.post(
    "/items",
    response_model=CartResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_to_cart(
    item_data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    product = db.get(
        Product,
        item_data.product_id,
    )

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    if item_data.quantity > product.stock:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Requested quantity exceeds available stock",
        )

    cart = get_or_create_cart(
        current_user,
        db,
    )

    existing_item = (
        db.query(CartItem)
        .filter(
            CartItem.cart_id == cart.id,
            CartItem.product_id == item_data.product_id,
        )
        .first()
    )

    if existing_item:
        new_quantity = (
            existing_item.quantity
            + item_data.quantity
        )

        if new_quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Requested quantity exceeds available stock",
            )

        existing_item.quantity = new_quantity

    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=item_data.product_id,
            quantity=item_data.quantity,
        )

        db.add(cart_item)

    db.commit()
    db.refresh(cart)

    return build_cart_response(
        cart,
        db,
    )


@router.patch(
    "/items/{product_id}",
    response_model=CartResponse,
)
def update_cart_item(
    product_id: int,
    item_data: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = get_or_create_cart(
        current_user,
        db,
    )

    item = (
        db.query(CartItem)
        .filter(
            CartItem.cart_id == cart.id,
            CartItem.product_id == product_id,
        )
        .first()
    )

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found",
        )

    product = db.get(
        Product,
        product_id,
    )

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    if item_data.quantity > product.stock:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Requested quantity exceeds available stock",
        )

    item.quantity = item_data.quantity

    db.commit()
    db.refresh(cart)

    return build_cart_response(
        cart,
        db,
    )


@router.delete(
    "/items/{product_id}",
    response_model=CartResponse,
)
def remove_from_cart(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = get_or_create_cart(
        current_user,
        db,
    )

    item = (
        db.query(CartItem)
        .filter(
            CartItem.cart_id == cart.id,
            CartItem.product_id == product_id,
        )
        .first()
    )

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cart item not found",
        )

    db.delete(item)
    db.commit()
    db.refresh(cart)

    return build_cart_response(
        cart,
        db,
    )


@router.delete(
    "",
    response_model=CartResponse,
)
def clear_cart(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    cart = get_or_create_cart(
        current_user,
        db,
    )

    (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id)
        .delete(
            synchronize_session=False,
        )
    )

    db.commit()
    db.refresh(cart)

    return build_cart_response(
        cart,
        db,
    )