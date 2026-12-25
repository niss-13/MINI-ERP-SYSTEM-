from sqlalchemy import Column, Integer, Numeric, ForeignKey
from sqlalchemy.orm import relationship

from app.database.session import Base


class SaleItem(Base):
    __tablename__ = "sale_items"

    # Unique ID for each sale item
    id = Column(Integer, primary_key=True, index=True)

    # Sale to which this item belongs
    sale_id = Column(Integer, ForeignKey("sales.id"), nullable=False)

    # Product being sold
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)

    # Number of units sold
    quantity = Column(Integer, nullable=False)

    # Selling price per unit
    unit_price = Column(Numeric(10, 2), nullable=False)

    # Total price for this item
    subtotal = Column(Numeric(12, 2), nullable=False)

    # Relationships
    sale = relationship("Sale", back_populates="items")
    product = relationship("Product")
