from fastapi import FastAPI

app = FastAPI(
    title="Mini ERP Management System",
    description="An ERP system to manage employees, inventory, customers, suppliers, purchases and sales.",
    version="1.0.0"
)

@app.get("/")
def home():
    return {"message": "Welcome to Mini ERP Management System"}