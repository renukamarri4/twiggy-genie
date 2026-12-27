
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import CartItem, Dish, Restaurant, User
from app.schemas.cart import AddToCartRequest, CartResponse, CartItemResponse
from app.security.dependencies import get_current_user
from app.services.cart_service import (
    add_item_to_cart,
    get_user_cart,
    clear_user_cart,
)

router = APIRouter(prefix="/api/commerce/cart", tags=["Cart"])


@router.post("/items")
def add_cart_item(
    data: AddToCartRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cart = add_item_to_cart(
        db=db,
        user=user,
        dish_id=data.dish_id,
        quantity=data.quantity,
    )

    return {
        "message": "Item added to cart successfully",
        "cart_id": cart.id,
    }


@router.get("", response_model=CartResponse | None)
def view_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cart = get_user_cart(db, user)

    if cart is None:
        return None

    restaurant = db.query(Restaurant).filter(
        Restaurant.id == cart.restaurant_id
    ).first()

    items = db.query(CartItem).filter(
        CartItem.cart_id == cart.id
    ).all()

    response_items = []
    total = 0

    for item in items:
        dish = db.query(Dish).filter(
            Dish.id == item.dish_id
        ).first()

        if dish is None:
            continue

        subtotal = item.quantity * item.unit_price
        total += subtotal

        response_items.append(
            CartItemResponse(
                dish_id=dish.id,
                dish_name=dish.name,
                quantity=item.quantity,
                unit_price=item.unit_price,
                subtotal=subtotal,
            )
        )

    return CartResponse(
        cart_id=cart.id,
        restaurant_id=cart.restaurant_id,
        restaurant_name=restaurant.name,
        items=response_items,
        total=total,
    )


@router.delete("")
def delete_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cart = get_user_cart(db, user)

    if cart is None:
        raise HTTPException(status_code=404, detail="Cart is empty")

    clear_user_cart(db, user)

    return {"message": "Cart cleared successfully"}
