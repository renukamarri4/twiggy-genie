
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.sql import func

from app.database import Base


class Order(Base):
    __tablename__ = "orders"

    id = Column(String(36), primary_key=True, index=True)

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    restaurant_id = Column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False,
    )

    status = Column(String(30), default="PLACED", nullable=False)

    total = Column(Integer, nullable=False)

    delivery_address = Column(String(500), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(String(36), primary_key=True, index=True)

    order_id = Column(
        String(36),
        ForeignKey("orders.id", ondelete="CASCADE"),
        nullable=False,
    )

    dish_id = Column(String(10), nullable=False)

    dish_name = Column(String(200), nullable=False)

    quantity = Column(Integer, nullable=False)

    unit_price = Column(Integer, nullable=False)

    subtotal = Column(Integer, nullable=False)


class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    id = Column(String(36), primary_key=True, index=True)

    user_id = Column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
    )

    cart_id = Column(
        String(36),
        ForeignKey("carts.id"),
        nullable=False,
    )

    total = Column(Integer, nullable=False)

    expires_at = Column(DateTime(timezone=True), nullable=False)

    used_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
