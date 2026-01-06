"""
Router dla produktow i katalogu (Composite Pattern).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import db_models
from schemas.schemas import ProductCreate, ProductResponse, CategoryCreate, CategoryResponse
from controllers.shop_controller import ShopController

router = APIRouter(prefix="/products", tags=["products"])


@router.get("/", response_model=List[ProductResponse])
def list_products(category_id: int = None, db: Session = Depends(get_db)):
    """Pobiera liste produktow z opcjonalnym filtrem kategorii."""
    query = db.query(db_models.Product)
    if category_id:
        query = query.filter(db_models.Product.category_id == category_id)
    return query.all()


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)):
    """Pobiera pojedynczy produkt."""
    product = (
        db.query(db_models.Product)
        .filter(db_models.Product.id == product_id)
        .first()
    )
    if not product:
        raise HTTPException(status_code=404, detail="Produkt nie znaleziony")
    return product


@router.post("/", response_model=ProductResponse)
def create_product(product: ProductCreate, db: Session = Depends(get_db)):
    """Tworzy nowy produkt."""
    db_product = db_models.Product(**product.model_dump())
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


@router.get("/catalog/tree")
def get_catalog_tree(db: Session = Depends(get_db)):
    """Wyswietla drzewo katalogu (Composite Pattern)."""
    controller = ShopController(db)
    tree = controller.build_catalog_tree()
    return {"catalog": tree.display()}


# === Kategorie ===

@router.get("/categories/", response_model=List[CategoryResponse])
def list_categories(db: Session = Depends(get_db)):
    """Pobiera liste kategorii."""
    return db.query(db_models.Category).all()


@router.post("/categories/", response_model=CategoryResponse)
def create_category(category: CategoryCreate, db: Session = Depends(get_db)):
    """Tworzy nowa kategorie."""
    db_category = db_models.Category(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category
