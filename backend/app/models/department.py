from sqlalchemy import Column, Integer, String
from app.database.session import Base
from sqlalchemy.orm import relationship


class Department(Base):
    __tablename__ = "departments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)
    employees = relationship("Employee", back_populates="department")
