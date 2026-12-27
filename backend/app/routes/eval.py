from uuid import uuid4

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User
from app.schemas.eval import EvalProfile, EvalTokenResponse
from app.security.jwt_handler import create_access_token


router = APIRouter(prefix="/api/eval", tags=["Evaluation"])


@router.post("/token", response_model=EvalTokenResponse)
def create_eval_token(
    profile: EvalProfile,
    db: Session = Depends(get_db),
):
    user = User(
        id=str(uuid4()),
        email=f"eval-{uuid4()}@twiggy.local",
        full_name="Evaluation User",
        hashed_password="EVALUATION_ACCOUNT_NO_LOGIN",
        city=profile.city.strip(),
        address=None,
        diet=profile.diet,
        allergens=profile.allergens,
        budget=profile.budget,
        is_active=True,
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(user.id)

    return {"token": token}
