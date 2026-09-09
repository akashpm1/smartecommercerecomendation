from fastapi import APIRouter, Depends
from database import get_db
from models.product import Product
from schemas.product_schema import ProductCreate, ProductResponse


router = APIRouter(
    prefix="/products",
    tags=["Products"]
)


@router.post("/", response_model=ProductResponse)
def create_product(
    product_data: ProductCreate,
    db = Depends(get_db)
):
    product = Product(
        name=product_data.name,
        category=product_data.category,
        price=product_data.price,
        description=product_data.description
    )

    db.add(product)

    return product