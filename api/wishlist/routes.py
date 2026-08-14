from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from api.dependencies import get_current_user, get_db
from models.product import Product
from models.user import User
from models.wishlist import Wishlist, WishlistItem
from schemas.wishlist import (
    WishlistItemCreate,
    WishlistItemResponse,
    WishlistResponse,
)


router = APIRouter(
    prefix="/wishlist",
    tags=["Wishlist"],
)


def get_or_create_wishlist(
    user: User,
    db: Session,
) -> Wishlist:
    wishlist = (
        db.query(Wishlist)
        .filter(Wishlist.user_id == user.id)
        .first()
    )

    if wishlist is None:
        wishlist = Wishlist(
            user_id=user.id,
        )
        db.add(wishlist)
        db.commit()
        db.refresh(wishlist)

    return wishlist


def build_wishlist_response(
    wishlist: Wishlist,
    db: Session,
) -> WishlistResponse:
    items = (
        db.query(WishlistItem)
        .filter(
            WishlistItem.wishlist_id
            == wishlist.id
        )
        .all()
    )

    response_items = [
        WishlistItemResponse(
            id=item.id,
            product_id=item.product_id,
        )
        for item in items
    ]

    return WishlistResponse(
        id=wishlist.id,
        user_id=wishlist.user_id,
        items=response_items,
        created_at=wishlist.created_at,
        updated_at=wishlist.updated_at,
    )


@router.get(
    "",
    response_model=WishlistResponse,
)
def get_wishlist(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wishlist = get_or_create_wishlist(
        current_user,
        db,
    )

    return build_wishlist_response(
        wishlist,
        db,
    )


@router.post(
    "/items",
    response_model=WishlistResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_to_wishlist(
    item_data: WishlistItemCreate,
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

    wishlist = get_or_create_wishlist(
        current_user,
        db,
    )

    existing_item = (
        db.query(WishlistItem)
        .filter(
            WishlistItem.wishlist_id
            == wishlist.id,
            WishlistItem.product_id
            == item_data.product_id,
        )
        .first()
    )

    if existing_item:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product already exists in wishlist",
        )

    item = WishlistItem(
        wishlist_id=wishlist.id,
        product_id=item_data.product_id,
    )

    db.add(item)
    db.commit()
    db.refresh(wishlist)

    return build_wishlist_response(
        wishlist,
        db,
    )


@router.delete(
    "/items/{product_id}",
    response_model=WishlistResponse,
)
def remove_from_wishlist(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    wishlist = get_or_create_wishlist(
        current_user,
        db,
    )

    item = (
        db.query(WishlistItem)
        .filter(
            WishlistItem.wishlist_id
            == wishlist.id,
            WishlistItem.product_id
            == product_id,
        )
        .first()
    )

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wishlist item not found",
        )

    db.delete(item)
    db.commit()
    db.refresh(wishlist)

    return build_wishlist_response(
        wishlist,
        db,
    )