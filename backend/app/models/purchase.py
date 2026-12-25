from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database.session import Base


class Purchase(Base):
    __tablename__ = "purchases"

    # Unique ID for each purchase
    id = Column(Integer, primary_key=True, index=True)

    # Unique purchase reference number
    purchase_number = Column(String, unique=True, nullable=False)

    # Supplier from whom products are purchased
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=False)

    # Total purchase amount
    total_amount = Column(Numeric(12, 2), nullable=False, default=0)

    # Current purchase status
    status = Column(String, nullable=False, default="Draft")

    # Date when the purchase was created
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    supplier = relationship("Supplier", back_populates="purchases")
    items = relationship(
        "PurchaseItem",
        back_populates="purchase",
        cascade="all, delete-orphan"
    )
