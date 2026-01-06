"""
Router dla koszyka (Observer Pattern).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas.schemas import CartItemRequest, CartResponse
from controllers.shop_controller import ShopController

router = APIRouter(prefix="/cart", tags=["cart"])

# Prosty in-memory koszyk (w produkcji uzywamy sesji uzytkownika)
_carts = {}


def get_controller(db: Session = Depends(get_db)) -> ShopController:
    """Dependency zwracajaca kontroler z koszykiem."""
    if "default" not in _carts:
        _carts["default"] = ShopController(db)
    else:
        _carts["default"].db = db
    return _carts["default"]


@router.get("/", response_model=CartResponse)
def get_cart(controller: ShopController = Depends(get_controller)):
    """Pobiera zawartosc koszyka."""
    return controller.get_cart()


@router.post("/items", response_model=CartResponse)
def add_to_cart(
    item: CartItemRequest, controller: ShopController = Depends(get_controller)
):
    """Dodaje produkt do koszyka."""
    try:
        return controller.add_to_cart(item.product_id, item.quantity)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.put("/items/{product_id}", response_model=CartResponse)
def update_cart_item(
    product_id: int,
    quantity: int,
    controller: ShopController = Depends(get_controller),
):
    """Aktualizuje ilosc produktu w koszyku."""
    return controller.update_cart_item(product_id, quantity)


@router.delete("/items/{product_id}", response_model=CartResponse)
def remove_from_cart(
    product_id: int, controller: ShopController = Depends(get_controller)
):
    """Usuwa produkt z koszyka."""
    return controller.remove_from_cart(product_id)


@router.get("/validate")
def validate_cart(controller: ShopController = Depends(get_controller)):
    """Sprawdza dostepnosc produktow w koszyku."""
    return controller.validate_cart_stock()


@router.delete("/")
def clear_cart(controller: ShopController = Depends(get_controller)):
    """Czysci koszyk."""
    controller.cart.clear()
    return {"message": "Koszyk wyczyszczony"}
