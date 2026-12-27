
from sqlalchemy.orm import Session

from app.models import Order


ORDER_STATUSES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED",
]


def advance_order_status(db: Session, order_id: str):
    order = db.query(Order).filter(
        Order.id == order_id
    ).first()

    if order is None:
        return None

    if order.status == "CANCELLED":
        return {
            "order_id": order.id,
            "status": order.status,
            "message": "Cancelled orders cannot be advanced.",
        }

    if order.status not in ORDER_STATUSES:
        return {
            "order_id": order.id,
            "status": order.status,
            "message": "Order is already in a final state.",
        }

    current_index = ORDER_STATUSES.index(order.status)

    if current_index == len(ORDER_STATUSES) - 1:
        return {
            "order_id": order.id,
            "status": order.status,
            "message": "Order has already been delivered.",
        }

    order.status = ORDER_STATUSES[current_index + 1]

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "message": f"Order status updated to {order.status}.",
    }
