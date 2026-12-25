from pydantic import BaseModel
from datetime import datetime
from decimal import Decimal


# Fields required for each product in a purchase
class PurchaseItemCreate(BaseModel):
    product_id: int
    quantity: int
    unit_price: Decimal


# Fields required to create a purchase
class PurchaseCreate(BaseModel):
    supplier_id: int
    items: list[PurchaseItemCreate]


# Details returned for each purchase item
class PurchaseItemResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    unit_price: Decimal
    subtotal: Decimal
    received_quantity: int

    model_config = {"from_attributes": True}


# Details returned for a purchase
class PurchaseResponse(BaseModel):
    id: int
    purchase_number: str
    supplier_id: int
    total_amount: Decimal
    status: str
    created_at: datetime
    items: list[PurchaseItemResponse]

    model_config = {"from_attributes": True}


# Fields allowed when updating purchase status
class PurchaseStatusUpdate(BaseModel):
    status: str

# Quantity of products received from the supplier


class PurchaseReceive(BaseModel):
    received_quantity: int
