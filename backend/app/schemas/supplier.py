
from pydantic import BaseModel, EmailStr


# Fields required when creating a supplier
class SupplierCreate(BaseModel):
    name: str
    email: EmailStr | None = None
    phone: str
    company_name: str | None = None
    address: str | None = None


# Fields returned when fetching a supplier
class SupplierResponse(BaseModel):
    id: int
    name: str
    email: EmailStr | None
    phone: str
    company_name: str | None
    address: str | None

    model_config = {"from_attributes": True}


# Fields allowed when updating a supplier
class SupplierUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    company_name: str | None = None
    address: str | None = None
