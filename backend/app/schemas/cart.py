
from pydantic import BaseModel, Field


class AddToCartRequest(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=50)


class CartItemResponse(BaseModel):
    dish_id: str
    dish_name: str
    quantity: int
    unit_price: int
    subtotal: int


class CartResponse(BaseModel):
    cart_id: str
    restaurant_id: str
    restaurant_name: str
    items: list[CartItemResponse]
    total: int
