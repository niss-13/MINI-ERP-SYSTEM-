from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.session import Base


class Sale(Base):
    __tablename__ = "sales"

    # Unique ID for each sale
    id = Column(Integer, primary_key=True, index=True)

    # Unique sale reference number
    sale_number = Column(String, unique=True, nullable=False)

    # Customer associated with this sale
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)

    # Total sale amount
    total_amount = Column(Numeric(12, 2), nullable=False, default=0)

    # Current sale status
    status = Column(String, nullable=False, default="Draft")

    # Date when the sale was created
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    customer = relationship("Customer", back_populates="sales")

    items = relationship(
        "SaleItem",
        back_populates="sale",
        cascade="all, delete-orphan"
    )

    # One sale can have one invoice
    invoice = relationship(
        "Invoice",
        back_populates="sale",
        uselist=False
    )
