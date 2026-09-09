from dataclasses import dataclass


@dataclass
class Product:
    name: str
    category: str
    price: float
    description: str | None = None
    image_url: str | None = None
    source_url: str | None = None
    id: int | None = None