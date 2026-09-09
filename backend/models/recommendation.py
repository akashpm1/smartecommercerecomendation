from dataclasses import dataclass


@dataclass
class Recommendation:
    user_id: int
    product_id: int
    reason: str | None = None
    id: int | None = None