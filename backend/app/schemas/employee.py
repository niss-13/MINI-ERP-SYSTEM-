from pydantic import BaseModel, EmailStr
from datetime import date
from decimal import Decimal
from app.schemas.department import DepartmentResponse


class EmployeeCreate(BaseModel):
    user_id: int
    employee_code: str
    first_name: str
    last_name: str
    email: EmailStr | None = None
    phone: str | None = None
    designation: str | None = None
    joining_date: date | None = None
    salary: Decimal | None = None
    department_id: int | None = None


class EmployeeResponse(BaseModel):
    id: int
    employee_code: str
    first_name: str
    last_name: str
    email: EmailStr | None
    phone: str | None
    designation: str | None
    joining_date: date | None
    salary: Decimal | None
    employment_status: str
    user_id: int | None
    department_id: int | None = None

    model_config = {
        "from_attributes": True
    }


class EmployeeUpdate(BaseModel):
    first_name: str | None = None
    last_name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    designation: str | None = None
    joining_date: date | None = None
    salary: Decimal | None = None
    employment_status: str | None = None
    department_id: int | None = None


class EmployeeDepartmentResponse(EmployeeResponse):
    department: DepartmentResponse | None = None
