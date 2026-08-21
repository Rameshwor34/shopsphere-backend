from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from models.coupon import Coupon
from schemas.coupon import CouponCreate, CouponResponse, CouponUpdate


router = APIRouter(
    prefix="/coupons",
    tags=["Coupons"],
)


@router.post(
    "",
    response_model=CouponResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_coupon(
    coupon_data: CouponCreate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    existing_coupon = (
        db.query(Coupon)
        .filter(Coupon.code == coupon_data.code)
        .first()
    )

    if existing_coupon:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Coupon code already exists",
        )

    coupon = Coupon(
        code=coupon_data.code,
        discount_type=coupon_data.discount_type,
        discount_value=coupon_data.discount_value,
        is_active=coupon_data.is_active,
        expires_at=coupon_data.expires_at,
        usage_limit=coupon_data.usage_limit,
    )

    db.add(coupon)
    db.commit()
    db.refresh(coupon)

    return coupon


@router.get(
    "",
    response_model=list[CouponResponse],
)
def get_coupons(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return (
        db.query(Coupon)
        .order_by(Coupon.created_at.desc())
        .all()
    )


@router.get(
    "/{coupon_id}",
    response_model=CouponResponse,
)
def get_coupon(
    coupon_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    coupon = db.get(Coupon, coupon_id)

    if coupon is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Coupon not found",
        )

    return coupon


@router.patch(
    "/{coupon_id}",
    response_model=CouponResponse,
)
def update_coupon(
    coupon_id: int,
    coupon_data: CouponUpdate,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    coupon = db.get(Coupon, coupon_id)

    if coupon is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Coupon not found",
        )

    update_data = coupon_data.model_dump(
        exclude_unset=True,
    )

    for field, value in update_data.items():
        setattr(coupon, field, value)

    db.commit()
    db.refresh(coupon)

    return coupon


@router.delete(
    "/{coupon_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_coupon(
    coupon_id: int,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    coupon = db.get(Coupon, coupon_id)

    if coupon is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Coupon not found",
        )

    db.delete(coupon)
    db.commit()

    return None
