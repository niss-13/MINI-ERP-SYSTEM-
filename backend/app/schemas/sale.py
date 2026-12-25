from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal


# Details required for each product in a sale
class SaleItemCreate(BaseModel):
    product_id: int
    quantity: int
    unit_price: Decimal


# Details required to create a sale
class SaleCreate(BaseModel):
    customer_id: int
    items: list[SaleItemCreate]


# Details returned for each sale item
class SaleItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal

    model_config = {"from_attributes": True}


# Details returned for a sale
class SaleResponse(BaseModel):
    id: int
    sale_number: str
    customer_id: int
    total_amount: Decimal
    status: str
    created_at: datetime
    items: list[SaleItemResponse]

    model_config = {"from_attributes": True}


# Fields allowed when updating sale status
class SaleStatusUpdate(BaseModel):
    status: str
