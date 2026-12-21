
from contextlib import contextmanager
from dataclasses import asdict, is_dataclass
from urllib.parse import urlparse
import re

from pymongo import MongoClient
from pymongo.collection import Collection

from config import settings


# MongoDB Atlas connection
client = MongoClient(
    settings.database_url,
    serverSelectionTimeoutMS=10000,
    connectTimeoutMS=10000
)

# Select database from the connection string
mongo_db = client.get_default_database()


def check_database_connection():
    """Check MongoDB Atlas connection."""
    try:
        client.admin.command("ping")
        print("MongoDB Atlas connected successfully!")
        return True
    except Exception as error:
        print(f"MongoDB connection failed: {error}")
        return False


def _next_id(collection: Collection) -> int:
    latest = collection.find_one(sort=[("id", -1)])
    return (latest.get("id", 0) if latest else 0) + 1


class MongoDatabase:

    def __init__(self):
        self.products = mongo_db.products
        self.users = mongo_db.users
        self.reviews = mongo_db.reviews
        self.recommendations = mongo_db.recommendations
        self.events = mongo_db.events

    def add(self, obj):
        if is_dataclass(obj):
            data = asdict(obj)
        elif hasattr(obj, "model_dump"):
            data = obj.model_dump()
        elif hasattr(obj, "dict"):
            data = obj.dict()
        else:
            data = vars(obj)

        collection = self._get_collection(obj)
        if "id" not in data:
            data["id"] = _next_id(collection)

        collection.insert_one(data)
        return obj

    def commit(self):
        pass

    def refresh(self, obj):
        return obj

    def find_products(self, query=None):
        return list(self.products.find(query or {}, {"_id": 0}))

    def find_reviews(self, query=None):
        return list(self.reviews.find(query or {}, {"_id": 0}))

    def find_reviews_for_products(self, product_ids):
        return list(
            self.reviews.find(
                {"product_id": {"$in": product_ids}},
                {"_id": 0}
            )
        )

    def upsert_product(self, product):
        data = self._to_dict(product)
        self.products.update_one(
            {"id": data.get("id")},
            {"$set": data},
            upsert=True
        )

    def upsert_review(self, review):
        data = self._to_dict(review)
        self.reviews.update_one(
            {"id": data.get("id")},
            {"$set": data},
            upsert=True
        )

    def close(self):
        pass

    @staticmethod
    def _to_dict(obj):
        if is_dataclass(obj):
            return asdict(obj)
        elif hasattr(obj, "model_dump"):
            return obj.model_dump()
        elif hasattr(obj, "dict"):
            return obj.dict()
        return vars(obj)

    def _get_collection(self, obj):
        name = obj.__class__.__name__.lower()

        if "product" in name:
            return self.products
        elif "review" in name:
            return self.reviews
        elif "user" in name:
            return self.users

        return self.events


def get_db():
    db = MongoDatabase()
    try:
        yield db
    finally:
        db.close()


SessionLocal = MongoDatabase
