"""Independent check of the finished orders API. Not written by the agents it checks.

Usage, from the starter or finished folder with DATABASE_URL set:
    Windows:       .venv\\Scripts\\python ..\\check_api.py
    Mac or Linux:  .venv/bin/python ../check_api.py
It adds a test order, so use a database you can throw away.
Prints one line per check and exits 1 if any fails.
"""
import importlib
import json
import sys

sys.path.insert(0, ".")

from fastapi.testclient import TestClient

target = sys.argv[1] if len(sys.argv) > 1 else "app.main:app"
module, name = target.split(":")
app = getattr(importlib.import_module(module), name)

failures = 0


def check(label: str, got: object, want: object) -> None:
    global failures
    ok = got in want if isinstance(want, tuple) else got == want
    failures += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {label}: got {got}, expected {want}")


def order(**item: object) -> dict:
    base = {"sku": "sku_book_01", "quantity": 2, "unit_price": "12.50"}
    return {"customer_id": customer, "items": [{**base, **item}]}


with TestClient(app, raise_server_exceptions=False) as client:
    schema = client.get("/openapi.json").json()["components"]["schemas"]
    types = [
        p["type"]
        for s in schema.values()
        for k, p in s.get("properties", {}).items()
        if k == "customer_id" and "type" in p
    ]
    customer = 101 if types and types[0] == "integer" else "cust_101"

    made = client.post("/orders", json=order())
    check("create order", made.status_code, 201)
    if made.status_code == 201:
        body = made.json()
        order_id = body.get("id", body.get("order_id"))
        read = client.get(f"/orders/{order_id}")
        check("read it back", read.status_code, 200)
        check("same item stored", read.json()["items"][0]["sku"], "sku_book_01")
    check("missing order", client.get("/orders/999999999").status_code, (404, 422))
    check("no items", client.post("/orders", json={"customer_id": customer, "items": []}).status_code, 422)
    check("zero quantity", client.post("/orders", json=order(quantity=0)).status_code, 422)
    check("negative price", client.post("/orders", json=order(unit_price="-1")).status_code, 422)
    check("huge quantity", client.post("/orders", json=order(quantity=3_000_000_000)).status_code, 422)
    check("huge price", client.post("/orders", json=order(unit_price="99999999999.00")).status_code, 422)
    check("huge order id", client.get("/orders/99999999999999999999").status_code, (404, 422))
    check("NUL in SKU", client.post("/orders", json=order(sku="a\u0000b")).status_code, 422)

    # Raw JSON numbers that the reviewer flagged. A 500 here is the finding, reproduced.
    for value in ("1e999", "NaN"):
        raw = '{"customer_id": %s, "items": [{"sku": "sku_book_01", "quantity": 1, "unit_price": %s}]}' % (
            json.dumps(customer), value)
        answer = client.post("/orders", content=raw, headers={"Content-Type": "application/json"})
        check(f"unquoted price {value}", answer.status_code, 422)

print(f"{failures} failed")
sys.exit(1 if failures else 0)
