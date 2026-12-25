from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.product import Product
from app.models.category import Category
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate, StockAdjustment
from app.core.dependencies import get_authorized_admin, check_password_change
from app.models.stock_history import StockHistory
from app.schemas.stock_history import StockHistoryResponse

from app.models.user import User

router = APIRouter(
    prefix="/api/products",
    tags=["Product Management"]
)


def get_admin_or_manager(current_user: User = Depends(check_password_change)):
    if current_user.role not in ["Admin", "Manager"]:
        raise HTTPException(status_code=403, detail="Access denied")

    return current_user


@router.post("/", response_model=ProductResponse)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):
    # Check whether SKU already exists
    existing_product = db.query(Product).filter(
        Product.sku == product_data.sku
    ).first()

    if existing_product:
        raise HTTPException(
            status_code=400,
            detail="Product SKU already exists"
        )

    # Check whether the category exists
    category = db.query(Category).filter(
        Category.id == product_data.category_id
    ).first()

    if category is None:
        raise HTTPException(
            status_code=404,
            detail="Category not found"
        )

    new_product = Product(
        sku=product_data.sku,
        name=product_data.name,
        description=product_data.description,
        purchase_price=product_data.purchase_price,
        selling_price=product_data.selling_price,
        stock_quantity=product_data.stock_quantity,
        minimum_stock_level=product_data.minimum_stock_level,
        category_id=product_data.category_id
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product


# Get all products or one product by ID
@router.get("/", response_model=list[ProductResponse] | ProductResponse)
def get_products(
    product_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    # Return one product if an ID is provided
    if product_id is not None:
        product = db.query(Product).filter(
            Product.id == product_id
        ).first()

        if product is None:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return product

    # Return all products if no ID is provided
    return db.query(Product).all()


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = product_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400, detail="No Fieldsprovided for update")

    for Field, value in update_data.items():
        setattr(product, Field, value)

    db.commit()
    db.refresh(product)

    return product


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_authorized_admin)
):

    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(product)
    db.commit()

    return {"message": "Product deleted successfully"}


@router.post("/{product_id}/adjust-stock", response_model=ProductResponse)
def adjust_stock(
    product_id: int,
    stock_data: StockAdjustment,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if stock_data.action not in ["add", "reduce"]:
        raise HTTPException(
            status_code=400,
            detail="Action must be add or reduce"
        )
    previous_quantity = product.stock_quantity

    if stock_data.action == "add":
        product.stock_quantity += stock_data.quantity

    else:
        if product.stock_quantity < stock_data.quantity:
            raise HTTPException(
                status_code=400,
                detail="Insufficient stock"
            )

        product.stock_quantity -= stock_data.quantity

    history = StockHistory(
        product_id=product.id,
        user_id=current_user.id,
        action=stock_data.action,
        quantity=stock_data.quantity,
        previous_quantity=previous_quantity,
        new_quantity=product.stock_quantity
    )

    db.add(history)

    db.commit()
    db.refresh(product)

    return product


@router.get("/low-stock", response_model=list[ProductResponse])
def get_low_stock_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):

    products = db.query(Product).filter(
        Product.stock_quantity <= Product.minimum_stock_level
    ).all()

    return products


@router.get("/{product_id}/stock-history", response_model=list[StockHistoryResponse])
def get_stock_history(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    product = db.query(Product).filter(
        Product.id == product_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    history = db.query(StockHistory).filter(
        StockHistory.product_id == product_id
    ).order_by(StockHistory.created_at.desc()).all()

    return history
