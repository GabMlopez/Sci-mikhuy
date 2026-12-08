import unicodedata
from hashlib import sha256

from bson import ObjectId
from pymongo.database import Database
from pymongo.errors import PyMongoError

SEED_INGREDIENTS = [
    ("quinua", "cereal", 120, "100g"), ("arroz", "cereal", 130, "100g"),
    ("avena", "cereal", 150, "40g"), ("papa", "tuber", 90, "100g"),
    ("camote", "tuber", 100, "100g"), ("pollo", "protein", 165, "100g"),
    ("huevo", "protein", 78, "1 unidad"), ("lenteja", "protein", 115, "100g"),
    ("chocho", "protein", 120, "100g"), ("pescado", "protein", 145, "100g"),
    ("tomate", "vegetable", 22, "1 unidad"), ("zanahoria", "vegetable", 25, "1 unidad"),
    ("brócoli", "vegetable", 35, "100g"), ("espinaca", "vegetable", 23, "100g"),
    ("aguacate", "fruit", 80, "50g"), ("banano", "fruit", 90, "1 unidad"),
    ("manzana", "fruit", 80, "1 unidad"), ("naranja", "fruit", 65, "1 unidad"),
    ("yogur natural", "dairy", 100, "125g"), ("queso fresco", "dairy", 80, "30g"),
]

SEED_DISHES = [
    ("Bowl de quinua y vegetales", ["quinua", "tomate", "brócoli"], 340, "cereal", ["quinua", "tomate"]),
    ("Arroz con pollo y zanahoria", ["arroz", "pollo", "zanahoria"], 390, "protein", ["pollo", "arroz"]),
    ("Avena con banano", ["avena", "banano", "yogur natural"], 310, "fruit", ["banano", "avena"]),
    ("Papa con huevo y espinaca", ["papa", "huevo", "espinaca"], 300, "protein", ["huevo", "papa"]),
    ("Lentejas con arroz", ["lenteja", "arroz", "tomate"], 365, "protein", ["lenteja", "arroz"]),
    ("Camote con pescado", ["camote", "pescado", "brócoli"], 350, "protein", ["pescado", "camote"]),
    ("Ensalada de chocho y tomate", ["chocho", "tomate", "aguacate"], 320, "vegetable", ["chocho", "tomate"]),
    ("Quinua con huevo", ["quinua", "huevo", "espinaca"], 330, "protein", ["quinua", "huevo"]),
    ("Pollo con papa y brócoli", ["pollo", "papa", "brócoli"], 370, "vegetable", ["pollo", "papa"]),
    ("Yogur con manzana y avena", ["yogur natural", "manzana", "avena"], 290, "fruit", ["manzana", "avena"]),
    ("Arroz con pescado y tomate", ["arroz", "pescado", "tomate"], 380, "protein", ["pescado", "arroz"]),
    ("Tortilla de huevo y verduras", ["huevo", "tomate", "espinaca"], 250, "vegetable", ["huevo", "tomate"]),
    ("Ensalada de pollo y aguacate", ["pollo", "aguacate", "zanahoria"], 355, "vegetable", ["pollo", "aguacate"]),
    ("Lenteja con camote", ["lenteja", "camote", "tomate"], 345, "protein", ["lenteja", "camote"]),
    ("Fruta con yogur", ["naranja", "banano", "yogur natural"], 260, "fruit", ["naranja", "banano"]),
    ("Papa con queso fresco", ["papa", "queso fresco", "brócoli"], 315, "vegetable", ["papa", "queso fresco"]),
    ("Quinua con pescado", ["quinua", "pescado", "zanahoria"], 375, "protein", ["quinua", "pescado"]),
    ("Avena con manzana", ["avena", "manzana", "yogur natural"], 300, "fruit", ["avena", "manzana"]),
    ("Arroz con chocho y aguacate", ["arroz", "chocho", "aguacate"], 365, "protein", ["chocho", "aguacate"]),
    ("Pollo con camote y espinaca", ["pollo", "camote", "espinaca"], 360, "vegetable", ["pollo", "camote"]),
]


