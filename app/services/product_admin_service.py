from decimal import Decimal
from pathlib import Path

from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.category import Category
from app.models.manufacturer import Manufacturer
from app.models.order_item import OrderItem
from app.models.product import Product
from app.models.supplier import Supplier
from app.models.unit import Unit


def get_reference_data() -> dict[str, list]:
    session = SessionLocal()
    result = {
        "categories": [],
        "manufacturers": [],
        "suppliers": [],
        "units": [],
    }

    try:
        result["categories"] = list(
            session.scalars(select(Category).order_by(Category.name)).all()
        )
        result["manufacturers"] = list(
            session.scalars(select(Manufacturer).order_by(Manufacturer.name)).all()
        )
        result["suppliers"] = list(
            session.scalars(select(Supplier).order_by(Supplier.name)).all()
        )
        result["units"] = list(
            session.scalars(select(Unit).order_by(Unit.name)).all()
        )
    finally:
        session.close()

    return result


def generate_next_article() -> str:
    session = SessionLocal()
    result = "P001"

    try:
        products = list(session.scalars(select(Product).order_by(Product.id)).all())
        max_number = 0

        for product in products:
            article = product.article.strip().upper()
            if article.startswith("P"):
                numeric_part = article[1:]
                if numeric_part.isdigit():
                    current_number = int(numeric_part)
                    if current_number > max_number:
                        max_number = current_number

        result = f"P{max_number + 1:03d}"
    finally:
        session.close()

    return result


def generate_next_product_id() -> int:
    session = SessionLocal()
    result = 1

    try:
        max_id = session.scalar(select(Product.id).order_by(Product.id.desc()).limit(1))
        if max_id is not None:
            result = int(max_id) + 1
    finally:
        session.close()

    return result


def create_product(data: dict) -> None:
    session = SessionLocal()

    try:
        existing = session.scalar(
            select(Product).where(Product.article == data["article"])
        )
        if existing is not None:
            raise ValueError("Товар с таким артикулом уже существует.")

        product = Product(
            article=data["article"],
            name=data["name"],
            description=data["description"],
            image_path=data["image_path"],
            category_id=data["category_id"],
            manufacturer_id=data["manufacturer_id"],
            supplier_id=data["supplier_id"],
            unit_id=data["unit_id"],
            price=Decimal(str(data["price"])),
            stock_quantity=int(data["stock_quantity"]),
            discount_percent=Decimal(str(data["discount_percent"])),
        )
        session.add(product)
        session.commit()
    finally:
        session.close()


def update_product(product_id: int, data: dict) -> None:
    session = SessionLocal()

    try:
        product = session.get(Product, product_id)
        if product is None:
            raise ValueError("Товар не найден.")

        duplicate = session.scalar(
            select(Product).where(
                Product.article == data["article"],
                Product.id != product_id,
            )
        )
        if duplicate is not None:
            raise ValueError("Другой товар уже использует этот артикул.")

        product.article = data["article"]
        product.name = data["name"]
        product.description = data["description"]
        product.image_path = data["image_path"]
        product.category_id = data["category_id"]
        product.manufacturer_id = data["manufacturer_id"]
        product.supplier_id = data["supplier_id"]
        product.unit_id = data["unit_id"]
        product.price = Decimal(str(data["price"]))
        product.stock_quantity = int(data["stock_quantity"])
        product.discount_percent = Decimal(str(data["discount_percent"]))

        session.commit()
    finally:
        session.close()


def delete_product(product_id: int) -> None:
    session = SessionLocal()

    try:
        product = session.get(Product, product_id)
        if product is None:
            raise ValueError("Товар не найден.")

        order_item = session.scalar(
            select(OrderItem).where(OrderItem.product_id == product_id)
        )
        if order_item is not None:
            raise ValueError("Нельзя удалить товар, который используется в заказе.")

        image_path = product.image_path
        session.delete(product)
        session.commit()

        if image_path:
            candidate = Path(image_path)
            if candidate.exists() and candidate.name.lower() != "picture.png":
                candidate.unlink(missing_ok=True)
    finally:
        session.close()
