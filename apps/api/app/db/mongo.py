from functools import lru_cache

from pymongo import MongoClient

from app.core.config import settings


@lru_cache
def get_mongo_client() -> MongoClient:
    return MongoClient(settings.mongo_url, serverSelectionTimeoutMS=1500)


def get_catalog():
    return get_mongo_client()[settings.mongo_db]
