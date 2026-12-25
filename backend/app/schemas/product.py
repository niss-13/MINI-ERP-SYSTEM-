from pydantic import BaseModel, Field
from decimal import Decimal


class ProductCreate(BaseModel):
    sku: str
    name: str
    description: str | None = None
    purchase_price: Decimal = Field(ge=0)
    selling_price: Decimal = Field(ge=0)
    stock_quantity: int = Field(default=0, ge=0)
    minimum_stock_level: int = Field(default=5, ge=0)
    category_id: int


class ProductResponse(BaseModel):
    id: int
    sku: str
    name: str
    description: str | None
    purchase_price: Decimal
    selling_price: Decimal
    stock_quantity: int
    minimum_stock_level: int
    category_id: int

    model_config = {"from_attributes": True}


class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    purchase_price: Decimal | None = Field(default=None, ge=0)
    selling_price: Decimal | None = Field(default=None, ge=0)
    minimum_stock_level: int | None = Field(default=None, ge=0)


class StockAdjustment(BaseModel):
    action: str
    quantity: int = Field(gt=0)
