import os
from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg.rows import DictRow, dict_row

from app.database import get_connection
from app.main import app, create_order
from app.schemas import OrderCreate, OrderItem
from tests.conftest import PostOrder, delete_orders

BIGINT_MAX = 9223372036854775807
INTEGER_MAX = 2147483647

Db = psycopg.Connection[DictRow]


def item(**changes: Any) -> dict[str, Any]:
    return {"sku": "ABC-1", "quantity": 2, "unit_price": "19.99"} | changes


def without(field: str) -> dict[str, Any]:
    return {key: value for key, value in item().items() if key != field}


def count_orders(db: Db, customer_id: int) -> int:
    row = db.execute(
        "SELECT count(*) AS n FROM orders WHERE customer_id = %s", (customer_id,)
    ).fetchone()
    assert row is not None
    return row["n"]


# Normal use


def test_create_then_read_back(
    client: TestClient, post_order: PostOrder, customer_id: int
) -> None:
    items = [
        item(sku="ZZZ-9", quantity=3, unit_price="0.10"),
        item(sku="AAA.1", quantity=1, unit_price="19.99"),
        item(sku="ZZZ-9", quantity=5, unit_price="0.00"),
        item(sku="m_5", quantity=2, unit_price="99999999.99"),
    ]

    created = post_order({"customer_id": customer_id, "items": items})

    assert created.status_code == 201
    body = created.json()
    assert set(body) == {"id", "customer_id", "created_at", "items"}
    assert body["customer_id"] == customer_id
    assert body["items"] == items  # exact price strings, in the order sent
    created_at = datetime.fromisoformat(body["created_at"])
    assert created_at.utcoffset() is not None
    assert abs(datetime.now(created_at.tzinfo) - created_at) < timedelta(minutes=5)

    fetched = client.get(f"/orders/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json() == body


def test_each_order_returns_only_its_own_items(
    client: TestClient, post_order: PostOrder, customer_id: int
) -> None:
    first = post_order({"customer_id": customer_id, "items": [item(sku="ONE")]}).json()
    second = post_order({"customer_id": customer_id, "items": [item(sku="TWO")]}).json()

    assert first["id"] != second["id"]
    for order, sku in ((first, "ONE"), (second, "TWO")):
        fetched = client.get(f"/orders/{order['id']}").json()
        assert [line["sku"] for line in fetched["items"]] == [sku]


def test_largest_allowed_values_are_accepted(
    client: TestClient, post_order: PostOrder
) -> None:
    big = item(sku="a" * 64, quantity=INTEGER_MAX, unit_price="99999999.99")

    created = post_order({"customer_id": BIGINT_MAX, "items": [big]})

    assert created.status_code == 201
    fetched = client.get(f"/orders/{created.json()['id']}").json()
    assert fetched["customer_id"] == BIGINT_MAX
    assert fetched["items"] == [big]


def test_price_is_stored_exactly_at_two_decimals(
    post_order: PostOrder, db: Db, customer_id: int
) -> None:
    created = post_order(
        {"customer_id": customer_id, "items": [item(unit_price="5")]}
    ).json()

    assert created["items"][0]["unit_price"] == "5.00"
    row = db.execute(
        "SELECT unit_price FROM order_items WHERE order_id = %s", (created["id"],)
    ).fetchone()
    assert row is not None
    assert str(row["unit_price"]) == "5.00"


# Missing records


def test_missing_order_returns_404(
    client: TestClient, post_order: PostOrder, db: Db, customer_id: int
) -> None:
    order_id = post_order({"customer_id": customer_id, "items": [item()]}).json()["id"]
    delete_orders(db, [order_id])

    response = client.get(f"/orders/{order_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": "Order not found"}


# Invalid input


@pytest.mark.parametrize(
    "items",
    [
        pytest.param([], id="empty-items"),
        pytest.param(None, id="null-items"),
        pytest.param([item(sku="")], id="empty-sku"),
        pytest.param([item(sku="a" * 65)], id="sku-too-long"),
        pytest.param([item(sku="ABC 1")], id="sku-with-space"),
        pytest.param([item(sku="ABC-1\n")], id="sku-trailing-newline"),
        pytest.param([item(sku="\u00c4BC")], id="sku-non-ascii"),
        pytest.param([without("sku")], id="missing-sku"),
        pytest.param([item(quantity=0)], id="zero-quantity"),
        pytest.param([item(quantity=-1)], id="negative-quantity"),
        pytest.param([item(quantity=1.5)], id="fractional-quantity"),
        pytest.param([item(quantity=INTEGER_MAX + 1)], id="quantity-too-large"),
        pytest.param([without("quantity")], id="missing-quantity"),
        pytest.param([item(unit_price="-0.01")], id="negative-price"),
        pytest.param([item(unit_price="1.999")], id="three-decimal-price"),
        pytest.param([item(unit_price="100000000.00")], id="price-too-large"),
        pytest.param([item(unit_price="1e9")], id="exponent-price-too-large"),
        pytest.param([item(unit_price="NaN")], id="nan-price"),
        pytest.param([item(unit_price="Infinity")], id="infinite-price"),
        pytest.param([item(unit_price="abc")], id="text-price"),
        pytest.param([without("unit_price")], id="missing-price"),
        pytest.param([item(), item(quantity=0)], id="second-item-invalid"),
    ],
)
def test_invalid_items_return_422(
    post_order: PostOrder, db: Db, customer_id: int, items: Any
) -> None:
    response = post_order({"customer_id": customer_id, "items": items})

    assert response.status_code == 422, response.text
    assert count_orders(db, customer_id) == 0


# The plan allows 10 digits with 2 decimals, so 8 integer digits is the limit
# however the price is written.
@pytest.mark.parametrize("price", ["100000000", "9999999999", "100000000.0", 100000000])
def test_price_over_eight_integer_digits_returns_422(
    post_order: PostOrder, db: Db, customer_id: int, price: str | int
) -> None:
    response = post_order(
        {"customer_id": customer_id, "items": [item(unit_price=price)]}
    )

    assert response.status_code == 422, response.text
    assert count_orders(db, customer_id) == 0


@pytest.mark.parametrize(
    "payload",
    [
        pytest.param({"customer_id": 0, "items": [item()]}, id="zero"),
        pytest.param({"customer_id": -1, "items": [item()]}, id="negative"),
        pytest.param({"customer_id": BIGINT_MAX + 1, "items": [item()]}, id="too-large"),
        pytest.param({"customer_id": "abc", "items": [item()]}, id="text"),
        pytest.param({"customer_id": None, "items": [item()]}, id="null"),
        pytest.param({"items": [item()]}, id="missing"),
    ],
)
def test_invalid_customer_id_returns_422(
    post_order: PostOrder, payload: dict[str, Any]
) -> None:
    assert post_order(payload).status_code == 422


@pytest.mark.parametrize("order_id", ["0", "-1", "abc", "1.5", str(BIGINT_MAX + 1)])
def test_invalid_path_id_returns_422(client: TestClient, order_id: str) -> None:
    assert client.get(f"/orders/{order_id}").status_code == 422


# Transactions


def test_failed_item_insert_leaves_no_order(db: Db, customer_id: int) -> None:
    # Validation stops bad items at the HTTP layer, so skip it here and let
    # PostgreSQL reject the second item after the order and first item go in.
    good = OrderItem(sku="GOOD", quantity=1, unit_price=Decimal("1.00"))
    bad = OrderItem.model_construct(sku="BAD", quantity=0, unit_price=Decimal("1.00"))
    order = OrderCreate.model_construct(customer_id=customer_id, items=[good, bad])

    with psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) as conn:
        with pytest.raises(psycopg.errors.CheckViolation):
            create_order(order, conn)

    assert count_orders(db, customer_id) == 0


def test_order_is_committed_before_request_connection_closes(
    client: TestClient, post_order: PostOrder, db: Db, customer_id: int
) -> None:
    # Closing a psycopg connection block also commits. Holding the request's
    # connection open shows that the endpoint itself committed.
    with psycopg.connect(
        os.environ["DATABASE_URL"], row_factory=dict_row
    ) as request_conn:
        app.dependency_overrides[get_connection] = lambda: request_conn
        order_id = post_order({"customer_id": customer_id, "items": [item()]}).json()[
            "id"
        ]

        rows = db.execute(
            "SELECT o.customer_id, i.sku FROM orders o"
            " JOIN order_items i ON i.order_id = o.id WHERE o.id = %s",
            (order_id,),
        ).fetchall()

    assert rows == [{"customer_id": customer_id, "sku": "ABC-1"}]
