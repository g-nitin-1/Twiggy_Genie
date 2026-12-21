"""Tests for the ordering rules. They use plain objects, so no database is needed."""

import pytest

from app import rules
from app.models import Dish, Restaurant, User


def make_user(**changes):
    values = {"diet": "nonveg", "allergens": [], "city": "Pune", "lat": 18.5204, "lng": 73.8567}
    return User(**(values | changes))


def make_dish(**changes):
    values = {"name": "Test Dish", "veg_type": "veg", "jain_friendly": True, "allergens": []}
    return Dish(**(values | changes))


def make_restaurant(**changes):
    values = {"name": "Test Cafe", "city": "Pune", "is_open": True, "lat": 18.5204, "lng": 73.8567}
    return Restaurant(**(values | changes))


@pytest.mark.parametrize(
    "veg_type, jain_friendly, allowed_diets",
    [
        ("veg", True, {"veg", "jain", "eggetarian", "nonveg"}),
        ("veg", False, {"veg", "eggetarian", "nonveg"}),
        ("egg", False, {"eggetarian", "nonveg"}),
        ("egg", True, {"eggetarian", "nonveg"}),  # wrong data must not let egg into a Jain order
        ("nonveg", False, {"nonveg"}),
    ],
)
@pytest.mark.parametrize("diet", ["veg", "jain", "eggetarian", "nonveg"])
def test_diet(diet, veg_type, jain_friendly, allowed_diets):
    dish = make_dish(veg_type=veg_type, jain_friendly=jain_friendly)
    problem = rules.dish_problem(dish, make_user(diet=diet))
    assert (problem is None) == (diet in allowed_diets)


def test_unknown_diet_allows_nothing():
    assert rules.dish_problem(make_dish(), make_user(diet="vegan")) is not None


@pytest.mark.parametrize(
    "allergen", ["dairy", "gluten", "soy", "peanut", "tree_nut", "egg", "shellfish"]
)
def test_dish_with_the_users_allergen_is_refused(allergen):
    dish = make_dish(allergens=[allergen])
    assert allergen in rules.dish_problem(dish, make_user(allergens=[allergen]))
    assert rules.dish_problem(dish, make_user(allergens=[])) is None


def test_one_matching_allergen_is_enough():
    dish = make_dish(allergens=["gluten", "peanut"])
    assert rules.dish_problem(dish, make_user(allergens=["dairy", "peanut"])) is not None


def test_fish_is_found_by_name_because_the_dataset_has_no_fish_tag():
    fish_fry = make_dish(name="Fish Fry (Large)", veg_type="nonveg")
    assert "fish" in rules.dish_problem(fish_fry, make_user(allergens=["fish"]))


@pytest.mark.parametrize(
    "word, tags",
    [
        ("peanut", ["peanut"]),
        (" Peanuts ", ["peanut"]),
        ("tree nuts", ["tree_nut"]),
        ("tree-nut", ["tree_nut"]),
        ("Eggs", ["egg"]),
        ("milk", ["dairy"]),
        ("prawns", ["shellfish"]),
        ("nuts", ["peanut", "tree_nut"]),
    ],
)
def test_everyday_allergen_words(word, tags):
    assert rules.normalise_allergens([word]) == tags


def test_allergen_we_cannot_check_is_an_error():
    with pytest.raises(ValueError, match="sesame"):
        rules.normalise_allergens(["peanut", "sesame"])


def test_open_restaurant_in_the_same_city_can_take_the_order():
    assert rules.restaurant_problem(make_restaurant(), make_user()) is None


def test_closed_restaurant_cannot_take_orders():
    assert "closed" in rules.restaurant_problem(make_restaurant(is_open=False), make_user())


def test_restaurant_in_another_city_cannot_take_orders():
    assert "Delhi" in rules.restaurant_problem(make_restaurant(city="Delhi"), make_user())


def test_delivery_time_is_prep_plus_travel():
    next_door = make_restaurant()
    ten_km_north = make_restaurant(lat=18.5204 + 0.0899)
    assert rules.delivery_minutes(15, next_door, make_user()) == 15
    assert rules.delivery_minutes(15, ten_km_north, make_user()) == 15 + 24  # 10 km at 25 km/h
