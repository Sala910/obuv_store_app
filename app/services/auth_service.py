
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.database.connection import SessionLocal
from app.models.role import Role
from app.models.user import User


def authenticate_user(login: str, password: str) -> User | None:
    session = SessionLocal()
    user = None

    try:
        statement = (
            select(User)
            .options(joinedload(User.role))
            .where(
                User.login == login,
                User.password == password
            )
        )
        user = session.scalar(statement)
    finally:
        session.close()

    return user


def get_guest_role() -> Role | None:
    session = SessionLocal()
    role = None

    try:
        role = session.scalar(select(Role).where(Role.name == "Гость"))
    finally:
        session.close()

    return role
