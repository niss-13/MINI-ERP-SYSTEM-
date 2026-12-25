from sqlalchemy import Column, Integer, String, Text
from app.database.session import Base
from sqlalchemy.orm import relationship


class Supplier(Base):
    __tablename__ = "suppliers"

    # Primary key: uniquely identifies each supplier
    id = Column(Integer, primary_key=True, index=True)

    # Basic supplier information
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=True)
    phone = Column(String, nullable=False)

    # Optional company and address details
    company_name = Column(String, nullable=True)
    address = Column(Text, nullable=True)

    # One supplier can have multiple purchases
    purchases = relationship("Purchase", back_populates="supplier")
