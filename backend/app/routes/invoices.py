from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.invoice import Invoice
from app.models.sale import Sale
from app.models.customer import Customer
from app.models.product import Product
from app.models.user import User

from app.schemas.invoice import InvoiceResponse, InvoicePaymentUpdate
from app.core.dependencies import check_password_change


router = APIRouter(
    prefix="/api/invoices",
    tags=["Invoice Management"]
)


# Only Admin and Manager can access invoices
def get_admin_or_manager(
    current_user: User = Depends(check_password_change)
):
    if current_user.role not in ["Admin", "Manager"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return current_user


# GET ALL INVOICES OR ONE INVOICE BY ID
@router.get("/", response_model=list[InvoiceResponse] | InvoiceResponse)
def get_invoices(
    invoice_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Fetch one invoice or all invoices
    if invoice_id is not None:
        invoices = db.query(Invoice).filter(
            Invoice.id == invoice_id
        ).all()
    else:
        invoices = db.query(Invoice).order_by(
            Invoice.id.desc()
        ).all()

    if invoice_id is not None and not invoices:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    result = []

    # Add customer and product details to every invoice
    for invoice in invoices:
        sale = db.query(Sale).filter(
            Sale.id == invoice.sale_id
        ).first()

        customer = db.query(Customer).filter(
            Customer.id == sale.customer_id
        ).first()

        items = []

        for sale_item in sale.items:
            product = db.query(Product).filter(
                Product.id == sale_item.product_id
            ).first()

            items.append({
                "product_id": product.id,
                "product_name": product.name,
                "quantity": sale_item.quantity,
                "unit_price": sale_item.unit_price,
                "subtotal": sale_item.subtotal
            })

        result.append({
            "id": invoice.id,
            "sale_id": invoice.sale_id,
            "invoice_number": invoice.invoice_number,
            "invoice_date": invoice.invoice_date,
            "total_amount": invoice.total_amount,
            "payment_status": invoice.payment_status,
            "paid_amount": invoice.paid_amount,
            "customer": {
                "customer_id": customer.id,
                "customer_name": customer.name,
                "email": customer.email,
                "phone": customer.phone
            },
            "items": items
        })

    # Return one invoice or all invoices
    if invoice_id is not None:
        return result[0]

    return result

# UPDATE INVOICE PAYMENT


@router.patch("/{invoice_id}/payment")
def update_invoice_payment(
    invoice_id: int,
    payment_data: InvoicePaymentUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Find the invoice
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id
    ).first()

    if not invoice:
        raise HTTPException(
            status_code=404,
            detail="Invoice not found"
        )

    # Payment amount must be positive
    if payment_data.amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Payment amount must be greater than zero"
        )

    # Calculate the remaining balance
    remaining_amount = invoice.total_amount - invoice.paid_amount

    # Prevent overpayment
    if payment_data.amount > remaining_amount:
        raise HTTPException(
            status_code=400,
            detail=f"Payment exceeds remaining balance of {remaining_amount}"
        )

    # Add the new payment to the existing paid amount
    invoice.paid_amount += payment_data.amount

    # Update payment status automatically
    if invoice.paid_amount == invoice.total_amount:
        invoice.payment_status = "Paid"
    else:
        invoice.payment_status = "Partially Paid"

    db.commit()
    db.refresh(invoice)

    return {
        "message": "Payment recorded successfully",
        "invoice_number": invoice.invoice_number,
        "total_amount": invoice.total_amount,
        "paid_amount": invoice.paid_amount,
        "remaining_amount": invoice.total_amount - invoice.paid_amount,
        "payment_status": invoice.payment_status
    }
