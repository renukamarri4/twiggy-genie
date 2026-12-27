
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.auth import UserRegister, UserLogin, UserResponse
from app.security.password import hash_password, verify_password
from app.security.jwt_handler import create_access_token


router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register")
def register(data: UserRegister, db: Session = Depends(get_db)):
    email = data.email.lower().strip()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered",
        )

    user = User(
        id=str(uuid4()),
        email=email,
        full_name=data.full_name.strip(),
        hashed_password=hash_password(data.password),
        city=data.city.strip(),
        address=data.address,
        diet=data.diet,
        allergens=data.allergens,
        budget=data.budget,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user": UserResponse.model_validate(user),
    }


@router.post("/login")
def login(data: UserLogin, db: Session = Depends(get_db)):
    email = data.email.lower().strip()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if user is None or not verify_password(
        data.password,
        user.hashed_password,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=401,
            detail="Account is inactive",
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer",
        "user": UserResponse.model_validate(user),
    }
