from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from decimal import Decimal
import uuid

from app.database.session import get_db
from app.models.purchase import Purchase
from app.models.purchase_item import PurchaseItem
from app.models.product import Product
from app.models.supplier import Supplier
from app.models.stock_history import StockHistory
from app.models.user import User
from app.schemas.purchase import (
    PurchaseCreate,
    PurchaseResponse,
    PurchaseStatusUpdate,
    PurchaseReceive
)
from app.core.dependencies import check_password_change


router = APIRouter(
    prefix="/api/purchases",
    tags=["Purchase Management"]
)


# Allow only Admin and Manager roles
def get_admin_or_manager(
    current_user: User = Depends(check_password_change)
):
    if current_user.role not in ["Admin", "Manager"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return current_user

# Create a new purchase order


@router.post("/", response_model=PurchaseResponse)
def create_purchase(
    purchase_data: PurchaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Check whether the supplier exists
    supplier = db.query(Supplier).filter(
        Supplier.id == purchase_data.supplier_id
    ).first()

    if supplier is None:
        raise HTTPException(
            status_code=404,
            detail="Supplier not found"
        )

    # A purchase must contain at least one product
    if not purchase_data.items:
        raise HTTPException(
            status_code=400,
            detail="Purchase must contain at least one product"
        )

    total_amount = Decimal("0.00")
    purchase_items = []

    # Validate each product and calculate the total
    for item in purchase_data.items:

        if item.quantity <= 0 or item.unit_price <= 0:
            raise HTTPException(
                status_code=400,
                detail="Quantity and unit price must be greater than zero"
            )

        product = db.query(Product).filter(
            Product.id == item.product_id
        ).first()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found"
            )

        subtotal = item.quantity * item.unit_price
        total_amount += subtotal

        purchase_items.append(
            PurchaseItem(
                product_id=item.product_id,
                quantity=item.quantity,
                received_quantity=0,
                unit_price=item.unit_price,
                subtotal=subtotal
            )
        )

    # Create the purchase order as Draft
    purchase = Purchase(
        purchase_number=f"PUR-{uuid.uuid4().hex[:8].upper()}",
        supplier_id=purchase_data.supplier_id,
        total_amount=total_amount,
        status="Draft",
        items=purchase_items
    )

    try:
        db.add(purchase)
        db.commit()
        db.refresh(purchase)
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to create purchase"
        )

    return purchase

# Get all purchase orders
# Get all purchases or one purchase by ID


@router.get("/", response_model=list[PurchaseResponse] | PurchaseResponse)
def get_purchases(
    purchase_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # If purchase_id is provided, return one purchase
    if purchase_id is not None:
        purchase = db.query(Purchase).filter(
            Purchase.id == purchase_id
        ).first()

        if not purchase:
            raise HTTPException(
                status_code=404,
                detail="Purchase not found"
            )

        return purchase

    # Otherwise, return all purchases
    return db.query(Purchase).order_by(
        Purchase.created_at.desc()
    ).all()

# Receive products from a supplier


@router.post("/{purchase_id}/items/{item_id}/receive")
def receive_purchase_item(
    purchase_id: int,
    item_id: int,
    receive_data: PurchaseReceive,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Find the purchase
    purchase = db.query(Purchase).filter(
        Purchase.id == purchase_id
    ).first()

    if purchase is None:
        raise HTTPException(status_code=404, detail="Purchase not found")

    # Only approved purchases can receive products
    if purchase.status not in ["Approved", "Partially Received"]:
        raise HTTPException(
            status_code=400,
            detail="Purchase must be approved before receiving products"
        )

    # Find the item belonging to this purchase
    item = db.query(PurchaseItem).filter(
        PurchaseItem.id == item_id,
        PurchaseItem.purchase_id == purchase_id
    ).first()

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Purchase item not found"
        )

    quantity = receive_data.received_quantity

    # Validate the received quantity
    if quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Received quantity must be greater than zero"
        )

    remaining_quantity = item.quantity - item.received_quantity

    if quantity > remaining_quantity:
        raise HTTPException(
            status_code=400,
            detail=f"Only {remaining_quantity} units are remaining"
        )

    # Find the product
    product = db.query(Product).filter(
        Product.id == item.product_id
    ).first()

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    # Record stock before and after receiving
    previous_quantity = product.stock_quantity
    product.stock_quantity += quantity

    # Update the received quantity
    item.received_quantity += quantity

    # Record the stock movement
    history = StockHistory(
        product_id=product.id,
        user_id=current_user.id,
        action="Purchase Received",
        quantity=quantity,
        previous_quantity=previous_quantity,
        new_quantity=product.stock_quantity
    )

    db.add(history)

    # Update purchase status based on received quantities
    all_items_received = all(
        purchase_item.received_quantity == purchase_item.quantity
        for purchase_item in purchase.items
    )

    purchase.status = (
        "Received" if all_items_received else "Partially Received"
    )

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to receive purchase items"
        )

    return {
        "message": "Products received successfully",
        "received_quantity": item.received_quantity,
        "product_stock": product.stock_quantity,
        "purchase_status": purchase.status
    }

# Update purchase status


@router.patch("/{purchase_id}/status")
def update_purchase_status(
    purchase_id: int,
    status_data: PurchaseStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Find the purchase
    purchase = db.query(Purchase).filter(
        Purchase.id == purchase_id
    ).first()

    if purchase is None:
        raise HTTPException(
            status_code=404,
            detail="Purchase not found"
        )

    new_status = status_data.status

    # Only these status changes are allowed manually
    allowed_transitions = {
        "Draft": ["Pending", "Cancelled"],
        "Pending": ["Approved", "Cancelled"]
    }

    if new_status not in allowed_transitions.get(purchase.status, []):
        raise HTTPException(
            status_code=400,
            detail=f"Cannot change status from {purchase.status} to {new_status}"
        )

    # Update the status
    purchase.status = new_status

    db.commit()
    db.refresh(purchase)

    return {
        "message": "Purchase status updated successfully",
        "purchase_id": purchase.id,
        "status": purchase.status
    }
