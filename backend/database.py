from contextlib import contextmanager
from dataclasses import asdict, is_dataclass

from pymongo import MongoClient
from pymongo.collection import Collection

from config import settings


client = MongoClient(settings.database_url, serverSelectionTimeoutMS=5000)
mongo_db = client.get_default_database()


def _next_id(collection: Collection) -> int:
    latest = collection.find_one(sort=[("id", -1)])
    return (latest.get("id", 0) if latest else 0) + 1


class MongoDatabase:
    def __init__(self):
        self.products = mongo_db.products
        self.users = mongo_db.users
        self.reviews = mongo_db.reviews
        self.recommendations = mongo_db.recommendations

    def add(self, entity):
        collection_name = entity.__class__.__name__.lower() + "s"
        collection = getattr(self, collection_name)
        document = asdict(entity) if is_dataclass(entity) else vars(entity).copy()
        document.setdefault("id", _next_id(collection))
        entity.id = document["id"]
        collection.insert_one(document)

    def commit(self):
        return None

    def refresh(self, entity):
        return entity

    def find_products(self, category, max_price, min_price=0, product_type=""):
        conditions = {
            "category": {"$regex": category, "$options": "i"} if category else {"$exists": True},
            "price": {"$gte": min_price, "$lte": max_price},
        }
        if product_type:
            conditions["$or"] = [
                {"name": {"$regex": product_type, "$options": "i"}},
                {"description": {"$regex": product_type, "$options": "i"}},
            ]
        from models.product import Product
        return [
            Product(**{key: value for key, value in document.items() if key != "_id"})
            for document in self.products.find(conditions).sort("price", 1)
        ]

    def find_reviews(self, product_id):
        from models.review import Review
        return [
            Review(**{key: value for key, value in document.items() if key != "_id"})
            for document in self.reviews.find({"product_id": product_id})
        ]

    def upsert_product(self, product):
        document = asdict(product) if is_dataclass(product) else vars(product).copy()
        document.pop("_id", None)
        if document.get("id") is None:
            document.pop("id", None)
        result = self.products.update_one(
            {"name": document["name"], "category": document["category"]},
            {"$set": document, "$setOnInsert": {"id": _next_id(self.products)}},
            upsert=True,
        )
        saved = self.products.find_one(
            {"name": document["name"], "category": document["category"]},
            {"id": 1},
        )
        return saved["id"] if saved else None

    def upsert_review(self, review):
        document = asdict(review) if is_dataclass(review) else vars(review).copy()
        document.pop("_id", None)
        document.pop("id", None)
        self.reviews.update_one(
            {"product_id": document["product_id"], "comment": document["comment"]},
            {"$set": document, "$setOnInsert": {"id": _next_id(self.reviews)}},
            upsert=True,
        )

    def close(self):
        return None


def get_db():
    db = MongoDatabase()
    yield db


SessionLocal = MongoDatabase