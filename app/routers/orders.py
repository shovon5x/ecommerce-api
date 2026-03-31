from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..oauth2 import get_current_user

router = APIRouter(prefix="/orders", tags=["Orders"])


# ✅ Checkout (create order from cart)
@router.post("/", response_model=schemas.OrderOut)
def create_order(db: Session = Depends(get_db),
                 current_user=Depends(get_current_user)):

    # get cart items
    cart_items = db.query(models.Cart).filter(
        models.Cart.user_id == current_user.id
    ).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    # create order
    new_order = models.Order(user_id=current_user.id)
    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    # create order items
    for item in cart_items:
        order_item = models.OrderItem(
            order_id=new_order.id,
            product_id=item.product_id,
            quantity=item.quantity
        )
        db.add(order_item)

    # clear cart
    db.query(models.Cart).filter(
        models.Cart.user_id == current_user.id
    ).delete()

    db.commit()

    db.refresh(new_order)

    return new_order


# ✅ Get all orders (user only)
@router.get("/", response_model=list[schemas.OrderOut])
def get_orders(db: Session = Depends(get_db),
               current_user=Depends(get_current_user)):

    orders = db.query(models.Order).filter(
        models.Order.user_id == current_user.id
    ).all()

    return orders