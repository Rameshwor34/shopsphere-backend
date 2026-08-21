from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from models.cart import Cart, CartItem
from models.coupon import Coupon
from models.inventory import Inventory
from models.order import Order
from models.order_item import OrderItem
from models.product import Product
from models.user import User
from schemas.order import OrderCreate, OrderResponse


router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


def build_order_response(
    order: Order,
) -> OrderResponse:
    return OrderResponse(
        id=order.id,
        user_id=order.user_id,
        status=order.status,
        total_amount=order.total_amount,
        coupon_code=order.coupon_code,
        discount_amount=order.discount_amount,
        items=[
            {
                "id": item.id,
                "product_id": item.product_id,
                "quantity": item.quantity,
                "price": item.price,
            }
            for item in order.items
        ],
        created_at=order.created_at,
        updated_at=order.updated_at,
    )


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_order(
    order_data: OrderCreate | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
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

    coupon_code = (
        order_data.coupon_code
        if order_data is not None
        else None
    )

    coupon = None

    if coupon_code:
        coupon = (
            db.query(Coupon)
            .filter(Coupon.code == coupon_code.strip().upper())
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
            and coupon.expires_at <= __import__("datetime").datetime.utcnow()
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

    return build_order_response(order)


@router.get(
    "",
    response_model=list[OrderResponse],
)
def get_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    orders = (
        db.query(Order)
        .filter(Order.user_id == current_user.id)
        .order_by(Order.created_at.desc())
        .all()
    )

    return [
        build_order_response(order)
        for order in orders
    ]


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    order = (
        db.query(Order)
        .filter(
            Order.id == order_id,
            Order.user_id == current_user.id,
        )
        .first()
    )

    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found",
        )

    return build_order_response(order)
