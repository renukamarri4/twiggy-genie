
from sqlalchemy import (
    Column,
    String,
    Integer,
    DateTime,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.sql import func

from app.database import Base


class Cart(Base):
    __tablename__ = "carts"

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

    status = Column(String(20), default="active", nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(String(36), primary_key=True, index=True)

    cart_id = Column(
        String(36),
        ForeignKey("carts.id", ondelete="CASCADE"),
        nullable=False,
    )

    dish_id = Column(
        String(10),
        ForeignKey("dishes.id"),
        nullable=False,
    )

    quantity = Column(Integer, nullable=False, default=1)

    unit_price = Column(Integer, nullable=False)

    __table_args__ = (
        UniqueConstraint("cart_id", "dish_id"),
    )
