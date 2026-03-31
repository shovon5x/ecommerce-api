from pydantic import BaseModel, EmailStr
from datetime import datetime



class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


class UserSimple(BaseModel):
    id: int
    email: EmailStr

    class Config:
        from_attributes = True


class ProductBase(BaseModel):
    name: str
    description: str | None = None
    price: float
    stock: int


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    id: int
    created_at: datetime
    owner: UserSimple   

    class Config:
        from_attributes = True

class CartCreate(BaseModel):
    product_id: int
    quantity: int


class CartOut(BaseModel):
    id: int
    quantity: int
    product: ProductOut

    class Config:
        from_attributes = True