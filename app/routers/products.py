from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..oauth2 import get_current_user

router = APIRouter(prefix="/products", tags=["Products"])


@router.post("/", response_model=schemas.ProductOut)
def create_product(product: schemas.ProductCreate,
                   db: Session = Depends(get_db),
                   current_user=Depends(get_current_user)):

    new_product = models.Product(
        owner_id=current_user.id,
        **product.dict()
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return new_product

@router.get("/", response_model=list[schemas.ProductOut])
def get_products(
    db: Session = Depends(get_db),
    limit: int = 10,
    skip: int = 0,
    search: str = "",
    min_price: float = 0,
    max_price: float = 100000
):

    products = db.query(models.Product).filter(
        models.Product.name.contains(search),
        models.Product.price >= min_price,
        models.Product.price <= max_price
    ).limit(limit).offset(skip).all()

    return products


@router.get("/{id}", response_model=schemas.ProductOut)
def get_product(id: int, db: Session = Depends(get_db)):

    product = db.query(models.Product).filter(
        models.Product.id == id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Not found")

    return product

@router.put("/{id}")
def update_product(id: int,
                   updated_product: schemas.ProductCreate,
                   db: Session = Depends(get_db),
                   current_user=Depends(get_current_user)):

    product_query = db.query(models.Product).filter(
        models.Product.id == id
    )

    product = product_query.first()

    if not product:
        raise HTTPException(status_code=404, detail="Not found")

   
    if product.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    product_query.update(updated_product.dict())
    db.commit()

    return {"message": "updated"}


@router.delete("/{id}")
def delete_product(id: int,
                   db: Session = Depends(get_db),
                   current_user=Depends(get_current_user)):

    product_query = db.query(models.Product).filter(
        models.Product.id == id
    )

    product = product_query.first()

    if not product:
        raise HTTPException(status_code=404, detail="Not found")

    if product.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")

    product_query.delete()
    db.commit()

    return {"message": "deleted"}