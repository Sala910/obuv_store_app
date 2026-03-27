
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.database.connection import SessionLocal
from app.models.product import Product
from app.models.supplier import Supplier


def get_all_products() -> list[Product]:
    session = SessionLocal()
    products = []

    try:
        statement = (
            select(Product)
            .options(joinedload(Product.category))
            .options(joinedload(Product.manufacturer))
            .options(joinedload(Product.supplier))
            .options(joinedload(Product.unit))
            .order_by(Product.id)
        )
        products = list(session.scalars(statement).all())
    finally:
        session.close()

    return products


def get_all_suppliers() -> list[Supplier]:
    session = SessionLocal()
    suppliers = []

    try:
        statement = select(Supplier).order_by(Supplier.name)
        suppliers = list(session.scalars(statement).all())
    finally:
        session.close()

    return suppliers
