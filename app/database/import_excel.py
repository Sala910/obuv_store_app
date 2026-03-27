from datetime import date
from datetime import datetime
from pathlib import Path

import openpyxl
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.category import Category
from app.models.manufacturer import Manufacturer
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_status import OrderStatus
from app.models.pickup_point import PickupPoint
from app.models.product import Product
from app.models.role import Role
from app.models.supplier import Supplier
from app.models.unit import Unit
from app.models.user import User


BASE_DIR = Path(__file__).resolve().parent.parent
RESOURCES_DIR = BASE_DIR / "resources"


def split_fio(full_name: str) -> tuple[str, str, str | None]:
    parts = full_name.strip().split()

    surname = ""
    name = ""
    patronymic = None

    if len(parts) >= 1:
        surname = parts[0]
    if len(parts) >= 2:
        name = parts[1]
    if len(parts) >= 3:
        patronymic = parts[2]

    return surname, name, patronymic


def parse_excel_date(value) -> date | None:
    parsed_date = None

    if isinstance(value, datetime):
        parsed_date = value.date()
    elif isinstance(value, date):
        parsed_date = value
    elif isinstance(value, str):
        cleaned_value = value.strip()
        if cleaned_value:
            try:
                parsed_date = datetime.strptime(cleaned_value, "%d.%m.%Y").date()
            except ValueError:
                parsed_date = None

    return parsed_date


def get_or_create_role(session, role_name: str) -> Role:
    role = session.scalar(select(Role).where(Role.name == role_name))

    if role is None:
        role = Role(name=role_name)
        session.add(role)
        session.flush()

    return role


def get_or_create_category(session, category_name: str) -> Category:
    category = session.scalar(select(Category).where(Category.name == category_name))

    if category is None:
        category = Category(name=category_name)
        session.add(category)
        session.flush()

    return category


def get_or_create_manufacturer(session, manufacturer_name: str) -> Manufacturer:
    manufacturer = session.scalar(
        select(Manufacturer).where(Manufacturer.name == manufacturer_name)
    )

    if manufacturer is None:
        manufacturer = Manufacturer(name=manufacturer_name)
        session.add(manufacturer)
        session.flush()

    return manufacturer


def get_or_create_supplier(session, supplier_name: str) -> Supplier:
    supplier = session.scalar(select(Supplier).where(Supplier.name == supplier_name))

    if supplier is None:
        supplier = Supplier(name=supplier_name)
        session.add(supplier)
        session.flush()

    return supplier


def get_or_create_unit(session, unit_name: str) -> Unit:
    unit = session.scalar(select(Unit).where(Unit.name == unit_name))

    if unit is None:
        unit = Unit(name=unit_name)
        session.add(unit)
        session.flush()

    return unit


def get_or_create_status(session, status_name: str) -> OrderStatus:
    status = session.scalar(select(OrderStatus).where(OrderStatus.name == status_name))

    if status is None:
        status = OrderStatus(name=status_name)
        session.add(status)
        session.flush()

    return status


def import_users(session) -> None:
    file_path = RESOURCES_DIR / "user_import.xlsx"
    workbook = openpyxl.load_workbook(file_path, data_only=True)
    sheet = workbook.active

    get_or_create_role(session, "Гость")
    session.flush()

    for row in sheet.iter_rows(min_row=2, values_only=True):
        role_name, full_name, login, password = row

        if not role_name or not full_name or not login or not password:
            continue

        existing_user = session.scalar(select(User).where(User.login == str(login)))
        if existing_user is not None:
            continue

        surname, name, patronymic = split_fio(str(full_name))
        role = get_or_create_role(session, str(role_name))

        user = User(
            login=str(login),
            password=str(password),
            surname=surname,
            name=name,
            patronymic=patronymic,
            role_id=role.id
        )
        session.add(user)

    session.commit()


