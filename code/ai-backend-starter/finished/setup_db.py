"""Creates the two tables in the database that DATABASE_URL points to. Safe to run twice."""
import os
from pathlib import Path

import psycopg

schema = Path(__file__).parent / "db" / "schema.sql"
with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
    conn.execute(schema.read_text(encoding="utf-8"))
print("Tables are ready.")
