"""Create the tables and load the Twiggy dataset.

Run it with: python -m scripts.seed
It is safe to run again: existing rows are updated, not duplicated.
"""

import json
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert

from app.db import engine
from app.models import Base, Dish, Restaurant

DATA_DIR = Path(__file__).parent.parent / "data"


def load(connection, model, filename):
    """Insert or update every row in the file, then return how many rows the table has."""
    rows = json.loads((DATA_DIR / filename).read_text(encoding="utf-8"))
    statement = insert(model)
    new_values = {column.name: column for column in statement.excluded if column.name != "id"}
    statement = statement.on_conflict_do_update(index_elements=["id"], set_=new_values)
    connection.execute(statement, rows)
    return connection.scalar(select(func.count()).select_from(model))


def main():
    # One transaction: if anything fails, nothing is half-loaded.
    with engine.begin() as connection:
        Base.metadata.create_all(connection)
        restaurants = load(connection, Restaurant, "restaurants.json")
        dishes = load(connection, Dish, "dishes.json")
    print(f"Database ready: {restaurants} restaurants and {dishes} dishes.")


if __name__ == "__main__":
    main()
