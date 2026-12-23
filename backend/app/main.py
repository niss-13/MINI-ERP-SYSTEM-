from fastapi import FastAPI

from app.models.employee import Employee
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router


app = FastAPI(
    title="Mini ERP Management System",
    description="An ERP system to manage employees, inventory, customers, suppliers, purchases and sales.",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(users_router)


@app.get("/")
def home():
    return {"message": "Welcome to Mini ERP Management System"}
