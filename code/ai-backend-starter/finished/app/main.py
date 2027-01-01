from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Path, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from psycopg.rows import DictRow

from app.database import get_connection
from app.schemas import BIGINT_MAX, OrderCreate, OrderItem, OrderResponse

app = FastAPI(title="Orders API")


@app.exception_handler(RequestValidationError)
def invalid_request(request: Request, exc: RequestValidationError) -> JSONResponse:
    # Leave out the rejected value: NaN and Infinity cannot be written as JSON.
    errors = [{key: error[key] for key in ("type", "loc", "msg")} for error in exc.errors()]
    return JSONResponse({"detail": jsonable_encoder(errors)}, status_code=422)


Connection = Annotated[psycopg.Connection[DictRow], Depends(get_connection)]
OrderId = Annotated[int, Path(ge=1, le=BIGINT_MAX)]


class OrderNotFoundError(Exception):
    """Raised when no order has the requested id."""


def insert_order(conn: psycopg.Connection[DictRow], order: OrderCreate) -> int:
    row = conn.execute(
        "INSERT INTO orders (customer_id) VALUES (%s) RETURNING id",
        (order.customer_id,),
    ).fetchone()
    assert row is not None  # INSERT ... RETURNING always yields a row
    order_id: int = row["id"]
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO order_items (order_id, line_number, sku, quantity, unit_price)"
            " VALUES (%s, %s, %s, %s, %s)",
            [
                (order_id, line_number, item.sku, item.quantity, item.unit_price)
                for line_number, item in enumerate(order.items, start=1)
            ],
        )
    return order_id


def fetch_order(conn: psycopg.Connection[DictRow], order_id: int) -> OrderResponse:
    order = conn.execute(
        "SELECT id, customer_id, created_at FROM orders WHERE id = %s", (order_id,)
    ).fetchone()
    if order is None:
        raise OrderNotFoundError(order_id)
    items = conn.execute(
        "SELECT sku, quantity, unit_price FROM order_items"
        " WHERE order_id = %s ORDER BY line_number",
        (order_id,),
    ).fetchall()
    return OrderResponse(**order, items=[OrderItem(**item) for item in items])


@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(order: OrderCreate, conn: Connection) -> OrderResponse:
    # The transaction block commits before the response is sent.
    with conn.transaction():
        return fetch_order(conn, insert_order(conn, order))


@app.get("/orders/{order_id}", response_model=OrderResponse)
def get_order(order_id: OrderId, conn: Connection) -> OrderResponse:
    try:
        return fetch_order(conn, order_id)
    except OrderNotFoundError as exc:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Order not found") from exc
