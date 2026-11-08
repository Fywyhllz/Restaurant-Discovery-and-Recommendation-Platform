from fastapi import APIRouter, HTTPException

from ..auth import create_token, hash_password, verify_password, get_current_user
from ..database import get_database
from ..schemas import LoginRequest, RegisterRequest
from fastapi import Depends

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register")
def register(body: RegisterRequest):
    db = get_database()
    if db.get_user_by_email(body.email):
        raise HTTPException(status_code=400, detail="This email is already registered.")
    user = db.create_user(body.username, body.email, hash_password(body.password))
    token = create_token(user["user_id"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
        "is_new_user": True,
    }


@router.post("/login")
def login(body: LoginRequest):
    db = get_database()
    raw = db.get_user_by_email(body.email)
    if not raw or not verify_password(body.password, raw["pin_number"]):
        raise HTTPException(status_code=400, detail="Incorrect email or password.")
    user = db.get_user_by_id(raw["user_id"])
    token = create_token(raw["user_id"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
        "is_new_user": not db.user_has_history(raw["user_id"]),
    }


@router.get("/me")
def me(user=Depends(get_current_user)):
    db = get_database()
    return {
        "user": user,
        "has_history": db.user_has_history(user["user_id"]),
        "preferences": db.get_preferences(user["user_id"]),
    }
