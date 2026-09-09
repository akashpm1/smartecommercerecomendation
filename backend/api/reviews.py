from fastapi import APIRouter, Depends
from database import get_db
from models.review import Review
from schemas.review_schema import ReviewCreate, ReviewResponse


router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)


@router.post("/", response_model=ReviewResponse)
def create_review(
    review_data: ReviewCreate,
    db = Depends(get_db)
):
    review = Review(
        user_id=review_data.user_id,
        product_id=review_data.product_id,
        rating=review_data.rating,
        comment=review_data.comment
    )

    db.add(review)

    return review