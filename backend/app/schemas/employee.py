from pydantic import BaseModel, EmailStr
from datetime import date
from decimal import Decimal


class EmployeeCreate(BaseModel):
    employee_code: str
    first_name: str
    last_name: str
    email: EmailStr | None = None
    phone: str | None = None
    designation: str | None = None
    joining_date: date | None = None
    salary: Decimal | None = None
