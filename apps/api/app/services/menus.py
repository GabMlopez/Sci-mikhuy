from pymongo.database import Database
from sqlalchemy.orm import Session

from app.models.entities import QuestionnaireRecord, SessionRecord
from app.services.menu_cache import cache_menu, get_cached_menu, normalize_query


def list_menus(database: Database, redis_client, filter_name: str, ingredient: str | None, session_id: str | None, limit: int, db: Session | None = None) -> dict:
    cache_filter = f"{filter_name}:{session_id or 'public'}"
    cached = get_cached_menu(redis_client, cache_filter, ingredient)
    if cached is not None:
        return cached

    query = {"ingredient_ids": {"$exists": True}}
    normalized = normalize_query(ingredient)
    if normalized:
        matches = database.ingredients.find(
            {"normalized_name": {"$regex": f"^{normalized}", "$options": "i"}},
            {"_id": 1},
        )
        matched_ids = [str(item["_id"]) for item in matches]
        if not matched_ids:
            result = {"items": [], "total": 0}
            cache_menu(redis_client, cache_filter, ingredient, result)
            return result
        query["ingredient_ids"] = {"$in": matched_ids}

    if filter_name == "preferred" and session_id and db is not None:
        if db.get(SessionRecord, session_id) is None:
            return {"items": [], "total": 0}
        profile = db.query(QuestionnaireRecord).filter(QuestionnaireRecord.session_id == session_id).order_by(QuestionnaireRecord.created_at.desc()).first()
        preferences = profile.preferred_foods if profile else []
        if preferences:
            query["preferred_food_keys"] = {"$in": preferences}
        preferred = database.dishes.find(query).sort("name", 1).limit(limit)
    elif filter_name == "preferred":
        query["preferred_food_keys"] = {"$exists": True, "$ne": []}
        preferred = database.dishes.find(query).sort("name", 1).limit(limit)
    elif filter_name == "caloric":
        target = None
        if session_id and db is not None:
            profile = db.query(QuestionnaireRecord).filter(QuestionnaireRecord.session_id == session_id).order_by(QuestionnaireRecord.created_at.desc()).first()
            if profile:
                target = profile.kcal_target
        # A dish fits when one serving is approximately 20–35% of the daily
        # estimate. Without a profile, keep a broad demo-friendly upper bound.
        query["kcal"] = {"$gte": round(target * 0.2), "$lte": round(target * 0.35)} if target else {"$lte": 400}
        preferred = database.dishes.find(query).sort("kcal", 1).limit(limit)
    elif filter_name == "healthy":
        query["healthy_tags"] = {"$in": ["vegetables"]}
        preferred = database.dishes.find(query).sort("name", 1).limit(limit)
    else:
        preferred = database.dishes.find(query).sort("name", 1).limit(limit)

    items = []
    for doc in preferred:
        items.append({
            "id": str(doc["_id"]),
            "name": doc["name"],
            "portion": doc.get("portion", 1),
            "portion_label": doc.get("portion_label", "1 porción"),
            "kcal": doc.get("kcal", 0),
            "ingredients": [{"name": item["name"], "portion": item["portion"]} for item in doc.get("ingredients", [])],
        })
    result = {"items": items, "total": len(items)}
    cache_menu(redis_client, cache_filter, ingredient, result)
    return result
