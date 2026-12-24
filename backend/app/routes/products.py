from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.product import Product
from app.models.category import Category
from app.schemas.product import ProductCreate, ProductResponse
from app.core.dependencies import get_authorized_admin, check_password_change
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


@router.get("/", response_model=list[ProductResponse])
def get_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_admin_or_manager)
):
    return db.query(Product).all()
