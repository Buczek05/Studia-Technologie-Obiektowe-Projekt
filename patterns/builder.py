"""
Wzorzec Builder - Budowanie zamowienia.

Umozliwia stopniowe tworzenie zlozonego obiektu zamowienia.
- OrderBuilder: builder z fluent interface
- Order: produkt buildera
- OrderItem: pozycja zamowienia
"""
from typing import List, Optional
from dataclasses import dataclass, field
from decimal import Decimal
from patterns.state import OrderState, NewOrder
from patterns.observer import CartItem


@dataclass
class OrderItem:
    """Pozycja w zamowieniu."""
    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal

    def get_subtotal(self) -> Decimal:
        """Oblicza wartosc pozycji."""
        return self.unit_price * self.quantity


@dataclass
class Order:
    """
    Zamowienie - produkt wzorca Builder.

    Wykorzystuje wzorzec State do zarzadzania stanem.
    """
    id: Optional[int] = None
    customer_name: str = ""
    address: str = ""
    items: List[OrderItem] = field(default_factory=list)
    total_price: Decimal = Decimal("0.0")
    state: OrderState = field(default_factory=NewOrder)

    def next_state(self) -> None:
        """Przejscie do nastepnego stanu."""
        self.state.next(self)

    def prev_state(self) -> None:
        """Przejscie do poprzedniego stanu."""
        self.state.prev(self)

    def get_status(self) -> str:
        """Zwraca aktualny status zamowienia."""
        return self.state.get_status()


class OrderBuilder:
    """
    Builder dla zamowien z fluent interface.

    Pozwala na stopniowe budowanie zamowienia.
    """

    def __init__(self):
        self._order = Order()

    def set_customer_name(self, name: str) -> 'OrderBuilder':
        """Ustawia nazwe klienta."""
        self._order.customer_name = name
        return self

    def set_address(self, address: str) -> 'OrderBuilder':
        """Ustawia adres dostawy."""
        self._order.address = address
        return self

    def add_item(
        self,
        product_id: int,
        product_name: str,
        quantity: int,
        unit_price: Decimal
    ) -> 'OrderBuilder':
        """Dodaje pozycje do zamowienia."""
        item = OrderItem(
            product_id=product_id,
            product_name=product_name,
            quantity=quantity,
            unit_price=unit_price
        )
        self._order.items.append(item)
        return self

    def add_items_from_cart(self, cart_items: List[CartItem]) -> 'OrderBuilder':
        """Dodaje pozycje z koszyka."""
        for cart_item in cart_items:
            self.add_item(
                product_id=cart_item.product.id,
                product_name=cart_item.product.get_name(),
                quantity=cart_item.quantity,
                unit_price=cart_item.product.get_price()
            )
        return self

    def build(self) -> Order:
        """Buduje i zwraca zamowienie."""
        self._order.total_price = sum(
            (item.get_subtotal() for item in self._order.items),
            Decimal("0.0")
        )
        order = self._order
        self._order = Order()  # Reset dla kolejnego zamowienia
        return order
