from pydantic import BaseModel, EmailStr
from datetime import datetime


# =========================
# 👤 USER
# =========================

class UserCreate(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    id: int
    email: EmailStr
    created_at: datetime

    class Config:
        from_attributes = True


# 👉 simple user (for ownership)
class UserSimple(BaseModel):
    id: int
    email: EmailStr

    class Config:
        from_attributes = True


# =========================
# 🛒 PRODUCT
# =========================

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
    owner: UserSimple   # 🔥 ownership

    class Config:
        from_attributes = True


# =========================
# 🛍️ CART
# =========================

class CartCreate(BaseModel):
    product_id: int
    quantity: int


class CartOut(BaseModel):
    id: int
    quantity: int
    product: ProductOut   # 🔥 nested product info

    class Config:
        from_attributes = True


# =========================
# 📦 ORDER
# =========================

class OrderItemOut(BaseModel):
    id: int
    quantity: int
    product: ProductOut   # 🔥 product inside order

    class Config:
        from_attributes = True


class OrderOut(BaseModel):
    id: int
    created_at: datetime
    items: list[OrderItemOut]   # 🔥 multiple items

    class Config:
        from_attributes = True