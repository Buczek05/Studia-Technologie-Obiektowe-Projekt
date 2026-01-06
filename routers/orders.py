"""
Router dla zamowien (Builder + State Pattern).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import db_models
from schemas.schemas import OrderCreate, OrderResponse
from controllers.shop_controller import ShopController
from routers.cart import get_controller

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("/checkout", response_model=OrderResponse)
def checkout(
    order_data: OrderCreate,
    controller: ShopController = Depends(get_controller),
):
    """Tworzy zamowienie z koszyka (Builder Pattern)."""
    try:
        order = controller.checkout(order_data.customer_name, order_data.address)
        return (
            controller.db.query(db_models.Order)
            .filter(db_models.Order.id == order.id)
            .first()
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=List[OrderResponse])
def list_orders(db: Session = Depends(get_db)):
    """Pobiera liste zamowien."""
    return db.query(db_models.Order).all()


@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Pobiera pojedyncze zamowienie."""
    order = (
        db.query(db_models.Order).filter(db_models.Order.id == order_id).first()
    )
    if not order:
        raise HTTPException(status_code=404, detail="Zamowienie nie znalezione")
    return order


@router.post("/{order_id}/advance")
def advance_order_state(
    order_id: int, controller: ShopController = Depends(get_controller)
):
    """Przesuwa zamowienie do nastepnego stanu (State Pattern)."""
    try:
        new_state = controller.advance_order_state(order_id)
        return {"order_id": order_id, "new_state": new_state}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
