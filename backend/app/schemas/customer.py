from pydantic import BaseModel, EmailStr


# Fields required when creating a customer
class CustomerCreate(BaseModel):
    name: str
    email: EmailStr | None = None
    phone: str
    address: str | None = None


# Fields returned when fetching a customer
class CustomerResponse(BaseModel):
    id: int
    name: str
    email: EmailStr | None
    phone: str
    address: str | None

    model_config = {"from_attributes": True}


# Fields allowed when updating a customer
class CustomerUpdate(BaseModel):
    name: str | None = None
    email: EmailStr | None = None
    phone: str | None = None
    address: str | None = None
