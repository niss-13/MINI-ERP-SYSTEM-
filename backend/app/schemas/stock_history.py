from pydantic import BaseModel
from datetime import datetime


class StockHistoryResponse(BaseModel):
    id: int
    product_id: int
    user_id: int
    action: str
    quantity: int
    previous_quantity: int
    new_quantity: int
    created_at: datetime

    model_config = {"from_attributes": True}
