
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.customer import Customer
from app.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    CustomerUpdate
)
from app.core.dependencies import check_password_change
from app.models.user import User


router = APIRouter(
    prefix="/api/customers",
    tags=["Customer Management"]
)


# Allow only Admin and Manager roles to access customer management
def get_admin_or_manager(
    current_user: User = Depends(check_password_change)
):
    if current_user.role not in ["Admin", "Manager"]:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return current_user


# Create a new customer
@router.post("/", response_model=CustomerResponse)
def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Check whether the email is already registered
    if customer_data.email:
        existing_customer = db.query(Customer).filter(
            Customer.email == customer_data.email
        ).first()

        if existing_customer:
            raise HTTPException(
                status_code=400,
                detail="Customer email already exists"
            )

    # Create the customer record
    new_customer = Customer(
        name=customer_data.name,
        email=customer_data.email,
        phone=customer_data.phone,
        address=customer_data.address
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return new_customer

# Get all customers

# Get all customers or one customer by ID


@router.get("/", response_model=list[CustomerResponse] | CustomerResponse)
def get_customers(
    customer_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # If an ID is provided, fetch that particular customer
    if customer_id is not None:
        customer = db.query(Customer).filter(
            Customer.id == customer_id
        ).first()

        if customer is None:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

        return customer

    # If no ID is provided, fetch all customers
    customers = db.query(Customer).order_by(
        Customer.id.desc()
    ).all()

    return customers


# Update an existing customer's information
@router.patch("/{customer_id}", response_model=CustomerResponse)
def update_customer(
    customer_id: int,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Find the customer that needs updating
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Get only the fields sent in the request
    update_data = customer_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update"
        )

    # Check whether the new email belongs to another customer
    if "email" in update_data and update_data["email"] is not None:
        existing_customer = db.query(Customer).filter(
            Customer.email == update_data["email"],
            Customer.id != customer_id
        ).first()

        if existing_customer:
            raise HTTPException(
                status_code=400,
                detail="Email already belongs to another customer"
            )

    # Apply the provided changes
    for field, value in update_data.items():
        setattr(customer, field, value)

    db.commit()
    db.refresh(customer)

    return customer


# Delete a customer (Admin only)
@router.delete("/{customer_id}")
def delete_customer(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(check_password_change)
):
    # Only Admin can delete customers
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=403,
            detail="Only Admin can delete customers"
        )

    # Find the customer
    customer = db.query(Customer).filter(
        Customer.id == customer_id
    ).first()

    if customer is None:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    # Delete the customer
    db.delete(customer)
    db.commit()

    return {"message": "Customer deleted successfully"}
