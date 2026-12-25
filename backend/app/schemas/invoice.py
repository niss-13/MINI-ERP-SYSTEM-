from pydantic import BaseModel
from datetime import date
from decimal import Decimal


# Details of each product on the invoice
class InvoiceItemResponse(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


# Customer details displayed on the invoice
class InvoiceCustomerResponse(BaseModel):
    customer_id: int
    customer_name: str
    email: str | None
    phone: str


# Main invoice response
class InvoiceResponse(BaseModel):
    id: int
    sale_id: int
    invoice_number: str
    invoice_date: date
    total_amount: Decimal
    payment_status: str
    paid_amount: Decimal

    customer: InvoiceCustomerResponse
    items: list[InvoiceItemResponse]

# Request body for recording an invoice payment


class InvoicePaymentUpdate(BaseModel):
    amount: Decimal
