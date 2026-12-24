from pydantic import BaseModel


class CategotyCreate(BaseModel):
    name: str
    description: str | None = None


class CategoryResponse(BaseModel):
    id: int
    name: str
    description: str | None

    model_config = {"from_attributes": True}


class CategoryUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
