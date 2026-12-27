
from typing import Literal

from pydantic import BaseModel, Field


class EvalProfile(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=2, max_length=100)
    budget: float = Field(default=500, gt=0)


class EvalTokenResponse(BaseModel):
    token: str
