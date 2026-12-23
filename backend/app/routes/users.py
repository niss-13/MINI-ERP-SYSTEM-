from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.user import AdminUserCreate, AdminUserResponse, UserResponse
from app.core.dependencies import get_authorized_admin
from app.core.security import generate_temporary_password, hash_password

router = APIRouter(
    prefix="/api/users",
    tags=["User Management"]
)


@router.post("/", response_model=AdminUserResponse)
def create_user(
    user_data: AdminUserCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):
    existing_user = db.query(User).filter(
        (User.username == user_data.username) |
        (User.email == user_data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Username or email already exists"
        )

    if user_data.role not in ["Manager", "Employee"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid role. Only Manager and Employee roles can be created."
        )

    temporary_password = generate_temporary_password()
    hashed_password = hash_password(temporary_password)

    new_user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password,
        role=user_data.role,
        is_active=True,
        must_change_password=True
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "id": new_user.id,
        "username": new_user.username,
        "email": new_user.email,
        "role": new_user.role,
        "is_active": new_user.is_active,
        "temporary_password": temporary_password
    }


@router.get("/", response_model=list[UserResponse])
def get_users(
    is_active: bool = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):

    query = db.query(User)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    users = query.all()

    return users


@router.patch("/{user_id}/deactivate")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)

):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    if user.id == current_admin.id:
        raise HTTPException(
            status_code=400, detail="You cannot deactivate your own account")

    user.is_active = False
    db.commit()
    db.refresh(user)

    return {
        "message": "User deactivated successfully"
    }


@router.patch("/{user_id}/activate")
def activate_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = True
    db.commit()
    db.refresh(user)

    return {
        "message": "User activated successfully"
    }
