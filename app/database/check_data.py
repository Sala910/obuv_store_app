from sqlalchemy import select

from app.database.connection import SessionLocal

from app.models.product import Product
from app.models.role import Role
from app.models.user import User


def check_data() -> None:
    session = SessionLocal()

    try:
        roles = session.scalars(select(Role)).all()
        users = session.scalars(select(User)).all()
        products = session.scalars(select(Product)).all()

        print("Роли:")
        for role in roles:
            print(f"- {role.id}: {role.name}")

        print("\nПользователи:")
        for user in users:
            print(f"- {user.id}: {user.login} ({user.surname} {user.name})")

        print("\nТовары:")
        for product in products:
            print(f"- {product.article}: {product.name} | {product.price} руб.")

    finally:
        session.close()


if __name__ == "__main__":
    check_data()
