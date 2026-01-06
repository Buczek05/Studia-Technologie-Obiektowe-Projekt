"""
Wzorzec Observer - Koszyk zakupowy.

Umozliwia powiadamianie obserwatorow o zmianach w koszyku.
- Cart: subject przechowujacy produkty i obserwatorow
- CartObserver: interfejs obserwatora
- TotalPriceDisplay: wyswietla sume koszyka
- StockValidator: waliduje dostepnosc produktow
"""
from abc import ABC, abstractmethod
from typing import List, Dict
from decimal import Decimal
from patterns.composite import Product


class CartItem:
    """Reprezentuje pozycje w koszyku."""

    def __init__(self, product: Product, quantity: int):
        self.product = product
        self.quantity = quantity

    def get_subtotal(self) -> Decimal:
        """Oblicza wartosc pozycji."""
        return self.product.get_price() * self.quantity


class CartObserver(ABC):
    """Interfejs obserwatora koszyka."""

    @abstractmethod
    def update(self, cart: 'Cart') -> None:
        """Wywoływane przy zmianach w koszyku."""
        pass


class TotalPriceDisplay(CartObserver):
    """Obserwator wyswietlajacy sume koszyka."""

    def __init__(self):
        self.last_total: Decimal = Decimal("0.0")
        self.message: str = ""

    def update(self, cart: 'Cart') -> None:
        self.last_total = cart.get_total()
        self.message = f"Cart total updated: ${self.last_total:.2f}"


class StockValidator(CartObserver):
    """Obserwator sprawdzajacy dostepnosc produktow."""

    def __init__(self):
        self.is_valid: bool = True
        self.errors: List[str] = []

    def update(self, cart: 'Cart') -> None:
        self.errors = []
        self.is_valid = True
        for item in cart.items:
            if item.quantity > item.product.stock:
                self.is_valid = False
                self.errors.append(
                    f"Niewystarczajacy stan magazynowy dla {item.product.get_name()}: "
                    f"zamowiono {item.quantity}, dostepne {item.product.stock}"
                )


class Cart:
    """
    Subject we wzorcu Observer - koszyk zakupowy.

    Przechowuje produkty i powiadamia obserwatorow o zmianach.
    """

    def __init__(self):
        self._items: Dict[int, CartItem] = {}  # product_id -> CartItem
        self._observers: List[CartObserver] = []

    @property
    def items(self) -> List[CartItem]:
        """Zwraca liste pozycji w koszyku."""
        return list(self._items.values())

    def add_item(self, product: Product, quantity: int = 1) -> None:
        """Dodaje produkt do koszyka."""
        if product.id in self._items:
            self._items[product.id].quantity += quantity
        else:
            self._items[product.id] = CartItem(product, quantity)
        self._notify_observers()

    def remove_item(self, product_id: int) -> None:
        """Usuwa produkt z koszyka."""
        if product_id in self._items:
            del self._items[product_id]
            self._notify_observers()

    def update_quantity(self, product_id: int, quantity: int) -> None:
        """Aktualizuje ilosc produktu w koszyku."""
        if product_id in self._items:
            if quantity <= 0:
                self.remove_item(product_id)
            else:
                self._items[product_id].quantity = quantity
                self._notify_observers()

    def get_total(self) -> Decimal:
        """Oblicza sume koszyka."""
        return sum(
            (item.get_subtotal() for item in self._items.values()),
            Decimal("0.0")
        )

    def get_item_count(self) -> int:
        """Zwraca liczbe produktow w koszyku."""
        return sum(item.quantity for item in self._items.values())

    def clear(self) -> None:
        """Czysci koszyk."""
        self._items.clear()
        self._notify_observers()

    def attach(self, observer: CartObserver) -> None:
        """Dodaje obserwatora."""
        self._observers.append(observer)

    def detach(self, observer: CartObserver) -> None:
        """Usuwa obserwatora."""
        self._observers.remove(observer)

    def _notify_observers(self) -> None:
        """Powiadamia wszystkich obserwatorow o zmianie."""
        for observer in self._observers:
            observer.update(self)
