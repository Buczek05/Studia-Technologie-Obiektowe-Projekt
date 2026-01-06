"""
Kontroler MVC - koordynuje wzorce projektowe i operacje na bazie danych.
"""
from typing import List, Optional, Dict
from decimal import Decimal
from sqlalchemy.orm import Session

from patterns.composite import Category, Product, CatalogComponent
from patterns.observer import Cart, TotalPriceDisplay, StockValidator
from patterns.builder import OrderBuilder, Order
from patterns.strategy import (
    PaymentProcessor,
    PaymentResult,
    BlikPayment,
    CardPayment,
    BankTransfer,
)
from models import db_models
from schemas.schemas import CartItemResponse, CartResponse


class ShopController:
    """
    Glowny kontroler implementujacy wzorzec MVC.

    Koordynuje interakcje miedzy wzorcami projektowymi a baza danych.
    """

    def __init__(self, db: Session):
        self.db = db
        self.catalog: Dict[int, Category] = {}
        self.cart = Cart()
        self.payment_processor = PaymentProcessor()

        # Dolaczenie obserwatorow do koszyka
        self.price_display = TotalPriceDisplay()
        self.stock_validator = StockValidator()
        self.cart.attach(self.price_display)
        self.cart.attach(self.stock_validator)

    # === Operacje na katalogu (Composite Pattern) ===

    def browse_products(
        self, category_id: Optional[int] = None
    ) -> List[db_models.Product]:
        """Pobiera liste produktow z opcjonalnym filtrem kategorii."""
        query = self.db.query(db_models.Product)
        if category_id:
            query = query.filter(db_models.Product.category_id == category_id)
        return query.all()

    def get_product(self, product_id: int) -> Optional[db_models.Product]:
        """Pobiera pojedynczy produkt."""
        return (
            self.db.query(db_models.Product)
            .filter(db_models.Product.id == product_id)
            .first()
        )

    def build_catalog_tree(self) -> Category:
        """Buduje drzewo katalogu z bazy danych (Composite Pattern)."""
        root = Category("Wszystkie produkty")

        # Pobierz kategorie
        categories = self.db.query(db_models.Category).all()
        category_map: Dict[int, Category] = {}

        for cat in categories:
            category_map[cat.id] = Category(cat.name)

        # Zbuduj hierarchie
        for cat in categories:
            if cat.parent_id and cat.parent_id in category_map:
                category_map[cat.parent_id].add(category_map[cat.id])
            else:
                root.add(category_map[cat.id])

        # Dodaj produkty do kategorii
        products = self.db.query(db_models.Product).all()
        for prod in products:
            product = Product(
                id=prod.id,
                name=prod.name,
                price=Decimal(str(prod.price)),
                description=prod.description or "",
                stock=prod.stock,
            )
            if prod.category_id and prod.category_id in category_map:
                category_map[prod.category_id].add(product)
            else:
                root.add(product)

        return root

    # === Operacje na koszyku (Observer Pattern) ===

    def add_to_cart(self, product_id: int, quantity: int = 1) -> CartResponse:
        """Dodaje produkt do koszyka."""
        db_product = self.get_product(product_id)
        if not db_product:
            raise ValueError(f"Produkt {product_id} nie znaleziony")

        product = Product(
            id=db_product.id,
            name=db_product.name,
            price=Decimal(str(db_product.price)),
            description=db_product.description or "",
            stock=db_product.stock,
        )
        self.cart.add_item(product, quantity)
        return self._get_cart_response()

    def remove_from_cart(self, product_id: int) -> CartResponse:
        """Usuwa produkt z koszyka."""
        self.cart.remove_item(product_id)
        return self._get_cart_response()

    def update_cart_item(self, product_id: int, quantity: int) -> CartResponse:
        """Aktualizuje ilosc produktu w koszyku."""
        self.cart.update_quantity(product_id, quantity)
        return self._get_cart_response()

    def get_cart(self) -> CartResponse:
        """Zwraca zawartosc koszyka."""
        return self._get_cart_response()

    def _get_cart_response(self) -> CartResponse:
        """Konwertuje koszyk na response."""
        items = [
            CartItemResponse(
                product_id=item.product.id,
                product_name=item.product.get_name(),
                quantity=item.quantity,
                unit_price=float(item.product.get_price()),
                subtotal=float(item.get_subtotal()),
            )
            for item in self.cart.items
        ]
        return CartResponse(
            items=items,
            total=float(self.cart.get_total()),
            item_count=self.cart.get_item_count(),
        )

    def validate_cart_stock(self) -> Dict:
        """Sprawdza dostepnosc produktow w koszyku."""
        return {
            "valid": self.stock_validator.is_valid,
            "errors": self.stock_validator.errors,
        }

    # === Operacje na zamowieniach (Builder + State Pattern) ===

    def checkout(self, customer_name: str, address: str) -> Order:
        """Tworzy zamowienie z koszyka uzywajac wzorca Builder."""
        if not self.cart.items:
            raise ValueError("Koszyk jest pusty")

        if not self.stock_validator.is_valid:
            raise ValueError(
                f"Blad walidacji magazynu: {self.stock_validator.errors}"
            )

        # Buduj zamowienie
        order = (
            OrderBuilder()
            .set_customer_name(customer_name)
            .set_address(address)
            .add_items_from_cart(self.cart.items)
            .build()
        )

        # Zapisz do bazy
        db_order = db_models.Order(
            customer_name=order.customer_name,
            address=order.address,
            total_price=float(order.total_price),
            state=order.get_status(),
        )
        self.db.add(db_order)
        self.db.flush()

        # Zapisz pozycje zamowienia
        for item in order.items:
            db_item = db_models.OrderItem(
                order_id=db_order.id,
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=float(item.unit_price),
            )
            self.db.add(db_item)

            # Zmniejsz stan magazynowy
            db_product = self.get_product(item.product_id)
            if db_product:
                db_product.stock -= item.quantity

        self.db.commit()

        # Wyczysc koszyk
        self.cart.clear()

        order.id = db_order.id
        return order

    def advance_order_state(self, order_id: int) -> str:
        """Przesuwa zamowienie do nastepnego stanu."""
        from patterns.state import get_state_from_string

        db_order = (
            self.db.query(db_models.Order)
            .filter(db_models.Order.id == order_id)
            .first()
        )

        if not db_order:
            raise ValueError(f"Zamowienie {order_id} nie znalezione")

        # Odtworz zamowienie z aktualnym stanem
        order = Order(state=get_state_from_string(db_order.state))
        order.next_state()

        # Aktualizuj baze
        db_order.state = order.get_status()
        self.db.commit()

        return db_order.state

    # === Operacje platnosci (Strategy Pattern) ===

    def pay(self, order_id: int, method: str, details: dict) -> PaymentResult:
        """Przetwarza platnosc uzywajac wzorca Strategy."""
        db_order = (
            self.db.query(db_models.Order)
            .filter(db_models.Order.id == order_id)
            .first()
        )

        if not db_order:
            return PaymentResult(False, f"Zamowienie {order_id} nie znalezione")

        if db_order.state != "new":
            return PaymentResult(
                False, f"Zamowienie juz w stanie: {db_order.state}"
            )

        # Wybierz strategie platnosci
        if method == "blik":
            strategy = BlikPayment(details.get("code", ""))
        elif method == "card":
            strategy = CardPayment(
                details.get("card_number", ""), details.get("cvv", "")
            )
        elif method == "transfer":
            strategy = BankTransfer(details.get("account_number", ""))
        else:
            return PaymentResult(False, f"Nieznana metoda platnosci: {method}")

        self.payment_processor.set_strategy(strategy)
        result = self.payment_processor.process_payment(
            Decimal(str(db_order.total_price))
        )

        # Jesli platnosc udana, przesun stan zamowienia
        if result.success:
            self.advance_order_state(order_id)

        return result
