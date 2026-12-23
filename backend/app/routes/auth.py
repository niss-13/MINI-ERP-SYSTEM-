from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserLogin, PasswordChange, UserProfileUpdate
from app.core.security import hash_password, verify_password, create_access_token
from fastapi import APIRouter
from app.core.dependencies import get_current_user

router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post("/login")
def login_user(user: UserLogin, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if not existing_user:
        raise HTTPException(
            status_code=401, detail="Invalid email or password")

    if not verify_password(user.password, existing_user.hashed_password):
        raise HTTPException(
            status_code=401, detail="Invalid email or password")

    if not existing_user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user")

    access_token = create_access_token(
        data={"sub": str(existing_user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "must_change_password": existing_user.must_change_password
    }


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.patch("/me")
def update_profile(
    profile_data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    update_data = profile_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No profile information provided"
        )

    for field, value in update_data.items():
        value = value.strip()

        if value is None or not value.strip():
            raise HTTPException(
                status_code=400,
                detail=f"{field} cannot be empty"
            )

        existing_user = db.query(User).filter(
            getattr(User, field) == value,
            User.id != current_user.id
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail=f"{field} already exists"
            )

        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return {
        "message": "Profile updated successfully",
        "user": {
            "id": current_user.id,
            "username": current_user.username,
            "email": current_user.email,
            "role": current_user.role,
            "is_active": current_user.is_active
        }
    }


@router.post("/change-password")
def change_password(
    passwords: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if not verify_password(
        passwords.current_password,
        current_user.hashed_password
    ):
        raise HTTPException(
            status_code=400, detail="Incorrect current password")

    current_user.hashed_password = hash_password(passwords.new_password)

    current_user.must_change_password = False

    db.commit()

    return {"message": "Password changed successfully"}
