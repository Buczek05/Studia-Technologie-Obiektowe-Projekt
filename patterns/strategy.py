"""
Wzorzec Strategy - Metody platnosci.

Definiuje rozne strategie platnosci.
- PaymentStrategy: interfejs strategii
- BlikPayment, CardPayment, BankTransfer: konkretne strategie
- PaymentProcessor: kontekst wykonujacy strategie
"""
from abc import ABC, abstractmethod
from typing import Optional
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class PaymentResult:
    """Wynik operacji platnosci."""
    success: bool
    message: str
    transaction_id: Optional[str] = None


class PaymentStrategy(ABC):
    """Interfejs strategii platnosci."""

    @abstractmethod
    def pay(self, amount: Decimal) -> PaymentResult:
        """Wykonuje platnosc."""
        pass

    @abstractmethod
    def get_name(self) -> str:
        """Zwraca nazwe metody platnosci."""
        pass


class BlikPayment(PaymentStrategy):
    """Strategia platnosci BLIK."""

    def __init__(self, code: str):
        self.code = code

    def pay(self, amount: Decimal) -> PaymentResult:
        # Walidacja kodu BLIK (6 cyfr)
        if len(self.code) != 6 or not self.code.isdigit():
            return PaymentResult(
                success=False,
                message="Nieprawidlowy kod BLIK. Musi miec 6 cyfr."
            )
        # Symulacja udanej platnosci
        return PaymentResult(
            success=True,
            message=f"Platnosc BLIK na kwote {amount:.2f} PLN zakonczona sukcesem",
            transaction_id=f"BLIK-{self.code}-{id(self)}"
        )

    def get_name(self) -> str:
        return "BLIK"


class CardPayment(PaymentStrategy):
    """Strategia platnosci karta."""

    def __init__(self, card_number: str, cvv: str):
        self.card_number = card_number
        self.cvv = cvv

    def pay(self, amount: Decimal) -> PaymentResult:
        # Podstawowa walidacja
        clean_number = self.card_number.replace(" ", "").replace("-", "")
        if len(clean_number) != 16 or not clean_number.isdigit():
            return PaymentResult(
                success=False,
                message="Nieprawidlowy numer karty. Musi miec 16 cyfr."
            )
        if len(self.cvv) != 3 or not self.cvv.isdigit():
            return PaymentResult(
                success=False,
                message="Nieprawidlowy CVV. Musi miec 3 cyfry."
            )
        # Symulacja udanej platnosci
        masked_card = f"****-****-****-{clean_number[-4:]}"
        return PaymentResult(
            success=True,
            message=f"Platnosc karta {masked_card} na kwote {amount:.2f} PLN zakonczona sukcesem",
            transaction_id=f"CARD-{clean_number[-4:]}-{id(self)}"
        )

    def get_name(self) -> str:
        return "Card"


class BankTransfer(PaymentStrategy):
    """Strategia platnosci przelewem bankowym."""

    def __init__(self, account_number: str):
        self.account_number = account_number

    def pay(self, amount: Decimal) -> PaymentResult:
        # Podstawowa walidacja
        clean_account = self.account_number.replace(" ", "")
        if len(clean_account) < 10:
            return PaymentResult(
                success=False,
                message="Nieprawidlowy numer konta."
            )
        # Symulacja udanej platnosci
        return PaymentResult(
            success=True,
            message=f"Przelew na kwote {amount:.2f} PLN zainicjowany na konto {clean_account}",
            transaction_id=f"TRANSFER-{clean_account[-4:]}-{id(self)}"
        )

    def get_name(self) -> str:
        return "Bank Transfer"


class PaymentProcessor:
    """
    Kontekst dla strategii platnosci.

    Pozwala na dynamiczna zmiane metody platnosci.
    """

    def __init__(self):
        self._strategy: Optional[PaymentStrategy] = None

    def set_strategy(self, strategy: PaymentStrategy) -> None:
        """Ustawia strategie platnosci."""
        self._strategy = strategy

    def process_payment(self, amount: Decimal) -> PaymentResult:
        """Przetwarza platnosc uzywajac aktualnej strategii."""
        if self._strategy is None:
            return PaymentResult(
                success=False,
                message="Nie wybrano metody platnosci"
            )
        return self._strategy.pay(amount)

    def get_current_method(self) -> Optional[str]:
        """Zwraca nazwe aktualnej metody platnosci."""
        return self._strategy.get_name() if self._strategy else None
