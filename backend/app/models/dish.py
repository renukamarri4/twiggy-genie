
from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import relationship

from app.database import Base


class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String(10), primary_key=True, index=True)
    restaurant_id = Column(
        String(10),
        ForeignKey("restaurants.id"),
        nullable=False,
        index=True
    )

    name = Column(String(200), nullable=False)
    veg_type = Column(String(20), nullable=False)
    jain_friendly = Column(Boolean, default=False)
    spice_level = Column(Integer, nullable=False)

    allergens = Column(JSON, default=list, nullable=False)

    price = Column(Integer, nullable=False)
    prep_minutes = Column(Integer, nullable=False)
    rating = Column(Float, nullable=False)

    restaurant = relationship(
        "Restaurant",
        back_populates="dishes"
    )
