
from app.models import Dish, User


def normalize_allergen(value: str) -> str:
    value = value.strip().lower().replace("-", "_").replace(" ", "_")

    aliases = {
        "peanuts": "peanut",
        "tree_nuts": "tree_nut",
        "dairy": "milk",
        "gluten": "wheat",
    }

    return aliases.get(value, value)


def check_diet(dish: Dish, user: User) -> tuple[bool, str]:
    diet = user.diet.lower()

    if diet == "veg" and dish.veg_type != "veg":
        return False, "Your vegetarian preference does not allow this dish."

    if diet == "jain":
        if dish.veg_type != "veg" or not dish.jain_friendly:
            return False, "This dish is not suitable for a Jain diet."

    if diet == "eggetarian" and dish.veg_type == "nonveg":
        return False, "Your eggetarian preference does not allow meat."

    return True, "Diet preference satisfied."


def check_allergens(dish: Dish, user: User) -> tuple[bool, str]:
    user_allergens = {
        normalize_allergen(item)
        for item in user.allergens
    }

    dish_allergens = {
        normalize_allergen(item)
        for item in (dish.allergens or [])
    }

    matched = user_allergens.intersection(dish_allergens)

    if matched:
        names = ", ".join(sorted(matched))
        return False, f"This dish contains your restricted allergen(s): {names}."

    return True, "No matching allergens found."


def validate_dish_for_user(dish: Dish, user: User) -> None:
    diet_ok, diet_message = check_diet(dish, user)

    if not diet_ok:
        raise ValueError(diet_message)

    allergy_ok, allergy_message = check_allergens(dish, user)

    if not allergy_ok:
        raise ValueError(allergy_message)
