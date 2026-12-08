from app.db.seed import SEED_INGREDIENTS, build_dish_documents
from app.services.catalog_writer import derived_ingredient_fields


def test_seed_has_twenty_ingredients_and_twenty_dishes_with_aligned_mappings() -> None:
    ingredient_docs = [
        {"_id": f"seed:{name}", "name": name, "group": group, "kcal_per_unit": kcal, "unit": unit}
        for name, group, kcal, unit in SEED_INGREDIENTS
    ]
    dishes, mappings = build_dish_documents(ingredient_docs)
    assert len(ingredient_docs) == 20
    assert len(dishes) == len(mappings) == 20
    for dish, mapping in zip(dishes, mappings):
        assert dish["ingredient_ids_str"] == mapping["ingredient_ids_str"]
        assert dish["portions_str"] == mapping["portions_str"]
        assert len(dish["ingredient_ids"]) == len(dish["portions_str"].split("/"))


def test_derived_fields_deduplicate_ingredients_and_keep_first_portion() -> None:
    ingredients = [
        {"ingredient_id": "i1", "portion": "100g"},
        {"ingredient_id": "i2", "portion": "1 unidad"},
        {"ingredient_id": "i1", "portion": "30g"},
    ]
    assert derived_ingredient_fields(ingredients) == (["i1", "i2"], "i1 i2", "100g/1 unidad")
