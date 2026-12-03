from datetime import datetime

from pydantic import BaseModel, ConfigDict


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tracked_item_id: int | None
    reason: str
    title: str
    message: str
    channels: list[str]
    is_read: bool
    created_at: datetime


class UnreadCount(BaseModel):
    unread: int
