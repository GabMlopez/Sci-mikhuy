def derived_ingredient_fields(ingredients: list[dict]) -> tuple[list[str], str, str]:
    """Build canonical unique ingredient IDs and aligned intermediate strings."""
    ordered: dict[str, str] = {}
    for ingredient in ingredients:
        ingredient_id = str(ingredient["ingredient_id"])
        ordered.setdefault(ingredient_id, ingredient["portion"])
    ids = list(ordered)
    return ids, " ".join(ids), "/".join(ordered.values())


def make_dish_document(dish: dict) -> dict:
    ingredients = dish.get("ingredients", [])
    ids, ids_string, portions_string = derived_ingredient_fields(ingredients)
    return {
        **dish,
        "ingredient_ids": ids,
        "ingredient_ids_str": ids_string,
        "portions_str": portions_string,
    }
