"""The database connection."""

from sqlalchemy import create_engine

from app.config import settings

# Neon pauses idle databases and drops their connections, so test each one before using it.
engine = create_engine(settings.database_url, pool_pre_ping=True)
