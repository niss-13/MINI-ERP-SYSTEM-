from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.user import User
from app.core.security import verify_access_token

oauth2_scheme = HTTPBearer()


def get_current_user(
        credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme),
        db: Session = Depends(get_db)
):
    token = credentials.credentials

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user_id = payload.get("sub")

    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    user = db.query(User).filter(User.id == int(user_id)).first()

    if user is None:
        raise HTTPException(status_code=401, detail="User not found")

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user")

    return user


def check_password_change(
        current_user: User = Depends(get_current_user)
):
    if current_user.must_change_password:
        raise HTTPException(
            status_code=403, detail="You must change your password before accessing this resource")

    return current_user


def get_authorized_admin(
        current_user: User = Depends(check_password_change)

):
    if current_user.role != "Admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    return current_user


def get_authorized_manager(
        current_user: User = Depends(check_password_change)
):
    if current_user.role != "Manager":
        raise HTTPException(status_code=403, detail="Manager access required")

    return current_user


def get_authorized_employee(
    current_user: User = Depends(check_password_change)
):
    if current_user.role != "Employee":
        raise HTTPException(status_code=403, detail="Employee access required")

    return current_user


def get_admin_or_manager(
    current_user: User = Depends(check_password_change)
):
    # Allow only Admin and Manager roles
    if current_user.role not in ["Admin", "Manager"]:
        raise HTTPException(
            status_code=403,
            detail="Admin or Manager access required"
        )

    return current_user
