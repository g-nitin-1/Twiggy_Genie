# Twiggy Genie

Order food by chatting, from any AI assistant that supports MCP or from Twiggy's own web chat.

It has three parts:

- **Commerce API:** restaurants, menus, carts, orders and order status
- **MCP server:** the same actions as tools for AI assistants
- **Genie:** a web chat that orders through those tools

## Feature status

| Feature | Status |
| --- | --- |
| Dataset import: 120 restaurants and 3,000 dishes | Done |
| Ordering rules: diet, allergens, closed restaurants, delivery area and time | Done |
| Accounts and profiles | Planned |
| Commerce API | Planned |
| MCP server | Planned |
| Genie web chat | Planned |
| Evals | Planned |

## Setup

You need Python 3.12 and a Postgres database, such as a free Neon project.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env            # then put your database URL in .env
python -m scripts.seed          # creates the tables and loads the dataset
uvicorn app.main:app --reload   # http://localhost:8000/docs
```

Run the tests with `pytest`. They don't need a database.

## Project layout

| Path | What it holds |
| --- | --- |
| `app/rules.py` | The rules every order must pass |
| `app/models.py` | Database tables |
| `app/main.py` | The web app |
| `scripts/seed.py` | Loads `data/` into the database |
| `tests/` | Tests for the rules and the dataset |
