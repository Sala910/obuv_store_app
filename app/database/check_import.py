
from sqlalchemy import select

from app.database.connection import SessionLocal
from app.models.order import Order
from app.models.pickup_point import PickupPoint
from app.models.product import Product
from app.models.user import User


def check_import() -> None:
    session = SessionLocal()

    try:
        users = session.scalars(select(User)).all()
        products = session.scalars(select(Product)).all()
        pickup_points = session.scalars(select(PickupPoint)).all()
        orders = session.scalars(select(Order)).all()

        print(f"Пользователей: {len(users)}")
        print(f"Товаров: {len(products)}")
        print(f"Пунктов выдачи: {len(pickup_points)}")
        print(f"Заказов: {len(orders)}")

        if users:
            print(f"Первый пользователь: {users[0].surname} {users[0].name}")

        if products:
            print(f"Первый товар: {products[0].article} | {products[0].name}")

    finally:
        session.close()


if __name__ == "__main__":
    check_import()
