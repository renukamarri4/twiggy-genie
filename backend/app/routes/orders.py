
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, Order
from app.schemas.order import (
    OrderPreviewResponse,
    PlaceOrderRequest,
    OrderResponse,
    TrackOrderResponse,
)
from app.security.dependencies import get_current_user
from app.services.order_service import preview_order, place_order
from app.simulator.order_simulator import advance_order_status


router = APIRouter(
    prefix="/api/commerce/orders",
    tags=["Orders"],
)


@router.post("/preview", response_model=OrderPreviewResponse)
def preview_current_order(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return preview_order(db, user)


@router.post("/place", response_model=OrderResponse)
def place_current_order(
    data: PlaceOrderRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return place_order(
        db=db,
        user=user,
        confirmation_id=data.confirmation_id,
        high_value_confirmed=data.high_value_confirmed,
    )


@router.get("/{order_id}", response_model=TrackOrderResponse)
def track_order(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id,
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found",
        )

    return {
        "order_id": order.id,
        "status": order.status,
        "total": order.total,
        "message": f"Your order is currently {order.status}.",
    }


@router.delete("/{order_id}")
def cancel_order(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id,
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found",
        )

    if order.status not in ["PLACED", "ACCEPTED"]:
        raise HTTPException(
            status_code=400,
            detail="This order can no longer be cancelled",
        )

    order.status = "CANCELLED"
    db.commit()

    return {
        "order_id": order.id,
        "status": order.status,
        "message": "Order cancelled successfully",
    }


@router.post("/{order_id}/simulate")
def simulate_order_status(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == user.id,
    ).first()

    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Order not found",
        )

    return advance_order_status(db, order_id)
