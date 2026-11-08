from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query

from ..auth import get_current_user, get_optional_user
from ..database import get_database
from ..schemas import PreferenceRequest, ReviewRequest

router = APIRouter(prefix="/api", tags=["restaurants"])


@router.get("/cuisines")
def list_cuisines():
    return get_database().list_cuisines()


@router.get("/districts")
def list_districts():
    return get_database().list_districts()


@router.get("/restaurants")
def search_restaurants(
    keyword: str = "",
    cuisine_id: Optional[int] = None,
    district: str = "",
    price_level: str = "",
    restaurant_type: str = "",
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort: Literal['balanced', 'rating', 'reviews', 'favorites'] = 'balanced',
    include_total: bool = False,
):
    return get_database().search_restaurants(
        keyword=keyword,
        cuisine_id=cuisine_id,
        district=district,
        price_level=price_level,
        restaurant_type=restaurant_type,
        limit=limit,
        offset=offset,
        sort=sort,
        include_total=include_total,
    )


@router.get("/restaurants/{restaurant_id}")
def restaurant_detail(restaurant_id: str, user=Depends(get_optional_user)):
    detail = get_database().get_restaurant_detail(
        restaurant_id, user_id=user["user_id"] if user else None
    )
    if not detail:
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    return detail


@router.get("/recommendations")
def recommendations(limit: int = Query(12, ge=1, le=100), user=Depends(get_optional_user)):
    uid = user["user_id"] if user else None
    return get_database().get_recommendations(user_id=uid, limit=limit)


@router.get("/favorites")
def list_favorites(user=Depends(get_current_user)):
    return get_database().list_favorites(user["user_id"])


@router.post("/favorites/{restaurant_id}")
def add_favorite(restaurant_id: str, user=Depends(get_current_user)):
    db = get_database()
    if not db.get_restaurant_detail(restaurant_id):
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    return db.add_favorite(user["user_id"], restaurant_id)


@router.delete("/favorites/{restaurant_id}")
def remove_favorite(restaurant_id: str, user=Depends(get_current_user)):
    ok = get_database().remove_favorite(user["user_id"], restaurant_id)
    if not ok:
        raise HTTPException(status_code=404, detail="This restaurant is not in your favorites.")
    return {"ok": True}


@router.post("/restaurants/{restaurant_id}/reviews")
def create_review(restaurant_id: str, body: ReviewRequest, user=Depends(get_current_user)):
    db = get_database()
    if not db.get_restaurant_detail(restaurant_id):
        raise HTTPException(status_code=404, detail="Restaurant not found.")
    return db.create_review(
        user["user_id"], restaurant_id, body.rating, body.comment,
        spend_per_person=body.spend_per_person, recommended_dishes=body.recommended_dishes,
    )


@router.get("/preferences")
def get_preferences(user=Depends(get_current_user)):
    return get_database().get_preferences(user["user_id"])


@router.put("/preferences")
def set_preferences(body: PreferenceRequest, user=Depends(get_current_user)):
    return get_database().set_preferences(user["user_id"], body.cuisine_ids)
