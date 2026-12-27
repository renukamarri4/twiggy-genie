
from pydantic import BaseModel


class OrderPreviewResponse(BaseModel):
    confirmation_id: str
    expires_at: str
    restaurant_name: str
    items: list[dict]
    total: int
    message: str


class PlaceOrderRequest(BaseModel):
    confirmation_id: str
    high_value_confirmed: bool = False


class OrderResponse(BaseModel):
    order_id: str
    status: str
    restaurant_name: str
    total: int
    message: str


class TrackOrderResponse(BaseModel):
    order_id: str
    status: str
    total: int
    message: str
