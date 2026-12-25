from sqlalchemy import Column, Integer, String, Text
from app.database.session import Base
from sqlalchemy.orm import relationship


class Customer(Base):
    __tablename__ = "customers"

    # Primary key: uniquely identifies each customer
    id = Column(Integer, primary_key=True, index=True)

    # Basic customer information
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=True)
    phone = Column(String, nullable=False)

    # Optional address details
    address = Column(Text, nullable=True)

    # One customer can have multiple sales
    sales = relationship("Sale", back_populates="customer")
