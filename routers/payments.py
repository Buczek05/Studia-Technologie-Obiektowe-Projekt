"""
Router dla platnosci (Strategy Pattern).
"""
from fastapi import APIRouter, Depends, HTTPException

from schemas.schemas import PaymentRequest
from controllers.shop_controller import ShopController
from routers.cart import get_controller

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/")
def process_payment(
    payment: PaymentRequest,
    controller: ShopController = Depends(get_controller),
):
    """Przetwarza platnosc (Strategy Pattern)."""
    result = controller.pay(payment.order_id, payment.method, payment.details)
    if not result.success:
        raise HTTPException(status_code=400, detail=result.message)
    return {
        "success": result.success,
        "message": result.message,
        "transaction_id": result.transaction_id,
    }


@router.get("/methods")
def list_payment_methods():
    """Zwraca liste dostepnych metod platnosci."""
    return {
        "methods": [
            {
                "id": "blik",
                "name": "BLIK",
                "required_fields": ["code"],
            },
            {
                "id": "card",
                "name": "Karta",
                "required_fields": ["card_number", "cvv"],
            },
            {
                "id": "transfer",
                "name": "Przelew bankowy",
                "required_fields": ["account_number"],
            },
        ]
    }
