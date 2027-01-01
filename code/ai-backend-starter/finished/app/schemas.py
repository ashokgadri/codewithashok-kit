from datetime import datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field

BIGINT_MAX = 2**63 - 1
INTEGER_MAX = 2**31 - 1


class OrderItem(BaseModel):
    sku: Annotated[str, Field(pattern=r"^[A-Za-z0-9._-]{1,64}$")]
    quantity: Annotated[int, Field(strict=True, ge=1, le=INTEGER_MAX)]
    unit_price: Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]


class OrderCreate(BaseModel):
    customer_id: Annotated[int, Field(strict=True, ge=1, le=BIGINT_MAX)]
    items: Annotated[list[OrderItem], Field(min_length=1)]


class OrderResponse(BaseModel):
    id: int
    customer_id: int
    created_at: datetime
    items: list[OrderItem]
