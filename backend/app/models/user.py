from sqlalchemy.sql import func
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from app.database.session import Base
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, nullable=False, index=True)
    email = Column(String, unique=True, nullable=False, index=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="Employee", nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    must_change_password = Column(Boolean, default=True, nullable=False)
    employee = relationship("Employee", back_populates="user", uselist=False)
