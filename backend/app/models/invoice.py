from sqlalchemy import Column, Integer, String, Numeric, Date, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.session import Base


class Invoice(Base):
    __tablename__ = "invoices"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)

    # Link invoice to a sale (one invoice per sale)
    sale_id = Column(
        Integer,
        ForeignKey("sales.id"),
        unique=True,
        nullable=False
    )

    # Unique invoice number
    invoice_number = Column(String, unique=True, nullable=False)

    # Date on which invoice is generated
    invoice_date = Column(Date, server_default=func.current_date())

    # Total invoice amount
    total_amount = Column(Numeric(12, 2), nullable=False)

    # Payment tracking
    payment_status = Column(String, default="Unpaid", nullable=False)
    paid_amount = Column(Numeric(12, 2), default=0, nullable=False)

    # Relationship with Sale
    sale = relationship("Sale", back_populates="invoice")
