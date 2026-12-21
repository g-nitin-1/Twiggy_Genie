"""Ordering rules.

Every cart change, order preview and order goes through these functions, whether it comes from
the web app or an MCP client. They are plain code, so nothing written in a chat message or a
restaurant description can change them.
"""

import math
from collections.abc import Iterable

from app.models import Dish, Restaurant, User

# The dataset's allergen tags, plus fish. No dish is tagged with fish, so it is matched by name.
ALLERGENS = {"dairy", "gluten", "soy", "peanut", "tree_nut", "egg", "shellfish", "fish"}

# Everyday words for those tags.
ALLERGEN_WORDS = {
    "milk": {"dairy"},
    "lactose": {"dairy"},
    "paneer": {"dairy"},
    "wheat": {"gluten"},
    "soya": {"soy"},
    "groundnut": {"peanut"},
    "nut": {"peanut", "tree_nut"},
    "cashew": {"tree_nut"},
    "almond": {"tree_nut"},
    "prawn": {"shellfish"},
    "shrimp": {"shellfish"},
    "crab": {"shellfish"},
    "seafood": {"shellfish", "fish"},
}

# The delivery point when we only know the user's city.
CITY_CENTRES = {
    "Bengaluru": (12.9716, 77.5946),
    "Chennai": (13.0827, 80.2707),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Mumbai": (19.0760, 72.8777),
    "Pune": (18.5204, 73.8567),
}

AVERAGE_SPEED_KMH = 25  # city traffic, over the straight-line distance


def normalise_allergens(words: Iterable[str]) -> list[str]:
    """Turn words like "Peanuts" or "milk" into allergen tags.

    Raises ValueError for anything we can't check, because ignoring it would be unsafe.
    """
    tags = set()
    for word in words:
        key = word.strip().lower().replace("-", " ").replace(" ", "_").removesuffix("s")
        if key in ALLERGENS:
            tags.add(key)
        elif key in ALLERGEN_WORDS:
            tags |= ALLERGEN_WORDS[key]
        else:
            known = ", ".join(sorted(ALLERGENS))
            raise ValueError(f"We can't check dishes for {word!r}. We can check: {known}.")
    return sorted(tags)


def fits_diet(dish: Dish, diet: str) -> bool:
    if diet == "veg":
        return dish.veg_type == "veg"
    if diet == "jain":
        return dish.veg_type == "veg" and dish.jain_friendly
    if diet == "eggetarian":
        return dish.veg_type in ("veg", "egg")
    return diet == "nonveg"  # an unknown diet matches nothing


def find_allergens(dish: Dish, allergens: list[str]) -> list[str]:
    """Which of these allergens the dish contains."""
    found = [allergen for allergen in allergens if allergen in dish.allergens]
    if "fish" in allergens and "fish" in dish.name.lower():
        found.append("fish")
    return found


def dish_problem(dish: Dish, user: User) -> str | None:
    """Why this user can't have this dish, or None if they can."""
    found = find_allergens(dish, user.allergens)
    if found:
        return f"{dish.name} contains {', '.join(found)}, which you're allergic to."
    if not fits_diet(dish, user.diet):
        return f"{dish.name} doesn't fit your {user.diet} diet."
    return None


def restaurant_problem(restaurant: Restaurant, user: User) -> str | None:
    """Why this restaurant can't take this user's order, or None if it can."""
    if not restaurant.is_open:
        return f"{restaurant.name} is closed right now."
    if restaurant.city != user.city:
        return f"{restaurant.name} is in {restaurant.city} and doesn't deliver to {user.city}."
    return None


def distance_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Straight-line distance between two points on Earth (haversine formula)."""
    lat1, lng1, lat2, lng2 = map(math.radians, (lat1, lng1, lat2, lng2))
    a = (
        math.sin((lat2 - lat1) / 2) ** 2
        + math.cos(lat1) * math.cos(lat2) * math.sin((lng2 - lng1) / 2) ** 2
    )
    return 2 * 6371 * math.asin(math.sqrt(a))


def delivery_minutes(prep_minutes: int, restaurant: Restaurant, user: User) -> int:
    """Prep time plus travel time from the restaurant to the user."""
    km = distance_km(restaurant.lat, restaurant.lng, user.lat, user.lng)
    return prep_minutes + math.ceil(km / AVERAGE_SPEED_KMH * 60)
