from pydantic import BaseModel
from decimal import Decimal


class DashboardSummary(BaseModel):

    # Total records in each module
    total_employees: int
    total_products: int
    total_customers: int
    total_suppliers: int
    total_purchases: int
    total_sales: int

    # Inventory alert count
    low_stock_products: int

    # Total purchase and sales values
    total_purchase_value: Decimal
    total_sales_value: Decimal


class EmployeeDashboardSummary(BaseModel):

    # Basic employee information
    employee_code: str
    first_name: str
    last_name: str
    designation: str | None

    # Inventory information employees can access
    total_products: int
    low_stock_products: int
