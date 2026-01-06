"""
Schematy Pydantic dla walidacji request/response.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# === Product Schemas ===

class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    stock: int = 0
    category_id: Optional[int] = None


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# === Category Schemas ===

class CategoryBase(BaseModel):
    name: str
    parent_id: Optional[int] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryResponse(CategoryBase):
    id: int

    class Config:
        from_attributes = True


# === Cart Schemas ===

class CartItemRequest(BaseModel):
    product_id: int
    quantity: int


class CartItemResponse(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    unit_price: float
    subtotal: float


class CartResponse(BaseModel):
    items: List[CartItemResponse]
    total: float
    item_count: int


# === Order Schemas ===

class OrderCreate(BaseModel):
    customer_name: str
    address: str


class OrderResponse(BaseModel):
    id: int
    customer_name: str
    address: str
    total_price: float
    state: str
    created_at: datetime

    class Config:
        from_attributes = True


# === Payment Schemas ===

class PaymentRequest(BaseModel):
    order_id: int
    method: str  # "blik", "card", "transfer"
    details: dict  # Dane specyficzne dla metody platnosci
