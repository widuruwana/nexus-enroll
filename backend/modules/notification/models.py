from pydantic import BaseModel
from typing import List

class NotificationResponse(BaseModel):
    id: int
    message: str
    created_at: str
    read: bool

class NotificationsListResponse(BaseModel):
    user_id: int
    notifications: List[NotificationResponse]