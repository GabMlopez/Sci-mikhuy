import json
import logging
import unicodedata

from redis import Redis
from redis.exceptions import RedisError

from app.core.config import settings

logger = logging.getLogger(__name__)
CATALOG_VERSION = 1


def normalize_query(value: str | None) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    return " ".join("".join(c for c in normalized if not unicodedata.combining(c)).casefold().split())


def menu_key(filter_name: str, ingredient: str | None) -> str:
    return f"menus:v{CATALOG_VERSION}:{filter_name}:{normalize_query(ingredient)}"


def get_cached_menu(client: Redis | None, filter_name: str, ingredient: str | None) -> dict | None:
    if client is None:
        return None
    try:
        raw = client.get(menu_key(filter_name, ingredient))
        return json.loads(raw) if raw else None
    except (RedisError, ValueError, TypeError):
        logger.info("Menu cache unavailable; falling back to catalog")
        return None


def cache_menu(client: Redis | None, filter_name: str, ingredient: str | None, result: dict) -> None:
    if client is None:
        return
    try:
        client.setex(menu_key(filter_name, ingredient), settings.menu_cache_ttl, json.dumps(result, ensure_ascii=False))
    except RedisError:
        logger.info("Could not write menu cache")
