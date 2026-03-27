from datetime import date

from sqlalchemy import ForeignKey
from sqlalchemy import String
from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from app.models.base import Base


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    order_date: Mapped[date] = mapped_column(nullable=False)
    delivery_date: Mapped[date] = mapped_column(nullable=False)
    pickup_code: Mapped[str] = mapped_column(String(50), nullable=False)

    pickup_point_id: Mapped[int] = mapped_column(
        ForeignKey("pickup_points.id"),
        nullable=False
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    status_id: Mapped[int] = mapped_column(ForeignKey("order_statuses.id"), nullable=False)

    pickup_point = relationship("PickupPoint", back_populates="orders")
    user = relationship("User")
    status = relationship("OrderStatus", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")
