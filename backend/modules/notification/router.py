from fastapi import APIRouter
from modules.notification.repository import fetch_notifications

router = APIRouter()

@router.get("/notifications/{user_id}")
def get_notifications_endpoint(user_id: int):
    return {
        "user_id": user_id,
        "notifications": fetch_notifications(user_id)
    }