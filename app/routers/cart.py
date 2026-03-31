from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..oauth2 import get_current_user

router = APIRouter(prefix="/cart", tags=["Cart"])


# ✅ Add to cart
@router.post("/", status_code=status.HTTP_201_CREATED)
def add_to_cart(
    item: schemas.CartCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    # 🔍 check product exists
    product = db.query(models.Product).filter(
        models.Product.id == item.product_id
    ).first()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # 🔍 check if already in cart
    cart_item = db.query(models.Cart).filter(
        models.Cart.user_id == current_user.id,
        models.Cart.product_id == item.product_id
    ).first()

    if cart_item:
        cart_item.quantity += item.quantity
    else:
        cart_item = models.Cart(
            user_id=current_user.id,
            product_id=item.product_id,
            quantity=item.quantity
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart_item)   # ⭐ important

    return cart_item


# ✅ View cart
@router.get("/", response_model=list[schemas.CartOut])
def get_cart(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    cart_items = db.query(models.Cart).filter(
        models.Cart.user_id == current_user.id
    ).all()

    return cart_items


# ✅ Update quantity
@router.put("/{id}")
def update_cart(
    id: int,
    quantity: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    cart_item = db.query(models.Cart).filter(
        models.Cart.id == id,
        models.Cart.user_id == current_user.id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    cart_item.quantity = quantity
    db.commit()
    db.refresh(cart_item)

    return cart_item


# ✅ Remove item
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cart_item(
    id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    cart_item = db.query(models.Cart).filter(
        models.Cart.id == id,
        models.Cart.user_id == current_user.id
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )

    db.delete(cart_item)
    db.commit()

    return