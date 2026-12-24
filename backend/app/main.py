from fastapi import FastAPI

from app.models.employee import Employee
from app.routes.auth import router as auth_router
from app.routes.users import router as users_router
from app.routes.employees import router as employees_router

from app.models.department import Department
from app.routes.departments import router as departments_router

app = FastAPI(
    title="Mini ERP Management System",
    description="An ERP system to manage employees, inventory, customers, suppliers, purchases and sales.",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(employees_router)
app.include_router(departments_router)


@app.get("/")
def home():
    return {"message": "Welcome to Mini ERP Management System"}