def normalize_name(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(char for char in normalized if not unicodedata.combining(char)).casefold().strip()


def stable_object_id(kind: str, key: str) -> ObjectId:
    return ObjectId(sha256(f"scy-mikhuy:{kind}:{key}".encode()).hexdigest()[:24])


def build_dish_documents(ingredients: list[dict]) -> tuple[list[dict], list[dict]]:
    by_name = {item["name"]: item for item in ingredients}
    dishes = []
    mappings = []
    for name, ingredient_names, kcal, group, preferred_keys in SEED_DISHES:
        refs = [by_name[ingredient_name] for ingredient_name in ingredient_names]
        ids = list(dict.fromkeys(str(item["_id"]) for item in refs))
        portions_by_id = {}
        for item in refs:
            portions_by_id.setdefault(str(item["_id"]), item["unit"])
        portions = [portions_by_id[item_id] for item_id in ids]
        dish_id = stable_object_id("dish", name)
        dish = {
            "_id": dish_id,
            "seed_key": normalize_name(name),
            "name": name,
            "normalized_name": normalize_name(name),
            "portion": 1,
            "portion_label": "1 plato",
            "kcal": kcal,
            "groups": {group: kcal},
            "ingredient_ids": ids,
            "preferred_food_keys": preferred_keys,
            "healthy_tags": ["vegetables"] if any(by_name[item]["group"] == "vegetable" for item in ingredient_names) else [],
            "ingredients": [
                {"ingredient_id": str(item["_id"]), "name": item["name"], "portion": portions_by_id[str(item["_id"])]}
                for item in refs
            ],
            "ingredient_ids_str": " ".join(ids),
            "portions_str": "/".join(portions),
            "catalog_version": 1,
        }
        dishes.append(dish)
        mappings.append({
            "dish_id": dish_id,
            "ingredient_ids_str": dish["ingredient_ids_str"],
            "portions_str": dish["portions_str"],
        })
    return dishes, mappings


def seed_catalog(database: Database) -> None:
    ingredients_collection = database["ingredients"]
    dishes_collection = database["dishes"]
    mapping_collection = database["dish_ingredient_map"]
    ingredients_collection.create_index("normalized_name", unique=True)
    ingredients_collection.create_index("group")
    dishes_collection.create_index("ingredient_ids")
    dishes_collection.create_index("preferred_food_keys")
    dishes_collection.create_index("healthy_tags")
    dishes_collection.create_index("kcal")
    mapping_collection.create_index("dish_id", unique=True)

    # Remove only this project's legacy string-ID seed rows from early MVP
    # iterations before inserting deterministic ObjectId-based seed data.
    ingredients_collection.delete_many({"_id": {"$type": "string", "$regex": "^seed:"}})
    dishes_collection.delete_many({"_id": {"$type": "string", "$regex": "^seed:"}})
    mapping_collection.delete_many({"dish_id": {"$type": "string", "$regex": "^seed:"}})

    try:
        if ingredients_collection.count_documents({"seed_key": {"$exists": True}}) >= len(SEED_INGREDIENTS):
            if dishes_collection.count_documents({"seed_key": {"$exists": True}}) >= len(SEED_DISHES):
                return
    except PyMongoError:
        # Continue with idempotent writes so a partial seed repairs itself.
        pass

    ingredients = []
    for name, group, kcal, unit in SEED_INGREDIENTS:
        doc = {"_id": stable_object_id("ingredient", name), "seed_key": normalize_name(name), "name": name, "normalized_name": normalize_name(name), "group": group, "kcal_per_unit": kcal, "unit": unit}
        ingredients_collection.replace_one({"_id": doc["_id"]}, doc, upsert=True)
        ingredients.append(doc)
    dishes, mappings = build_dish_documents(ingredients)
    for doc in dishes:
        dishes_collection.replace_one({"_id": doc["_id"]}, doc, upsert=True)
    for doc in mappings:
        mapping_collection.replace_one({"dish_id": doc["dish_id"]}, doc, upsert=True)
