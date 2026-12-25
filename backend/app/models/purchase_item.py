from sqlalchemy import Column, Integer, Numeric, ForeignKey
from sqlalchemy.orm import relationship

from app.database.session import Base


class PurchaseItem(Base):
    __tablename__ = "purchase_items"

    # Unique ID for each purchase item
    id = Column(Integer, primary_key=True, index=True)

    # Purchase to which this item belongs
    purchase_id = Column(
        Integer,
        ForeignKey("purchases.id"),
        nullable=False
    )

    # Product being purchased
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False
    )

    # Number of units purchased
    quantity = Column(Integer, nullable=False)
    # Number of units actually received from the supplier
    received_quantity = Column(Integer, default=0, nullable=False)
    # Purchase price per unit
    unit_price = Column(Numeric(10, 2), nullable=False)

    # Total price for this item
    subtotal = Column(Numeric(12, 2), nullable=False)

    # Relationships
    purchase = relationship("Purchase", back_populates="items")
    product = relationship("Product")
