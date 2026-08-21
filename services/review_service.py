from sqlalchemy.orm import Session

from models.review import Review


def create_review(
    db: Session,
    user_id: int,
    product_id: int,
    rating: int,
    comment: str | None = None,
) -> Review:
    review = Review(
        user_id=user_id,
        product_id=product_id,
        rating=rating,
        comment=comment,
    )

    db.add(review)
    db.commit()
    db.refresh(review)

    return review


def get_product_reviews(
    db: Session,
    product_id: int,
) -> list[Review]:
    return (
        db.query(Review)
        .filter(Review.product_id == product_id)
        .order_by(Review.created_at.desc())
        .all()
    )


def get_review(
    db: Session,
    review_id: int,
) -> Review | None:
    return db.get(Review, review_id)


def update_review(
    db: Session,
    review: Review,
    rating: int | None = None,
    comment: str | None = None,
) -> Review:
    if rating is not None:
        review.rating = rating

    if comment is not None:
        review.comment = comment

    db.commit()
    db.refresh(review)

    return review


def delete_review(
    db: Session,
    review: Review,
) -> None:
    db.delete(review)
    db.commit()
