
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


DietType = Literal["veg", "nonveg", "jain", "eggetarian"]


class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=150)
    password: str = Field(min_length=8, max_length=128)

    city: str = Field(min_length=2, max_length=100)
    address: str | None = Field(default=None, max_length=500)

    diet: DietType = "veg"
    allergens: list[str] = Field(default_factory=list)
    budget: float = Field(default=500.0, gt=0)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: EmailStr
    full_name: str
    city: str
    address: str | None
    diet: DietType
    allergens: list[str]
    budget: float


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
