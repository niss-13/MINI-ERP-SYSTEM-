from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.department import Department
from app.models.user import User
from app.schemas.department import (
    DepartmentCreate,
    DepartmentResponse,
    DepartmentUpdate
)
from app.core.dependencies import get_authorized_admin


router = APIRouter(
    prefix="/api/departments",
    tags=["Department Management"]
)


@router.post("/", response_model=DepartmentResponse)
def create_department(
    department_data: DepartmentCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):
    existing_department = db.query(Department).filter(
        Department.name == department_data.name
    ).first()

    if existing_department:
        raise HTTPException(
            status_code=400, detail="Department already exists")

    new_department = Department(
        name=department_data.name,
        description=department_data.description
    )

    db.add(new_department)
    db.commit()
    db.refresh(new_department)

    return new_department


@router.get(
    "/",
    response_model=list[DepartmentResponse] | DepartmentResponse,
    description="Leave department_id empty and click Execute to retrieve all departments. Enter a department_id to retrieve one specific department."
)
def get_departments(
    department_id: int | None = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):
    query = db.query(Department)

    if department_id is not None:
        department = query.filter(
            Department.id == department_id
        ).first()

        if department is None:
            raise HTTPException(
                status_code=404,
                detail="Department not found"
            )

        return department

    return query.all()


@router.patch("/{department_id}", response_model=DepartmentResponse)
def update_department(
    department_id: int,
    department_data: DepartmentUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):
    department = db.query(Department).filter(
        Department.id == department_id
    ).first()

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    update_data = department_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No information provided to update"
        )

    if "name" in update_data:
        existing_department = db.query(Department).filter(
            Department.name == update_data["name"],
            Department.id != department_id
        ).first()

        if existing_department:
            raise HTTPException(
                status_code=400,
                detail="Department name already exists"
            )

    for field, value in update_data.items():
        setattr(department, field, value)

    db.commit()
    db.refresh(department)

    return department


@router.delete("/{department_id}")
def delete_department(
    department_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):
    department = db.query(Department).filter(
        Department.id == department_id
    ).first()

    if department is None:
        raise HTTPException(
            status_code=404,
            detail="Department not found"
        )

    if department.employees:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete department with assigned employees"
        )

    db.delete(department)
    db.commit()

    return {"message": "Department deleted successfully"}
