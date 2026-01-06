"""
Wzorzec Composite - Katalog produktow.

Umozliwia tworzenie hierarchicznej struktury kategorii i produktow.
- CatalogComponent: abstrakcyjna klasa bazowa (Component)
- Product: lisc - pojedynczy produkt (Leaf)
- Category: kompozyt - moze zawierac produkty i podkategorie (Composite)
"""
from abc import ABC, abstractmethod
from typing import List
from copy import deepcopy
from decimal import Decimal


class CatalogComponent(ABC):
    """Abstrakcyjna klasa bazowa dla elementow katalogu (Component)."""

    def __init__(self, name: str, price: Decimal = Decimal("0.0")):
        self._name = name
        self._price = price

    @abstractmethod
    def get_name(self) -> str:
        """Zwraca nazwe elementu."""
        pass

    @abstractmethod
    def get_price(self) -> Decimal:
        """Zwraca cene elementu."""
        pass

    @abstractmethod
    def display(self, indent: int = 0) -> str:
        """Wyswietla element z wcieniem."""
        pass


class Product(CatalogComponent):
    """
    Lisc w wzorcu Composite - reprezentuje pojedynczy produkt.

    Implementuje rowniez metode clone() (wzorzec Prototype).
    """

    def __init__(
        self,
        id: int,
        name: str,
        price: Decimal,
        description: str = "",
        stock: int = 0
    ):
        super().__init__(name, price)
        self.id = id
        self.description = description
        self.stock = stock

    def get_name(self) -> str:
        return self._name

    def get_price(self) -> Decimal:
        return self._price

    def display(self, indent: int = 0) -> str:
        return f"{'  ' * indent}- Product: {self._name} (${self._price})"

    def clone(self) -> 'Product':
        """Klonuje produkt (wzorzec Prototype)."""
        return deepcopy(self)


class Category(CatalogComponent):
    """
    Kompozyt - moze zawierac produkty i podkategorie.

    Implementuje operacje add/remove dla zarzadzania dziecmi.
    """

    def __init__(self, name: str):
        super().__init__(name, Decimal("0.0"))
        self._children: List[CatalogComponent] = []

    def add(self, component: CatalogComponent) -> None:
        """Dodaje element do kategorii."""
        self._children.append(component)

    def remove(self, component: CatalogComponent) -> None:
        """Usuwa element z kategorii."""
        self._children.remove(component)

    def get_children(self) -> List[CatalogComponent]:
        """Zwraca liste dzieci."""
        return self._children

    def get_name(self) -> str:
        return self._name

    def get_price(self) -> Decimal:
        """Zwraca sume cen wszystkich produktow w kategorii."""
        return sum(
            (child.get_price() for child in self._children),
            Decimal("0.0")
        )

    def display(self, indent: int = 0) -> str:
        """Wyswietla kategorie i jej zawartosc rekurencyjnie."""
        result = f"{'  ' * indent}+ Category: {self._name}\n"
        for child in self._children:
            result += child.display(indent + 1) + "\n"
        return result.rstrip()
