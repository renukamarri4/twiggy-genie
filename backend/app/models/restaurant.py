
from sqlalchemy import Boolean, Column, Float, Integer, String
from sqlalchemy.orm import relationship

from app.database import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String(10), primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    city = Column(String(100), nullable=False, index=True)
    cuisine = Column(String(100), nullable=False)
    description = Column(String(1000), nullable=True)

    lat = Column(Float, nullable=False)
    lng = Column(Float, nullable=False)

    rating = Column(Float, nullable=False)
    open_hours = Column(String(50), nullable=True)
    is_open = Column(Boolean, default=True, nullable=False)
    price_band = Column(Integer, nullable=False)

    dishes = relationship(
        "Dish",
        back_populates="restaurant",
        cascade="all, delete-orphan"
    )
