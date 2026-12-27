
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Restaurant, Dish
from app.schemas.commerce import RestaurantResponse, DishResponse


router = APIRouter(prefix="/api/commerce", tags=["Commerce"])


@router.get("/restaurants", response_model=list[RestaurantResponse])
def search_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    is_open: bool | None = None,
    min_rating: float | None = Query(default=None, ge=0, le=5),
    max_price_band: int | None = Query(default=None, ge=1, le=4),
    db: Session = Depends(get_db),
):
    query = db.query(Restaurant)

    if city:
        query = query.filter(Restaurant.city.ilike(city.strip()))

    if cuisine:
        query = query.filter(Restaurant.cuisine.ilike(cuisine.strip()))

    if is_open is not None:
        query = query.filter(Restaurant.is_open == is_open)

    if min_rating is not None:
        query = query.filter(Restaurant.rating >= min_rating)

    if max_price_band is not None:
        query = query.filter(Restaurant.price_band <= max_price_band)

    return query.order_by(Restaurant.rating.desc()).all()


@router.get(
    "/restaurants/{restaurant_id}/menu",
    response_model=list[DishResponse],
)
def get_menu(
    restaurant_id: str,
    veg_type: str | None = None,
    jain_friendly: bool | None = None,
    max_price: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    query = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    )

    if veg_type:
        query = query.filter(Dish.veg_type.ilike(veg_type.strip()))

    if jain_friendly is not None:
        query = query.filter(Dish.jain_friendly == jain_friendly)

    if max_price is not None:
        query = query.filter(Dish.price <= max_price)

    return query.order_by(Dish.rating.desc()).all()
