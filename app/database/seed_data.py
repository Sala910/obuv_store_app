from decimal import Decimal

from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.category import Category
from app.models.manufacturer import Manufacturer
from app.models.order_status import OrderStatus
from app.models.product import Product
from app.models.role import Role
from app.models.supplier import Supplier
from app.models.unit import Unit
from app.models.user import User


def add_role_if_not_exists(session, role_name: str) -> None:
    role = session.scalar(select(Role).where(Role.name == role_name))
    if role is None:
        session.add(Role(name=role_name))


def add_category_if_not_exists(session, category_name: str) -> None:
    category = session.scalar(select(Category).where(Category.name == category_name))
    if category is None:
        session.add(Category(name=category_name))


def add_manufacturer_if_not_exists(session, manufacturer_name: str) -> None:
    manufacturer = session.scalar(
        select(Manufacturer).where(Manufacturer.name == manufacturer_name)
    )
    if manufacturer is None:
        session.add(Manufacturer(name=manufacturer_name))


def add_supplier_if_not_exists(session, supplier_name: str) -> None:
    supplier = session.scalar(select(Supplier).where(Supplier.name == supplier_name))
    if supplier is None:
        session.add(Supplier(name=supplier_name))


def add_unit_if_not_exists(session, unit_name: str) -> None:
    unit = session.scalar(select(Unit).where(Unit.name == unit_name))
    if unit is None:
        session.add(Unit(name=unit_name))


def add_status_if_not_exists(session, status_name: str) -> None:
    status = session.scalar(select(OrderStatus).where(OrderStatus.name == status_name))
    if status is None:
        session.add(OrderStatus(name=status_name))


def add_user_if_not_exists(
    session,
    login: str,
    password: str,
    surname: str,
    name: str,
    patronymic: str | None,
    role_name: str
) -> None:
    user = session.scalar(select(User).where(User.login == login))
    role = session.scalar(select(Role).where(Role.name == role_name))

    if user is None and role is not None:
        session.add(
            User(
                login=login,
                password=password,
                surname=surname,
                name=name,
                patronymic=patronymic,
                role_id=role.id
            )
        )


def add_product_if_not_exists(
    session,
    article: str,
    name: str,
    description: str,
    image_path: str | None,
    category_name: str,
    manufacturer_name: str,
    supplier_name: str,
    unit_name: str,
    price: Decimal,
    stock_quantity: int,
    discount_percent: Decimal
) -> None:
    product = session.scalar(select(Product).where(Product.article == article))
    category = session.scalar(select(Category).where(Category.name == category_name))
    manufacturer = session.scalar(
        select(Manufacturer).where(Manufacturer.name == manufacturer_name)
    )
    supplier = session.scalar(select(Supplier).where(Supplier.name == supplier_name))
    unit = session.scalar(select(Unit).where(Unit.name == unit_name))

    if (
        product is None
        and category is not None
        and manufacturer is not None
        and supplier is not None
        and unit is not None
    ):
        session.add(
            Product(
                article=article,
                name=name,
                description=description,
                image_path=image_path,
                category_id=category.id,
                manufacturer_id=manufacturer.id,
                supplier_id=supplier.id,
                unit_id=unit.id,
                price=price,
                stock_quantity=stock_quantity,
                discount_percent=discount_percent
            )
        )


def seed_data() -> None:
    session = SessionLocal()

    try:
        add_role_if_not_exists(session, "Гость")
        add_role_if_not_exists(session, "Клиент")
        add_role_if_not_exists(session, "Менеджер")
        add_role_if_not_exists(session, "Администратор")
        session.commit()

        add_user_if_not_exists(
            session,
            login="client",
            password="client123",
            surname="Иванов",
            name="Иван",
            patronymic="Иванович",
            role_name="Клиент"
        )
        add_user_if_not_exists(
            session,
            login="manager",
            password="manager123",
            surname="Петров",
            name="Пётр",
            patronymic="Сергеевич",
            role_name="Менеджер"
        )
        add_user_if_not_exists(
            session,
            login="admin",
            password="admin123",
            surname="Сидорова",
            name="Анна",
            patronymic="Алексеевна",
            role_name="Администратор"
        )
        session.commit()

        add_category_if_not_exists(session, "Кроссовки")
        add_category_if_not_exists(session, "Ботинки")
        add_category_if_not_exists(session, "Сандалии")

        add_manufacturer_if_not_exists(session, "Nike")
        add_manufacturer_if_not_exists(session, "Adidas")
        add_manufacturer_if_not_exists(session, "Puma")

        add_supplier_if_not_exists(session, "ООО СпортСнаб")
        add_supplier_if_not_exists(session, "ООО ОбувьТрейд")
        add_supplier_if_not_exists(session, "ООО Комфорт")

        add_unit_if_not_exists(session, "шт.")

        add_status_if_not_exists(session, "Новый")
        add_status_if_not_exists(session, "В обработке")
        add_status_if_not_exists(session, "Выдан")
        session.commit()

        add_product_if_not_exists(
            session,
            article="P001",
            name="Кроссовки Air Zoom",
            description="Лёгкие спортивные кроссовки для ежедневного использования",
            image_path=None,
            category_name="Кроссовки",
            manufacturer_name="Nike",
            supplier_name="ООО СпортСнаб",
            unit_name="шт.",
            price=Decimal("5990.00"),
            stock_quantity=15,
            discount_percent=Decimal("10.00")
        )
        add_product_if_not_exists(
            session,
            article="P002",
            name="Ботинки Urban Step",
            description="Демисезонные ботинки из искусственной кожи",
            image_path=None,
            category_name="Ботинки",
            manufacturer_name="Adidas",
            supplier_name="ООО ОбувьТрейд",
            unit_name="шт.",
            price=Decimal("7490.00"),
            stock_quantity=3,
            discount_percent=Decimal("20.00")
        )
        add_product_if_not_exists(
            session,
            article="P003",
            name="Сандалии Summer Walk",
            description="Удобные летние сандалии для повседневной носки",
            image_path=None,
            category_name="Сандалии",
            manufacturer_name="Puma",
            supplier_name="ООО Комфорт",
            unit_name="шт.",
            price=Decimal("3290.00"),
            stock_quantity=0,
            discount_percent=Decimal("0.00")
        )
        session.commit()

        print("Начальные данные успешно добавлены")

    finally:
        session.close()


if __name__ == "__main__":
    seed_data()
