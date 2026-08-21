from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.cart import Cart, CartItem
from models.product import Product
from models.user import User
from schemas.cart import (
    CartItemResponse,
    CartResponse,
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


def get_cart(
    user: User,
    db: Session,
) -> CartResponse:
    cart = get_or_create_cart(user, db)
    return build_cart_response(cart, db)


def add_to_cart(
    user: User,
    product_id: int,
    quantity: int,
    db: Session,
) -> CartResponse:
    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    if quantity > product.stock:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Requested quantity exceeds available stock",
        )

    cart = get_or_create_cart(user, db)

    existing_item = (
        db.query(CartItem)
        .filter(
            CartItem.cart_id == cart.id,
            CartItem.product_id == product_id,
        )
        .first()
    )

    if existing_item:
        new_quantity = existing_item.quantity + quantity

        if new_quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Requested quantity exceeds available stock",
            )

        existing_item.quantity = new_quantity

    else:
        cart_item = CartItem(
            cart_id=cart.id,
            product_id=product_id,
            quantity=quantity,
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart)

    return build_cart_response(cart, db)


def update_cart_item(
    user: User,
    product_id: int,
    quantity: int,
    db: Session,
) -> CartResponse:
    cart = get_or_create_cart(user, db)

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

    product = db.get(Product, product_id)

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )

    if quantity > product.stock:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Requested quantity exceeds available stock",
        )

    item.quantity = quantity

    db.commit()
    db.refresh(cart)

    return build_cart_response(cart, db)


def remove_from_cart(
    user: User,
    product_id: int,
    db: Session,
) -> CartResponse:
    cart = get_or_create_cart(user, db)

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

    return build_cart_response(cart, db)


def clear_cart(
    user: User,
    db: Session,
) -> CartResponse:
    cart = get_or_create_cart(user, db)

    (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id)
        .delete(
            synchronize_session=False,
        )
    )

    db.commit()
    db.refresh(cart)

    return build_cart_response(cart, db)
