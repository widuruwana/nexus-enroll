"""
backend/modules/notification/router.py

FastAPI HTTP endpoints for the notification module.
Mounted at /notifications prefix in main.py, so paths here must NOT
repeat "/notifications" or the final route becomes
/notifications/notifications/{user_id}.
"""

from fastapi import APIRouter

from modules.notification.repository import fetch_notifications

router = APIRouter()


@router.get("/{user_id}")
def get_notifications_endpoint(user_id: int):
    return {
        "user_id": user_id,
        "notifications": fetch_notifications(user_id)
    }

