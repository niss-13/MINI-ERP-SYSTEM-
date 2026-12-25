
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal
import uuid

from app.database.session import get_db
from app.models.sale import Sale
from app.models.sale_item import SaleItem
from app.models.product import Product
from app.models.stock_history import StockHistory
from app.models.user import User
from app.models.customer import Customer

from app.schemas.sale import (
    SaleCreate,
    SaleResponse,
    SaleStatusUpdate
)

from app.core.dependencies import check_password_change

from app.models.invoice import Invoice

router = APIRouter(
    prefix="/api/sales",
    tags=["Sales Management"]
)


# Only Admin and Manager can manage sales
def get_admin_or_manager(
    current_user: User = Depends(check_password_change)
):
    if current_user.role not in ["Admin", "Manager"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return current_user


# CREATE SALE
@router.post("/", response_model=SaleResponse)
def create_sale(
    sale_data: SaleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Check whether the customer exists
    customer = db.query(Customer).filter(
        Customer.id == sale_data.customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    if not sale_data.items:
        raise HTTPException(
            status_code=400,
            detail="Sale must contain at least one product"
        )

    total_amount = Decimal("0.00")
    sale_items = []

    try:
        # Validate products and calculate the total
        for item in sale_data.items:

            product = db.query(Product).filter(
                Product.id == item.product_id
            ).first()

            if not product:
                raise HTTPException(
                    status_code=404,
                    detail=f"Product {item.product_id} not found"
                )

            if item.quantity <= 0 or item.unit_price <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="Quantity and unit price must be positive"
                )

            subtotal = item.quantity * item.unit_price
            total_amount += subtotal

            sale_item = SaleItem(
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=subtotal
            )

            sale_items.append(sale_item)

        # Create the sale with Draft status
        new_sale = Sale(
            sale_number=f"SALE-{uuid.uuid4().hex[:8].upper()}",
            customer_id=sale_data.customer_id,
            total_amount=total_amount,
            status="Draft",
            items=sale_items
        )

        db.add(new_sale)
        db.commit()
        db.refresh(new_sale)

        return new_sale

    except Exception:
        db.rollback()
        raise


# GET ALL SALES OR ONE SALE BY ID
@router.get(
    "/",
    response_model=list[SaleResponse] | SaleResponse
)
def get_sales(
    sale_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Return one sale if sale_id is provided
    if sale_id is not None:
        sale = db.query(Sale).filter(
            Sale.id == sale_id
        ).first()

        if not sale:
            raise HTTPException(
                status_code=404,
                detail="Sale not found"
            )

        return sale

    # Otherwise, return all sales
    return db.query(Sale).order_by(
        Sale.created_at.desc()
    ).all()

# UPDATE SALE STATUS


@router.patch("/{sale_id}/status", response_model=SaleResponse)
def update_sale_status(
    sale_id: int,
    status_data: SaleStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    sale = db.query(Sale).filter(
        Sale.id == sale_id
    ).first()

    if not sale:
        raise HTTPException(
            status_code=404,
            detail="Sale not found"
        )

    new_status = status_data.status

    # Check allowed status transitions
    if sale.status == "Draft":
        allowed_statuses = ["Confirmed", "Cancelled"]
    elif sale.status == "Confirmed":
        allowed_statuses = ["Completed", "Cancelled"]
    else:
        allowed_statuses = []

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change status from {sale.status} to {new_status}"
        )

    try:
        # Confirm sale and reduce stock
        if new_status == "Confirmed":

            # First check stock availability
            for item in sale.items:
                product = db.query(Product).filter(
                    Product.id == item.product_id
                ).first()

                if product.stock_quantity < item.quantity:
                    raise HTTPException(
                        status_code=400,
                        detail=f"Insufficient stock for product {product.name}"
                    )

            # Reduce stock and record history
            for item in sale.items:
                product = db.query(Product).filter(
                    Product.id == item.product_id
                ).first()

                previous_quantity = product.stock_quantity
                product.stock_quantity -= item.quantity

                db.add(StockHistory(
                    product_id=product.id,
                    user_id=current_user.id,
                    action="Sale Confirmed",
                    quantity=item.quantity,
                    previous_quantity=previous_quantity,
                    new_quantity=product.stock_quantity
                ))

            # Generate invoice automatically
            new_invoice = Invoice(
                sale_id=sale.id,
                invoice_number=f"INV-{uuid.uuid4().hex[:8].upper()}",
                total_amount=sale.total_amount,
                payment_status="Unpaid",
                paid_amount=Decimal("0.00")
            )

            db.add(new_invoice)

        # Cancel confirmed sale and restore stock
        elif new_status == "Cancelled" and sale.status == "Confirmed":

            for item in sale.items:
                product = db.query(Product).filter(
                    Product.id == item.product_id
                ).first()

                previous_quantity = product.stock_quantity
                product.stock_quantity += item.quantity

                db.add(StockHistory(
                    product_id=product.id,
                    user_id=current_user.id,
                    action="Sale Cancelled - Stock Restored",
                    quantity=item.quantity,
                    previous_quantity=previous_quantity,
                    new_quantity=product.stock_quantity
                ))

        # Update sale status
        sale.status = new_status

        db.commit()
        db.refresh(sale)

        return sale

    except Exception:
        db.rollback()
        raise
