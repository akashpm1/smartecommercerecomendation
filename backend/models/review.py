from dataclasses import dataclass


@dataclass
class Review:
    user_id: int
    product_id: int
    rating: int
    comment: str
    id: int | None = None