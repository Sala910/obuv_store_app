from __future__ import annotations

import re
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.database.connection import SessionLocal
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.order_status import OrderStatus
from app.models.pickup_point import PickupPoint
from app.models.product import Product
from app.models.role import Role
from app.models.user import User


ARTICLE_QTY_PATTERN = re.compile(
    r"^(?P<article>.+?)(?:\s*(?:x|х|\*)\s*(?P<qty>\d+))?$",
    re.IGNORECASE
)


def get_all_orders() -> list[Order]:
    session = SessionLocal()
    orders = []

    try:
        statement = (
            select(Order)
            .options(joinedload(Order.status))
            .options(joinedload(Order.pickup_point))
            .options(joinedload(Order.user))
            .options(joinedload(Order.items).joinedload(OrderItem.product))
            .order_by(Order.id)
        )
        orders = list(session.scalars(statement).unique().all())
    finally:
        session.close()

    return orders


def get_order_reference_data() -> dict[str, list]:
    session = SessionLocal()
    result = {
        "statuses": [],
        "pickup_points": [],
        "products": []
    }

    try:
        result["statuses"] = list(
            session.scalars(select(OrderStatus).order_by(OrderStatus.name)).all()
        )
        result["pickup_points"] = list(
            session.scalars(select(PickupPoint).order_by(PickupPoint.address)).all()
        )
        result["products"] = list(
            session.scalars(select(Product).order_by(Product.article)).all()
        )
    finally:
        session.close()

    return result


def serialize_order_items(items: list[OrderItem]) -> str:
    parts = []

    for item in items:
        if item.product is None:
            continue

        part = item.product.article
        if item.quantity != 1:
            part = f"{part} x{item.quantity}"

        parts.append(part)

    return ", ".join(parts)


def parse_articles_text(value: str) -> list[tuple[str, int]]:
    parsed_items: list[tuple[str, int]] = []
    for raw_part in value.split(","):
        part = raw_part.strip()
        if not part:
            continue

        match = ARTICLE_QTY_PATTERN.match(part)
        if match is None:
            raise ValueError(f"Не удалось разобрать артикул '{part}'.")

        article = match.group("article").strip()
        quantity_text = match.group("qty")
        quantity = 1

        if not article:
            raise ValueError("Артикул не может быть пустым.")

        if quantity_text:
            quantity = int(quantity_text)

        if quantity <= 0:
            raise ValueError("Количество товара в заказе должно быть больше 0.")

        parsed_items.append((article, quantity))

    if not parsed_items:
        raise ValueError("Укажите хотя бы один артикул.")

    return merge_same_articles(parsed_items)


def merge_same_articles(items: list[tuple[str, int]]) -> list[tuple[str, int]]:
    merged: dict[str, int] = {}
    for article, quantity in items:
        key = article.strip()
        merged[key] = merged.get(key, 0) + quantity
    return [(article, quantity) for article, quantity in merged.items()]


def validate_dates(order_date: date, delivery_date: date) -> None:
    if delivery_date < order_date:
        raise ValueError("Дата выдачи не может быть раньше даты заказа.")


def find_default_customer_id(session) -> int:
    user = session.scalar(
        select(User)
        .join(Role, User.role_id == Role.id)
        .where(Role.name == "Авторизированный клиент")
        .order_by(User.id)
    )

    if user is None:
        user = session.scalar(select(User).order_by(User.id))

    if user is None:
        raise ValueError("В базе нет пользователей для привязки заказа.")

    return int(user.id)


def generate_next_pickup_code(session) -> str:
    max_number = 900
    pickup_codes = list(session.scalars(select(Order.pickup_code)).all())
    for code in pickup_codes:
        text = str(code).strip()
        if text.isdigit():
            current_number = int(text)
            if current_number > max_number:
                max_number = current_number

    return str(max_number + 1)


def resolve_order_items(session, articles_text: str) -> list[tuple[int, int]]:
    parsed_items = parse_articles_text(articles_text)
    result: list[tuple[int, int]] = []
    for article, quantity in parsed_items:
        product = session.scalar(select(Product).where(Product.article == article))
        if product is None:
            raise ValueError(f"Товар с артикулом '{article}' не найден.")

        result.append((int(product.id), quantity))

    return result


def create_order(data: dict) -> None:
    session = SessionLocal()

    try:
        order_date = data["order_date"]
        delivery_date = data["delivery_date"]
        validate_dates(order_date, delivery_date)
        order_items = resolve_order_items(session, data["articles_text"])
        order = Order(
            order_date=order_date,
            delivery_date=delivery_date,
            pickup_code=generate_next_pickup_code(session),
            pickup_point_id=int(data["pickup_point_id"]),
            user_id=find_default_customer_id(session),
            status_id=int(data["status_id"])
        )
        session.add(order)
        session.flush()

        for product_id, quantity in order_items:
            order_item = OrderItem(
                order_id=int(order.id),
                product_id=product_id,
                quantity=quantity
            )
            session.add(order_item)

        session.commit()
    finally:
        session.close()


def update_order(order_id: int, data: dict) -> None:
    session = SessionLocal()

    try:
        order = session.get(Order, order_id)
        if order is None:
            raise ValueError("Заказ не найден.")

        order_date = data["order_date"]
        delivery_date = data["delivery_date"]
        validate_dates(order_date, delivery_date)
        order_items = resolve_order_items(session, data["articles_text"])

        order.order_date = order_date
        order.delivery_date = delivery_date
        order.pickup_point_id = int(data["pickup_point_id"])
        order.status_id = int(data["status_id"])

        existing_items = list(
            session.scalars(select(OrderItem).where(OrderItem.order_id == order_id)).all()
        )
        for item in existing_items:
            session.delete(item)

        session.flush()

        for product_id, quantity in order_items:
            session.add(
                OrderItem(
                    order_id=order_id,
                    product_id=product_id,
                    quantity=quantity
                )
            )

        session.commit()
    finally:
        session.close()


def delete_order(order_id: int) -> None:
    session = SessionLocal()

    try:
        order = session.get(Order, order_id)
        if order is None:
            raise ValueError("Заказ не найден.")

        items = list(
            session.scalars(select(OrderItem).where(OrderItem.order_id == order_id)).all()
        )
        for item in items:
            session.delete(item)

        session.delete(order)
        session.commit()
    finally:
        session.close()
