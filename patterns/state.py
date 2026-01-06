"""
Wzorzec State - Stany zamowienia.

Definiuje stany zamowienia i przejscia miedzy nimi.
- OrderState: interfejs stanu
- NewOrder, PaidOrder, ShippedOrder, DeliveredOrder: konkretne stany
"""
from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from patterns.builder import Order


class OrderState(ABC):
    """Interfejs stanu zamowienia."""

    @abstractmethod
    def next(self, order: 'Order') -> None:
        """Przejscie do nastepnego stanu."""
        pass

    @abstractmethod
    def prev(self, order: 'Order') -> None:
        """Przejscie do poprzedniego stanu."""
        pass

    @abstractmethod
    def get_status(self) -> str:
        """Zwraca nazwe stanu."""
        pass


class NewOrder(OrderState):
    """Stan poczatkowy - zamowienie utworzone."""

    def next(self, order: 'Order') -> None:
        order.state = PaidOrder()

    def prev(self, order: 'Order') -> None:
        # Nie mozna cofnac stanu poczatkowego
        pass

    def get_status(self) -> str:
        return "new"


class PaidOrder(OrderState):
    """Stan po oplaceniu zamowienia."""

    def next(self, order: 'Order') -> None:
        order.state = ShippedOrder()

    def prev(self, order: 'Order') -> None:
        order.state = NewOrder()

    def get_status(self) -> str:
        return "paid"


class ShippedOrder(OrderState):
    """Stan po wyslaniu zamowienia."""

    def next(self, order: 'Order') -> None:
        order.state = DeliveredOrder()

    def prev(self, order: 'Order') -> None:
        order.state = PaidOrder()

    def get_status(self) -> str:
        return "shipped"


class DeliveredOrder(OrderState):
    """Stan koncowy - zamowienie dostarczone."""

    def next(self, order: 'Order') -> None:
        # Nie mozna przejsc dalej
        pass

    def prev(self, order: 'Order') -> None:
        order.state = ShippedOrder()

    def get_status(self) -> str:
        return "delivered"


# Mapa stanow do odtwarzania z bazy danych
STATE_MAP = {
    "new": NewOrder,
    "paid": PaidOrder,
    "shipped": ShippedOrder,
    "delivered": DeliveredOrder,
}


def get_state_from_string(state_str: str) -> OrderState:
    """Fabryka tworzaca obiekt stanu na podstawie nazwy."""
    state_class = STATE_MAP.get(state_str, NewOrder)
    return state_class()