def import_products(session) -> None:
    file_path = RESOURCES_DIR / "Tovar.xlsx"
    workbook = openpyxl.load_workbook(file_path, data_only=True)
    sheet = workbook.active

    for row in sheet.iter_rows(min_row=2, values_only=True):
        (
            article,
            product_name,
            unit_name,
            price,
            supplier_name,
            manufacturer_name,
            category_name,
            discount_percent,
            stock_quantity,
            description,
            photo_name
        ) = row

        if not article or not product_name:
            continue

        existing_product = session.scalar(
            select(Product).where(Product.article == str(article))
        )
        if existing_product is not None:
            continue

        category = get_or_create_category(session, str(category_name))
        manufacturer = get_or_create_manufacturer(session, str(manufacturer_name))
        supplier = get_or_create_supplier(session, str(supplier_name))
        unit = get_or_create_unit(session, str(unit_name))

        image_path = None
        if photo_name:
            image_path = f"app/resources/{photo_name}"

        product = Product(
            article=str(article),
            name=str(product_name),
            description=str(description) if description else None,
            image_path=image_path,
            category_id=category.id,
            manufacturer_id=manufacturer.id,
            supplier_id=supplier.id,
            unit_id=unit.id,
            price=float(price) if price is not None else 0.0,
            stock_quantity=int(stock_quantity) if stock_quantity is not None else 0,
            discount_percent=float(discount_percent) if discount_percent is not None else 0.0
        )
        session.add(product)

    session.commit()


def import_pickup_points(session) -> None:
    file_path = RESOURCES_DIR / "Пункты выдачи_import.xlsx"
    workbook = openpyxl.load_workbook(file_path, data_only=True)
    sheet = workbook.active

    for row in sheet.iter_rows(values_only=True):
        address = row[0]

        if not address:
            continue

        existing_point = session.scalar(
            select(PickupPoint).where(PickupPoint.address == str(address))
        )
        if existing_point is not None:
            continue

        point = PickupPoint(address=str(address))
        session.add(point)

    session.commit()


def parse_order_items(order_items_text: str) -> list[tuple[str, int]]:
    parts = [part.strip() for part in str(order_items_text).split(",")]
    result = []
    index = 0

    while index + 1 < len(parts):
        article = parts[index]
        quantity = int(parts[index + 1])
        result.append((article, quantity))
        index += 2

    return result


def import_orders(session) -> None:
    file_path = RESOURCES_DIR / "Заказ_import.xlsx"
    workbook = openpyxl.load_workbook(file_path, data_only=True)
    sheet = workbook.active

    for row in sheet.iter_rows(min_row=2, values_only=True):
        (
            order_id,
            order_articles,
            order_date,
            delivery_date,
            pickup_point_id_from_excel,
            full_name,
            pickup_code,
            status_name,
            *_
        ) = row

        if not order_id:
            continue

        existing_order = session.scalar(select(Order).where(Order.id == int(order_id)))
        if existing_order is not None:
            continue

        user = None
        if full_name:
            surname, name, patronymic = split_fio(str(full_name))
            user = session.scalar(
                select(User).where(
                    User.surname == surname,
                    User.name == name,
                    User.patronymic == patronymic
                )
            )

        pickup_point = None
        if pickup_point_id_from_excel is not None:
            pickup_point = session.scalar(
                select(PickupPoint).where(
                    PickupPoint.id == int(pickup_point_id_from_excel)
                )
            )

        status = get_or_create_status(session, str(status_name))

        if user is None or pickup_point is None:
            continue

        parsed_order_date = parse_excel_date(order_date)
        parsed_delivery_date = parse_excel_date(delivery_date)

        if parsed_order_date is None or parsed_delivery_date is None:
            print(
                f"Пропущен заказ {order_id}: некорректная дата "
                f"(order_date={order_date}, delivery_date={delivery_date})"
            )
            continue

        order = Order(
            id=int(order_id),
            order_date=parsed_order_date,
            delivery_date=parsed_delivery_date,
            pickup_code=str(pickup_code),
            pickup_point_id=pickup_point.id,
            user_id=user.id,
            status_id=status.id
        )

        session.add(order)
        session.flush()

        items = parse_order_items(str(order_articles))
        for article, quantity in items:
            product = session.scalar(select(Product).where(Product.article == article))
            if product is not None:
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    quantity=quantity
                )
                session.add(order_item)

    session.commit()


def import_all_data() -> None:
    session = SessionLocal()

    try:
        import_users(session)
        import_products(session)
        import_pickup_points(session)
        import_orders(session)
        print("Импорт из Excel успешно завершён")
    finally:
        session.close()


if __name__ == "__main__":
    import_all_data()
