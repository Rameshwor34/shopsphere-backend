from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from models.cart import Cart, CartItem
from models.coupon import Coupon
from models.inventory import Inventory
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from models.user import User


def create_order(
    db: Session,
    current_user: User,
    coupon_code: str | None = None,
) -> Order:
    cart = (
        db.query(Cart)
        .filter(Cart.user_id == current_user.id)
        .first()
    )

    if cart is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty",
        )

    cart_items = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id)
        .all()
    )

    if not cart_items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cart is empty",
        )

    coupon = None

    if coupon_code:
        coupon = (
            db.query(Coupon)
            .filter(
                Coupon.code == coupon_code.strip().upper()
            )
            .first()
        )

        if coupon is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid coupon",
            )

        if not coupon.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coupon is inactive",
            )

        if (
            coupon.expires_at is not None
            and coupon.expires_at.replace(tzinfo=UTC) <= datetime.now(UTC)
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coupon has expired",
            )

        if (
            coupon.usage_limit is not None
            and coupon.usage_count >= coupon.usage_limit
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Coupon usage limit reached",
            )

    order = Order(
        user_id=current_user.id,
        status="pending",
        total_amount=0.0,
        coupon_code=coupon.code if coupon else None,
        discount_amount=0.0,
    )

    db.add(order)
    db.flush()

    subtotal = 0.0

    for cart_item in cart_items:
        product = db.get(
            Product,
            cart_item.product_id,
        )

        if product is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )

        inventory = (
            db.query(Inventory)
            .filter(
                Inventory.product_id == product.id,
            )
            .first()
        )

        if inventory is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Inventory not found for product {product.id}",
            )

        if cart_item.quantity > inventory.quantity:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock for product {product.id}",
            )

        order_item = OrderItem(
            order_id=order.id,
            product_id=product.id,
            quantity=cart_item.quantity,
            price=product.price,
        )

        db.add(order_item)

        inventory.quantity -= cart_item.quantity
        product.stock = inventory.quantity

        subtotal += product.price * cart_item.quantity

    subtotal = round(subtotal, 2)

    discount_amount = 0.0

    if coupon:
        if coupon.discount_type == "percentage":
            discount_amount = subtotal * (
                coupon.discount_value / 100
            )
        elif coupon.discount_type == "fixed":
            discount_amount = coupon.discount_value

        discount_amount = min(
            round(discount_amount, 2),
            subtotal,
        )

        coupon.usage_count += 1

    order.discount_amount = round(
        discount_amount,
        2,
    )

    order.total_amount = round(
        subtotal - discount_amount,
        2,
    )

    for cart_item in cart_items:
        db.delete(cart_item)

    db.commit()
    db.refresh(order)

    return order


