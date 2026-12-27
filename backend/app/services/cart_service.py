
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Cart, CartItem, Dish, Restaurant, User
from app.services.guardrails import validate_dish_for_user


def get_or_create_cart(db: Session, user: User, restaurant_id: str):
    restaurant = db.query(Restaurant).filter(
        Restaurant.id == restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="This restaurant is currently closed",
        )

    cart = db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "active",
    ).first()

    if cart:
        if cart.restaurant_id != restaurant_id:
            raise HTTPException(
                status_code=400,
                detail="Your cart already contains items from another restaurant. Clear it before switching restaurants.",
            )
        return cart

    cart = Cart(
        id=str(uuid4()),
        user_id=user.id,
        restaurant_id=restaurant_id,
        status="active",
    )

    db.add(cart)
    db.commit()
    db.refresh(cart)

    return cart


def add_item_to_cart(
    db: Session,
    user: User,
    dish_id: str,
    quantity: int,
):
    if quantity < 1 or quantity > 50:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be between 1 and 50",
        )

    dish = db.query(Dish).filter(Dish.id == dish_id).first()

    if dish is None:
        raise HTTPException(status_code=404, detail="Dish not found")

    try:
        validate_dish_for_user(dish, user)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == dish.restaurant_id
    ).first()

    if restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="This restaurant is currently closed",
        )

    cart = db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "active",
    ).first()

    if cart and cart.restaurant_id != dish.restaurant_id:
        raise HTTPException(
            status_code=400,
            detail="Your cart already contains items from another restaurant. Clear it before switching restaurants.",
        )

    current_total = 0.0
    existing_item = None

    if cart:
        cart_items = db.query(CartItem).filter(
            CartItem.cart_id == cart.id
        ).all()

        current_total = sum(
            float(item.unit_price) * item.quantity
            for item in cart_items
        )

        existing_item = next(
            (item for item in cart_items if item.dish_id == dish.id),
            None,
        )

        if existing_item and existing_item.quantity + quantity > 50:
            raise HTTPException(
                status_code=400,
                detail="Maximum quantity per dish is 50",
            )

    new_total = current_total + float(dish.price) * quantity

    if user.budget is not None and new_total > float(user.budget):
        raise HTTPException(
            status_code=400,
            detail=(
                f"Cannot add this item. Your cart total would be "
                f"₹{new_total:.2f}, exceeding your saved budget of "
                f"₹{float(user.budget):.2f}. "
                f"Please reduce the quantity or choose a cheaper item."
            ),
        )

    cart = get_or_create_cart(db, user, dish.restaurant_id)

    if existing_item:
        existing_item.quantity += quantity
    else:
        db.add(
            CartItem(
                id=str(uuid4()),
                cart_id=cart.id,
                dish_id=dish.id,
                quantity=quantity,
                unit_price=dish.price,
            )
        )

    db.commit()
    db.refresh(cart)

    return cart


def get_user_cart(db: Session, user: User):
    return db.query(Cart).filter(
        Cart.user_id == user.id,
        Cart.status == "active",
    ).first()


def clear_user_cart(db: Session, user: User):
    cart = get_user_cart(db, user)

    if cart is None:
        return

    db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).delete()

    db.delete(cart)
    db.commit()
