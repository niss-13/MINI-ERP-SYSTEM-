from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.session import get_db
from app.models.employee import Employee
from app.models.product import Product
from app.models.customer import Customer
from app.models.supplier import Supplier
from app.models.purchase import Purchase
from app.models.sale import Sale
from app.models.user import User

from app.schemas.dashboard import DashboardSummary, EmployeeDashboardSummary
from app.core.dependencies import check_password_change

from fastapi import HTTPException

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)


@router.get(
    "/summary",
    response_model=DashboardSummary | EmployeeDashboardSummary
)
def get_dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(check_password_change)
):

    # Employee receives a limited dashboard
    if current_user.role == "Employee":

        # Find the employee record linked to this login account
        employee = db.query(Employee).filter(
            Employee.user_id == current_user.id
        ).first()

        if employee is None:
            raise HTTPException(
                status_code=404,
                detail="Employee profile not found"
            )

        # Count total products
        total_products = db.query(func.count(Product.id)).scalar()

        # Count products with low stock
        low_stock_products = db.query(func.count(Product.id)).filter(
            Product.stock_quantity <= Product.minimum_stock_level
        ).scalar()

        return {
            "employee_code": employee.employee_code,
            "first_name": employee.first_name,
            "last_name": employee.last_name,
            "designation": employee.designation,
            "total_products": total_products,
            "low_stock_products": low_stock_products
        }

    # Only Admin and Manager can access the full dashboard
    if current_user.role not in ["Admin", "Manager"]:
        raise HTTPException(
            status_code=403,
            detail="Dashboard access denied"
        )

    # Count records in each module
    total_employees = db.query(func.count(Employee.id)).scalar()
    total_products = db.query(func.count(Product.id)).scalar()
    total_customers = db.query(func.count(Customer.id)).scalar()
    total_suppliers = db.query(func.count(Supplier.id)).scalar()
    total_purchases = db.query(func.count(Purchase.id)).scalar()
    total_sales = db.query(func.count(Sale.id)).scalar()

    # Count low-stock products
    low_stock_products = db.query(func.count(Product.id)).filter(
        Product.stock_quantity <= Product.minimum_stock_level
    ).scalar()

    # Calculate total purchase and sales values
    total_purchase_value = db.query(
        func.coalesce(func.sum(Purchase.total_amount), 0)
    ).scalar()

    total_sales_value = db.query(
        func.coalesce(func.sum(Sale.total_amount), 0)
    ).scalar()

    return {
        "total_employees": total_employees,
        "total_products": total_products,
        "total_customers": total_customers,
        "total_suppliers": total_suppliers,
        "total_purchases": total_purchases,
        "total_sales": total_sales,
        "low_stock_products": low_stock_products,
        "total_purchase_value": total_purchase_value,
        "total_sales_value": total_sales_value
    }
