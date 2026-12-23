from app.database.session import SessionLocal
from app.models.user import User
from app.core.security import hash_password
from app.core.config import ADMIN_USERNAME, ADMIN_EMAIL, ADMIN_PASSWORD
from app.models.employee import Employee

if not ADMIN_USERNAME or not ADMIN_EMAIL or not ADMIN_PASSWORD:
    raise ValueError("Admin credentials are missing from .env")

db = SessionLocal()

try:
    existing_admin = db.query(User).filter(
        User.role == "Admin"
    ).first()

    if existing_admin:
        print("An Admin account already exists.")
    else:
        hashed_password = hash_password(ADMIN_PASSWORD)

        admin = User(
            username=ADMIN_USERNAME,
            email=ADMIN_EMAIL,
            hashed_password=hashed_password,
            role="Admin",
            is_active=True,
            must_change_password=True
        )

        db.add(admin)
        db.commit()

        print("Admin created successfully")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
