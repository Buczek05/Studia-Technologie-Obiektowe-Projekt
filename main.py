"""
Glowny plik aplikacji FastAPI - Sklep internetowy.

Demonstracja wzorcow projektowych:
- Composite (Katalog produktow)
- Observer (Koszyk)
- Builder + State (Zamowienia)
- Strategy (Platnosci)
- MVC (Kontroler)
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI

from database import engine, Base, SessionLocal
from models import db_models
from routers import products, cart, orders, payments


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Inicjalizacja aplikacji - tworzenie tabel i seed data."""
    # Tworzenie tabel
    Base.metadata.create_all(bind=engine)

    # Seed data
    db = SessionLocal()
    try:
        if db.query(db_models.Product).count() == 0:
            _seed_data(db)
    finally:
        db.close()

    yield


def _seed_data(db):
    """Dodaje przykladowe dane do bazy."""
    # Kategorie
    elektronika = db_models.Category(name="Elektronika")
    telefony = db_models.Category(name="Telefony")
    laptopy = db_models.Category(name="Laptopy")
    akcesoria = db_models.Category(name="Akcesoria")

    db.add_all([elektronika, telefony, laptopy, akcesoria])
    db.flush()

    # Hierarchia kategorii (Composite)
    telefony.parent_id = elektronika.id
    laptopy.parent_id = elektronika.id

    # Produkty
    products_data = [
        db_models.Product(
            name="iPhone 15 Pro",
            price=5499.99,
            stock=10,
            description="Najnowszy smartfon Apple z chipem A17 Pro",
            category_id=telefony.id,
        ),
        db_models.Product(
            name="Samsung Galaxy S24",
            price=4299.99,
            stock=15,
            description="Flagowy smartfon Samsung z AI",
            category_id=telefony.id,
        ),
        db_models.Product(
            name="MacBook Pro 14",
            price=9999.99,
            stock=5,
            description="Laptop dla profesjonalistow z chipem M3",
            category_id=laptopy.id,
        ),
        db_models.Product(
            name="Dell XPS 15",
            price=7499.99,
            stock=8,
            description="Wydajny laptop z ekranem OLED",
            category_id=laptopy.id,
        ),
        db_models.Product(
            name="Sluchawki AirPods Pro",
            price=1299.99,
            stock=20,
            description="Bezprzewodowe sluchawki z ANC",
            category_id=akcesoria.id,
        ),
        db_models.Product(
            name="Ladowarka USB-C 65W",
            price=149.99,
            stock=50,
            description="Szybka ladowarka GaN",
            category_id=akcesoria.id,
        ),
    ]

    db.add_all(products_data)
    db.commit()
    print("Seed data dodane pomyslnie!")


app = FastAPI(
    title="Shop API - Wzorce Projektowe",
    description="""
API sklepu internetowego demonstrujace wzorce projektowe:

## Wzorce
- **Composite** - Hierarchia kategorii i produktow
- **Observer** - Koszyk z obserwatorami (walidacja, suma)
- **Builder** - Tworzenie zamowien
- **State** - Stany zamowienia (new -> paid -> shipped -> delivered)
- **Strategy** - Metody platnosci (BLIK, Karta, Przelew)
- **MVC** - Kontroler koordynujacy logike biznesowa

## Zasady SOLID
Implementacja przestrzega zasad SOLID:
- Single Responsibility - kazda klasa ma jedna odpowiedzialnosc
- Open/Closed - rozszerzalnosc przez nowe strategie/stany
- Liskov Substitution - wymiennosc stanow i strategii
- Interface Segregation - male, wyspecjalizowane interfejsy
- Dependency Inversion - zaleznosc od abstrakcji
    """,
    version="1.0.0",
    lifespan=lifespan,
)

# Rejestracja routerow
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)
app.include_router(payments.router)


@app.get("/")
def root():
    """Strona glowna API."""
    return {
        "message": "Witaj w Shop API!",
        "documentation": "/docs",
        "patterns": [
            "Composite (Katalog)",
            "Observer (Koszyk)",
            "Builder + State (Zamowienia)",
            "Strategy (Platnosci)",
            "MVC (Kontroler)",
        ],
        "endpoints": {
            "products": "/products",
            "cart": "/cart",
            "orders": "/orders",
            "payments": "/payments",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
