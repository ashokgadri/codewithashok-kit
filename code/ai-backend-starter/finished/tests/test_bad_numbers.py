"""The bug from the video: these prices returned 500 before the fix. They must return 422."""
import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize("price", ["1e999", "NaN"])
def test_unusable_number_returns_422(client: TestClient, price: str) -> None:
    # Sent as raw text because Python's JSON writer would change these values.
    body = '{"customer_id": 1, "items": [{"sku": "book", "quantity": 1, "unit_price": %s}]}' % price
    response = client.post("/orders", content=body, headers={"Content-Type": "application/json"})
    assert response.status_code == 422
