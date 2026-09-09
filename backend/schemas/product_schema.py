from pydantic import BaseModel


class ProductCreate(BaseModel):
    name: str
    category: str
    price: float
    description: str | None = None


class ProductResponse(BaseModel):
    id: int
    name: str
    category: str
    price: float
    description: str | None
    source_url: str | None = None

    class Config:
        from_attributes = True