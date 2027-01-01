import os
import secrets
from collections.abc import Callable, Iterator
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient
from httpx import Response
from psycopg.rows import DictRow, dict_row

from app.main import app

PostOrder = Callable[[dict[str, Any]], Response]


@pytest.fixture
def db() -> Iterator[psycopg.Connection[DictRow]]:
    """A connection separate from the ones the application opens."""
    with psycopg.connect(
        os.environ["DATABASE_URL"], row_factory=dict_row, autocommit=True
    ) as conn:
        yield conn


@pytest.fixture
def client() -> Iterator[TestClient]:
    # Unhandled errors come back as 500, so a test reports the status it got.
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def delete_orders(conn: psycopg.Connection[DictRow], order_ids: list[int]) -> None:
    with conn.transaction():
        conn.execute("DELETE FROM order_items WHERE order_id = ANY(%s)", (order_ids,))
        conn.execute("DELETE FROM orders WHERE id = ANY(%s)", (order_ids,))


@pytest.fixture
def customer_id(db: psycopg.Connection[DictRow]) -> Iterator[int]:
    """A customer id no existing order uses; its orders are deleted afterwards."""
    candidate = secrets.randbelow(2**62) + 1
    query = "SELECT id FROM orders WHERE customer_id = %s"
    assert db.execute(query, (candidate,)).fetchall() == []
    yield candidate
    delete_orders(db, [row["id"] for row in db.execute(query, (candidate,))])


@pytest.fixture
def post_order(
    client: TestClient, db: psycopg.Connection[DictRow]
) -> Iterator[PostOrder]:
    """POST an order and delete it afterwards if it was created."""
    created_ids: list[int] = []

    def post(payload: dict[str, Any]) -> Response:
        response = client.post("/orders", json=payload)
        if response.status_code == 201:
            created_ids.append(response.json()["id"])
        return response

    yield post
    delete_orders(db, created_ids)
