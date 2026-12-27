
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import (
    Cart,
    CartItem,
    Dish,
    Restaurant,
    Order,
    OrderItem,
    OrderConfirmation,
    User,
)
from app.services.guardrails import validate_dish_for_user


def preview_order(db: Session, user: User):
    cart = db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "active",
    ).first()

    if cart is None:
        raise HTTPException(status_code=400, detail="Your cart is empty")

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == cart.restaurant_id
    ).first()

    if restaurant is None or not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is unavailable or closed",
        )

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Your cart is empty")

    items = []
    total = 0

    for item in cart_items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if dish is None:
            raise HTTPException(status_code=400, detail="Dish unavailable")

        try:
            validate_dish_for_user(dish, user)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

        subtotal = item.quantity * item.unit_price
        total += subtotal

        items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": item.quantity,
            "unit_price": item.unit_price,
            "subtotal": subtotal,
        })

    if total > user.budget:
        raise HTTPException(
            status_code=400,
            detail=f"Cart total ₹{total} exceeds your budget of ₹{user.budget}.",
        )

    confirmation = OrderConfirmation(
        id=str(uuid4()),
        user_id=user.id,
        cart_id=cart.id,
        total=total,
        expires_at=datetime.now(timezone.utc).replace(tzinfo=None)
        + timedelta(minutes=5),
    )

    db.add(confirmation)
    db.commit()
    db.refresh(confirmation)

    message = "Review your order. Confirm before placing it."

    if total > 2000:
        message = (
            "Your order exceeds ₹2,000. Please explicitly confirm "
            "this high-value order before placing it."
        )

    return {
        "confirmation_id": confirmation.id,
        "expires_at": confirmation.expires_at.isoformat(),
        "restaurant_name": restaurant.name,
        "items": items,
        "total": total,
        "message": message,
    }


def place_order(
    db: Session,
    user: User,
    confirmation_id: str,
    high_value_confirmed: bool = False,
):
    confirmation = db.query(OrderConfirmation).filter(
        OrderConfirmation.id == confirmation_id,
        OrderConfirmation.user_id == user.id,
        OrderConfirmation.used_at.is_(None),
    ).first()

    if confirmation is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid or already-used order confirmation",
        )

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    if confirmation.expires_at.replace(tzinfo=None) <= now:
        raise HTTPException(
            status_code=400,
            detail="Order confirmation expired. Preview your cart again.",
        )

    cart = db.query(Cart).filter(
        Cart.id == confirmation.cart_id,
        Cart.user_id == user.id,
        Cart.status == "active",
    ).first()

    if cart is None:
        raise HTTPException(status_code=400, detail="Cart is no longer active")

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == cart.restaurant_id
    ).first()

    if restaurant is None or not restaurant.is_open:
        raise HTTPException(status_code=400, detail="Restaurant is closed")

    cart_items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total = 0

    for item in cart_items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if dish is None:
            raise HTTPException(status_code=400, detail="Dish unavailable")

        try:
            validate_dish_for_user(dish, user)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))

        total += item.quantity * item.unit_price

    if total != confirmation.total:
        raise HTTPException(
            status_code=400,
            detail="Cart changed after preview. Preview your order again.",
        )

    if total > user.budget:
        raise HTTPException(status_code=400, detail="Order exceeds your budget")

    if total > 2000 and not high_value_confirmed:
        raise HTTPException(
            status_code=400,
            detail="This order exceeds ₹2,000. Explicit high-value confirmation is required.",
        )

    order = Order(
        id=str(uuid4()),
        user_id=user.id,
        restaurant_id=restaurant.id,
        status="PLACED",
        total=total,
        delivery_address=user.address,
    )

    db.add(order)
    db.flush()

    for item in cart_items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        db.add(
            OrderItem(
                id=str(uuid4()),
                order_id=order.id,
                dish_id=dish.id,
                dish_name=dish.name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=item.quantity * item.unit_price,
            )
        )

    confirmation.used_at = now
    cart.status = "checked_out"

    db.commit()
    db.refresh(order)

    return {
        "order_id": order.id,
        "status": order.status,
        "restaurant_name": restaurant.name,
        "total": order.total,
        "message": "Order placed successfully!",
    }
