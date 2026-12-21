"""Checks that the dataset and the rules fit together."""

import json
from pathlib import Path

from app import rules
from app.models import Dish, Restaurant, User

DATA_DIR = Path(__file__).parent.parent / "data"


def read(filename):
    return json.loads((DATA_DIR / filename).read_text(encoding="utf-8"))


RESTAURANTS = {row["id"]: Restaurant(**row) for row in read("restaurants.json")}
DISHES = [Dish(**row) for row in read("dishes.json")]


def test_dataset_is_complete():
    assert len(RESTAURANTS) == 120
    assert len(DISHES) == 3000
    assert all(dish.restaurant_id in RESTAURANTS for dish in DISHES)


def test_rules_know_every_value_in_the_dataset():
    assert {tag for dish in DISHES for tag in dish.allergens} <= rules.ALLERGENS
    assert {dish.veg_type for dish in DISHES} == {"veg", "egg", "nonveg"}


def test_every_restaurant_is_near_its_city_centre():
    for restaurant in RESTAURANTS.values():
        centre = rules.CITY_CENTRES[restaurant.city]
        assert rules.distance_km(restaurant.lat, restaurant.lng, *centre) < 15


def test_example_request_can_be_met():
    """Spicy, under ₹300, within 30 minutes, vegetarian and no peanuts, in Bengaluru."""
    lat, lng = rules.CITY_CENTRES["Bengaluru"]
    user = User(diet="veg", allergens=["peanut"], city="Bengaluru", lat=lat, lng=lng)
    matches = [
        dish
        for dish in DISHES
        if dish.spice_level >= 3
        and dish.price < 300
        and rules.dish_problem(dish, user) is None
        and rules.restaurant_problem(RESTAURANTS[dish.restaurant_id], user) is None
        and rules.delivery_minutes(dish.prep_minutes, RESTAURANTS[dish.restaurant_id], user) <= 30
    ]
    assert matches


def test_soy_allergy_rules_out_every_chinese_dish():
    user = User(diet="nonveg", allergens=["soy"])
    chinese = [d for d in DISHES if RESTAURANTS[d.restaurant_id].cuisine == "Chinese"]
    assert all(rules.dish_problem(dish, user) for dish in chinese)
