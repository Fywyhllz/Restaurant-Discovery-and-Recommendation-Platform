from decimal import Decimal

from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=200)
    password: str = Field(min_length=6, max_length=50)


class LoginRequest(BaseModel):
    email: str
    password: str


class ReviewRequest(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = ""
    spend_per_person: Decimal | None = Field(default=None, gt=0, le=100000, max_digits=10, decimal_places=2)
    recommended_dishes: str = Field(default="", max_length=500)


class PreferenceRequest(BaseModel):
    cuisine_ids: list[int]


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict
