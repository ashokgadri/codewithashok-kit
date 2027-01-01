import os
from collections.abc import Iterator

import psycopg
from psycopg.rows import DictRow, dict_row


def get_connection() -> Iterator[psycopg.Connection[DictRow]]:
    """Yield one connection per request and close it afterwards."""
    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        yield conn
