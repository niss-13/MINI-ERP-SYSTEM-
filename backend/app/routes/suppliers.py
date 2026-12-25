
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.supplier import Supplier
from app.schemas.supplier import (
    SupplierCreate,
    SupplierResponse,
    SupplierUpdate
)
from app.core.dependencies import check_password_change
from app.models.user import User


router = APIRouter(
    prefix="/api/suppliers",
    tags=["Supplier Management"]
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


# Create a new supplier
@router.post("/", response_model=SupplierResponse)
def create_supplier(
    supplier_data: SupplierCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Check whether the email is already registered
    if supplier_data.email:
        existing_supplier = db.query(Supplier).filter(
            Supplier.email == supplier_data.email
        ).first()

        if existing_supplier:
            raise HTTPException(
                status_code=400,
                detail="Supplier email already exists"
            )

    # Create and save the supplier
    new_supplier = Supplier(
        name=supplier_data.name,
        email=supplier_data.email,
        phone=supplier_data.phone,
        company_name=supplier_data.company_name,
        address=supplier_data.address
    )

    db.add(new_supplier)
    db.commit()
    db.refresh(new_supplier)

    return new_supplier

# Get all suppliers or one supplier by ID


@router.get("/", response_model=list[SupplierResponse] | SupplierResponse)
def get_suppliers(
    supplier_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # If an ID is provided, fetch that particular supplier
    if supplier_id is not None:
        supplier = db.query(Supplier).filter(
            Supplier.id == supplier_id
        ).first()

        if supplier is None:
            raise HTTPException(
                status_code=404,
                detail="Supplier not found"
            )

        return supplier

    # Otherwise, fetch all suppliers
    suppliers = db.query(Supplier).order_by(
        Supplier.id.desc()
    ).all()

    return suppliers


# Update an existing supplier's information
@router.patch("/{supplier_id}", response_model=SupplierResponse)
def update_supplier(
    supplier_id: int,
    supplier_data: SupplierUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Find the supplier by ID
    supplier = db.query(Supplier).filter(
        Supplier.id == supplier_id
    ).first()

    if supplier is None:
        raise HTTPException(
            status_code=404,
            detail="Supplier not found"
        )

    # Get only the fields provided in the request
    update_data = supplier_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    # Check whether the email belongs to another supplier
    if "email" in update_data and update_data["email"] is not None:
        existing_supplier = db.query(Supplier).filter(
            Supplier.email == update_data["email"],
            Supplier.id != supplier_id
        ).first()

        if existing_supplier:
            raise HTTPException(
                status_code=400,
                detail="Email already belongs to another supplier"
            )

    # Apply the provided changes
    for field, value in update_data.items():
        setattr(supplier, field, value)

    db.commit()
    db.refresh(supplier)

    return supplier

# Delete a supplier (Admin only)


@router.delete("/{supplier_id}")
def delete_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_password_change)
):
    # Only Admin can delete suppliers
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=403,
            detail="Only Admin can delete suppliers"
        )

    # Find the supplier
    supplier = db.query(Supplier).filter(
        Supplier.id == supplier_id
    ).first()

    if supplier is None:
        raise HTTPException(
            status_code=404,
            detail="Supplier not found"
        )

    # Delete the supplier
    db.delete(supplier)
    db.commit()

    return {"message": "Supplier deleted successfully"}
